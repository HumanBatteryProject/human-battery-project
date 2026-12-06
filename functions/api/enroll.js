// Cloudflare Pages Function. POST /api/enroll
//
// The staff enrolment path. Turns an open membership into ONE program
// entitlement running Day 1 to Day 90, and redeems a discount if one was used.
//
// IT NO LONGER WRITES PAYMENT ROWS, and that changed on 2026-12-06 with the move
// to a single charge. It used to write the whole installment schedule here, as
// pending payments with due dates, so that billing-run.js could charge each one
// off session when it fell due. With one charge there is no schedule: the money
// is taken at checkout, on session, with the cardholder present, and the webhook
// records the one payments row that results.
//
// WHY IT DOES NOT WRITE A SINGLE PENDING ROW EITHER, which was the tempting
// middle option. A pending row is a promise that something will charge it, and
// the only thing that could is billing-run.js charging off session. That needs a
// saved payment method, and checkout.js deliberately no longer saves one, because
// a card kept on file for an installment that cannot exist is a credential held
// for no purpose. So a pending program row would sit there forever being reported
// as 'blocked', which reads like a fault and is not one.
//
// The entitlement, not the payment schedule, is what this endpoint is for.

import { json, db, hasServiceSecret, verifyStaff } from './_agent.js';
import { PROGRAM_PLAN, PROGRAM_TOTAL_CENTS } from './_payments.js';
import { quote, quoteBalances } from './_discounts.js';

export const PROGRAM_DAYS = 90;

// Stripe is parked on placeholder keys. This must fail LOUDLY rather than let an
// enrolment look complete when no payment method was ever saved.
export function stripeState(env) {
  const key = String(env.STRIPE_SECRET_KEY || '');
  const hook = String(env.STRIPE_WEBHOOK_SECRET || '');
  // ABSENT and PLACEHOLDER are different facts and the message says which.
  // Both stop the same work, but they are fixed in different places: a placeholder
  // is edited in .dev.vars, an absent one is added to Cloudflare with wrangler
  // pages secret put. The message used to say "is the literal placeholder" for
  // both, and in production, where there is no Stripe secret at all, that sent me
  // looking at the wrong thing.
  if (!key) {
    return { ready: false, why: 'STRIPE_SECRET_KEY is not set at all in this environment, so no payment method can be saved and no charge can be made. In production it is added with: wrangler pages secret put STRIPE_SECRET_KEY.' };
  }
  if (key === 'sk_test_' || key === 'sk_live_') {
    return { ready: false, why: 'STRIPE_SECRET_KEY is the literal placeholder, so no payment method can be saved and no charge can be made.' };
  }
  if (!hook) {
    return { ready: false, why: 'STRIPE_WEBHOOK_SECRET is not set at all in this environment. Going live needs BOTH: a secret key without a webhook secret means the payment succeeds, the webhook fails signature verification, and nobody gets onboarded.' };
  }
  if (hook === 'whsec_') {
    return { ready: false, why: 'STRIPE_WEBHOOK_SECRET is the literal placeholder. Going live needs BOTH: a secret key without a webhook secret means the payment succeeds, the webhook fails signature verification, and nobody gets onboarded.' };
  }
  return { ready: true, why: null };
}

