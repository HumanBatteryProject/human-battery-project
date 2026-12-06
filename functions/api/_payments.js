// =====================================================================
// Shared payment configuration.
//
// ONE PAYMENT. Ruled by the owner 2026-12-06: the ninety day program is a single
// charge of $149.99 before tax, taken once when the participant starts. There is
// no payment plan. Not "paid in full" as one option among several, which is what
// this file described until that ruling: one charge is the only way to buy the
// program.
//
// WHAT THIS FILE USED TO HOLD, AND WHY NONE OF IT IS NEEDED NOW.
//   PLANS                  two options, each with explicit program-day numbers
//   installmentAmounts()    split a total, rounding, last installment absorbs
//   installmentSchedule()   those amounts against real calendar dates
//   planSummary()           both of the above, formatted for a screen
//   isValidPlan()           membership test on PLANS
//
// Every one of them existed to answer "how do we divide this total and when does
// each piece fall due". A single charge has no division and no later due date, so
// the question is gone rather than simplified. Deleting the machinery is therefore
// the honest change: keeping installmentAmounts() for a list of length one would
// leave a splitter that no longer splits, and the next person would reasonably
// assume a plan still existed somewhere.
//
// Continuation is untouched and is a REAL subscription. It genuinely renews until
// somebody stops it, so invoice.paid and invoice.payment_failed in the webhook are
// still load-bearing. See _continuation.js.
// =====================================================================

export const CURRENCY = 'usd';

// Single source of truth for the amount Stripe is asked for at request time.
// program_settings.program_price_cents is the other home, and
// scripts/check_price_drift.py is what stops the two drifting.
export const PROGRAM_TOTAL_CENTS = 14999; // $149.99, one payment, before tax.

// TAX IS NOT IN THE TOTAL. The program is $149.99 plus whatever sales tax the
// participant's own state charges, so the number above is the pre-tax price and
// every surface that shows it has to say "plus tax". Tax is calculated by Stripe
// at checkout from the address the participant enters, never by us: a rate table
// in this repository would be stale the first time a state changed one.
// See functions/api/_tax.js.

// What goes in payments.plan for the program charge.
//
// WHY THIS IS STILL CALLED paid_in_full. payments.plan is NOT NULL and typed
// payment_plan, an enum whose values are paid_in_full, two_payments,
// three_payments and weekly_recovery. Of those, paid_in_full is the one that
// accurately describes a single charge, and using it needs no migration. The two
// retired values remain in the enum: dropping an enum value is a schema change
// and is the owner's to approve, and nothing is written with them.
export const PROGRAM_PLAN = 'paid_in_full';

// The program charge is a one-off, so there is exactly one payments row and its
// installment_no is 1. Named rather than written as a bare 1 at four call sites.
// payments_installment_no_check still allows 1 to 3; only 1 is ever used.
export const PROGRAM_INSTALLMENT_NO = 1;

// What checkout and the billing portal show. Money formatted in exactly one
// place, so two surfaces cannot disagree about a price.
export function money(cents) {
  return '$' + (cents / 100).toLocaleString('en-US',
    { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

export function json(body, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  });
}

// Supabase REST helper. Uses the service key, which bypasses RLS. This
// runs server-side only and must never be exposed to the browser.
export async function supabase(env, path, init = {}) {
  const res = await fetch(`${env.SUPABASE_URL}/rest/v1/${path}`, {
    ...init,
    headers: {
      apikey: env.SUPABASE_SERVICE_KEY,
      Authorization: `Bearer ${env.SUPABASE_SERVICE_KEY}`,
      'Content-Type': 'application/json',
      ...(init.headers || {}),
    },
  });
  if (!res.ok) {
    throw new Error(`supabase ${res.status}: ${await res.text()}`);
  }

  // Prefer: return=minimal answers a POST with 201 and an empty body, not
  // 204. Testing only for 204 sent that empty body to res.json(), which
  // threw 'Unexpected end of JSON input' after the write had already
  // succeeded. The caller then saw a failure for a row that exists, which
  // is the worst shape of bug: the retry writes it twice.
  const text = await res.text();
  if (!text) return null;
  try {
    return JSON.parse(text);
  } catch {
    throw new Error(`supabase ${res.status}: body was not JSON: ${text.slice(0, 200)}`);
  }
}
