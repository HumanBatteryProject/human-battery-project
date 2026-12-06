# Stripe integration: The Human Battery Project

## The one architectural decision

**Repriced 2026-12-06. The program is ONE payment of $149.99 before tax, and
there is no payment plan.** Not paid in full as one option among several: one
charge is the only way to buy the program.

| What | Charge | Timing |
|---|---|---|
| The 90 day program | $149.99 × 1 | Once, at checkout |
| Continuing membership, monthly | $9.99 | Every month after day 90, until cancelled |
| Continuing membership, annual | $79.99 | Once a year, billed up front |

All three are before tax. Stripe Tax adds state and local tax from the address
entered at checkout. See `functions/api/_tax.js`.

**The program is a one-off charge; continuation is a real subscription.** That is
the whole distinction, and it is now carried by two Stripe modes rather than by
counting invoices: the program uses `mode: 'payment'` and ends when the charge
succeeds, continuation uses `mode: 'subscription'` and genuinely renews until
somebody stops it. The old failure mode this section warned about, a program
billed as a subscription that keeps charging after day 90, is now structurally
impossible rather than prevented by bookkeeping.

The amount is computed server-side from `PROGRAM_TOTAL_CENTS` and
`program_settings`. The browser sends `{ plan: 'program' }` and never a price.
Otherwise anyone can pay a dollar.

**What this section used to say, and why it is gone.** It described $1,000 for
"cohort 01" across three installment plans billed on day 30 and day 60, using a
recurring price with `invoice.paid` counting invoices until the webhook cancelled
the subscription. Every part of that is retired: the price has been cut twice,
there are no cohorts since migration 061, the three-payment plan went on
2026-09-29, and the two-payment plan went on 2026-12-06.

---

## Files

```
functions/api/_payments.js        the price, the stored plan value, Supabase helper
functions/api/checkout.js         POST /api/checkout  → Checkout Session URL
functions/api/stripe-webhook.js   POST /api/stripe-webhook
migrations/011_stripe.sql         Stripe columns + idempotency index
```

Add `stripe` to the site's `package.json`. Cloudflare Pages installs it at build time.

---

## Setup

**1. Run the migration.** Supabase SQL editor, after `010_seed.sql`.

**2. Get your keys.** Stripe Dashboard → Developers → API keys. Use test keys (`sk_test_…`) until you've run through a real checkout.

**3. Create the webhook endpoint.** Stripe Dashboard → Developers → Webhooks → Add endpoint.

- URL: `https://thehumanbatteryproject.com/api/stripe-webhook`
- Events: `checkout.session.completed`, `invoice.paid`, `invoice.payment_failed`, `charge.refunded`

Copy the signing secret (`whsec_…`).

**4. Add environment variables** in Cloudflare Pages → Settings → Environment variables:

| Name | Value |
|---|---|
| `STRIPE_SECRET_KEY` | `sk_live_…` or `sk_test_…` |
| `STRIPE_WEBHOOK_SECRET` | `whsec_…` from step 3 |
| `SUPABASE_URL` | already set for the application form |
| `SUPABASE_SERVICE_KEY` | already set |

Redeploy after adding them.

---

## Two things that would have broken in production

**`constructEventAsync`, not `constructEvent`.** Cloudflare Workers use Web Crypto, which is asynchronous. The synchronous signature verification every Stripe tutorial shows fails silently in this runtime, meaning either every webhook is rejected, or worse, verification is skipped. The async version with `Stripe.createSubtleCryptoProvider()` is required.

**Webhook idempotency.** Stripe delivers at least once and retries on any non-2xx response. Without a unique constraint, a retried `invoice.paid` inserts a second payment row and the books stop reconciling. The unique index on `(stripe_checkout_session, installment_no)` turns the retry into a no-op update.

That index is deliberately **not** partial. A partial unique index cannot satisfy `ON CONFLICT` unless the predicate is repeated in every upsert, and PostgREST's `on_conflict` parameter can't express one. This was caught by testing against real Postgres. It parses fine and fails at runtime.

---

## Access control

Checkout requires an application with `status = 'accepted'`. Enrolment is uncapped and there are no seats and no cohorts since migration 061, so the accepted application is the only gate, and it is what prevents someone finding the endpoint and enrolling themselves. Applying is additionally on hold entirely: `APPLICATIONS_OPEN` is `false` and `closedToPublic(false)` at the top of `checkout.js` shuts the public route outright.

Application statuses: `new` → `reviewing` → `accepted` → `enrolled`, plus `waitlisted`, `declined`, `withdrawn`.

---

## Testing

```bash
npx wrangler pages dev public --compatibility-flag=nodejs_compat
stripe listen --forward-to localhost:8788/api/stripe-webhook
```

Test cards: `4242 4242 4242 4242` succeeds. `4000 0000 0000 0341` attaches but fails on charge, use it to verify the failed-payment path marks the row `failed`.

The program needs no test clock, because there is no later installment to wait
for. A test clock is still the way to watch a **continuing membership** renew:
create the customer against one, then advance it a month at a time and confirm
`invoice.paid` extends the entitlement and `invoice.payment_failed` suspends it
rather than cancelling it.

**Verify before going live:**

- [ ] One charge of exactly $149.99 plus tax, and no second payment row created
- [ ] A continuing membership renews on its own, and cancels when asked
- [ ] Replaying the same webhook creates no duplicate row
- [ ] Failed payment marks the row `failed` with a reason
- [ ] Refund marks the row `refunded`
- [ ] Checkout is refused for an email without an accepted application

---

## Before taking real money

The refund policy on the site is currently a draft: full refund before the first blood draw less lab costs, 50% within fourteen days, none after. It appears in `terms.html` and it needs to match what you'll actually do, a refund policy you don't honour is a chargeback.

There is no instalment debt to enforce any more. The program is paid in one
charge at the start, so somebody who withdraws at day 20 owes nothing further and
the only question is what, if anything, comes back. That makes the refund policy
the whole of it, and `terms.html` still describes two and three payment plans
that no longer exist. That page is yours to change.