export async function onRequestPost({ request, env }) {
  if (!hasServiceSecret(request, env)) {
    const staff = await verifyStaff(request, env);
    if (!staff) return json({ error: 'not allowed' }, 403);
  }
  let body;
  try { body = await request.json(); } catch { return json({ error: 'Bad request' }, 400); }

  const clientId = String(body.client_id || '').trim();
  const dryRun = body.dry_run === true;

  if (!clientId) return json({ error: 'client_id required' }, 400);
  // A `plan` in the body is REFUSED rather than ignored. A caller still sending
  // one believes it is choosing something, and silently enrolling them on the one
  // option that exists would be answering a different question than they asked.
  if (body.plan !== undefined) {
    return json({
      error: 'There is no payment plan to choose. The program is one charge of '
           + '$149.99 plus tax, so this endpoint takes no plan.',
      remove: 'plan',
    }, 400);
  }

  const sb = db(env);
  const m = await sb.one('memberships', {
    where: { client_id: clientId, completed_on: null },
    columns: 'id,client_id,day_zero,cycle,status', order: 'cycle.desc',
  });
  if (!m) return json({ error: 'no open membership' }, 404);
  if (!m.day_zero) return json({ error: 'the membership has no start date yet' }, 409);

  // A discount, if the owner created one and it is still valid. Validated in the
  // database so the answer cannot differ between this endpoint and the quote the
  // participant was shown.
  const code = body.discount_code ? String(body.discount_code).trim() : null;
  let discount = null, discountRejected = null;
  const v = await sb.rpc('validate_discount', {
    p_code: code, p_client: clientId, p_target: 'program',
  });
  const vr = Array.isArray(v) ? v[0] : v;
  if (vr && vr.ok) discount = { kind: vr.kind, amount: vr.amount, name: vr.name, id: vr.discount_id };
  else if (code) discountRejected = (vr && vr.reason) || 'That discount is not valid.';

  // A code that was typed and refused must NOT quietly enrol at list price. The
  // participant chose to use it and would find out from their card statement.
  if (discountRejected) return json({ error: discountRejected, discount_rejected: true }, 409);

  const q = quote({ listCents: PROGRAM_TOTAL_CENTS, discount });
  if (!quoteBalances(q)) {
    return json({ error: 'the quote did not balance, refusing to enrol' }, 500);
  }

  // The entitlement runs Day 1 to Day 90 inclusive. Day 1 IS day zero, not the
  // day after it, so day N is day_zero + (N - 1) and day 90 is day_zero + 89.
  //
  // This convention used to live in installmentSchedule() in _payments.js as well,
  // and onboarding_fixtures checked the two agreed, because a participant charged
  // on a different day from the one their plan called Day 1 is a support call.
  // There is no schedule now, so the entitlement is the only place it is applied
  // and this is the line the fixture reads.
  //
  // Midday UTC deliberately: a 23 or 25 hour local day cannot move the result.
  const end = new Date(m.day_zero + 'T12:00:00Z');
  end.setUTCDate(end.getUTCDate() + (PROGRAM_DAYS - 1));
  const effectiveTo = end.toISOString().slice(0, 10);

  const stripe = stripeState(env);

  if (dryRun) {
    return json({
      ok: true, dry_run: true, client_id: clientId, quote: q,
      charges: { count: 1, amount: q.charged, when: 'once, at checkout' },
      entitlement: { kind: 'program', effective_from: m.day_zero, effective_to: effectiveTo },
      stripe_ready: stripe.ready, stripe_note: stripe.why,
    });
  }

  // ONE entitlement. Re-running must not create a second: a participant with two
  // program entitlements has two end dates and the gate would honour the longer.
  const already = await sb.one('entitlements', {
    where: { client_id: clientId, kind: 'program' }, columns: 'id,status,effective_from',
  });
  let entitlementId = already && already.id;
  if (!entitlementId) {
    const rows = await sb.insert('entitlements', {
      client_id: clientId, membership_id: m.id, kind: 'program',
      effective_from: m.day_zero, effective_to: effectiveTo, status: 'active',
    }, { returning: true });
    entitlementId = rows && rows[0] && rows[0].id;
  }

  // Redeemed only after the entitlement exists, and only once: the unique index
  // on (discount_id, client_id) plus the atomic use-limit increment inside
  // redeem_discount are what stop a replay counting twice.
  //
  // The gate used to be "only if we wrote schedule rows". There are no schedule
  // rows now, so it is the entitlement: a redemption recorded against a client
  // with no entitlement would be a discount spent on nothing.
  let redemption = null;
  if (discount && entitlementId) {
    redemption = await sb.rpc('redeem_discount', {
      p_discount: discount.id, p_client: clientId, p_target: 'program',
      p_plan: PROGRAM_PLAN, p_list_cents: q.list_cents, p_discount_cents: q.discount_cents,
    });
  }

  return json({
    ok: true, client_id: clientId, quote: q, redemption,
    entitlement_id: entitlementId,
    entitlement: { kind: 'program', effective_from: m.day_zero, effective_to: effectiveTo },
    // ONE charge, and this endpoint does not schedule it. Reported in as many
    // words, because the previous version answered with `scheduled: 2` and a
    // caller reading `scheduled: 0` would reasonably think something failed.
    charges: { count: 1, amount: q.charged, when: 'once, at checkout',
               scheduled_here: 0,
               note: 'The program is charged on session at checkout. Nothing is '
                   + 'scheduled for later, so no pending payments row is written.' },
    total_cents: PROGRAM_TOTAL_CENTS,
    // Said plainly rather than implied by a missing field.
    stripe_ready: stripe.ready,
    stripe_note: stripe.why,
  });
}

export const onRequest = () => json({ error: 'Method not allowed' }, 405);
