# Pending: Stripe test mode proof

Owner is supplying Stripe TEST keys. The moment they land, this is the work, in
this order. It is written down because it is the one piece of the billing build
that cannot be proved without a credential, and a pending proof that lives only
in a conversation is a pending proof that gets skipped.

## 1. Set the keys

Both, together. A secret key without a webhook secret fails in the worst
available way: the payment succeeds, the webhook 500s on signature verification,
every retry fails, and nobody is onboarded.

    STRIPE_SECRET_KEY=sk_test_...
    STRIPE_WEBHOOK_SECRET=whsec_...

In `.dev.vars` for local, and as Cloudflare Pages secrets for production.

## 2. Nothing to write. This step is done and then retired

**Two corrections to what this section used to say.**

It said `billing-run.js` "currently returns `not implemented` for a due charge
when Stripe IS configured". That stopped being true some time before 2026-12-06:
the off-session charge is fully written, an `off_session: true, confirm: true`
PaymentIntent with idempotency key `payment:<payments.id>:<amount>`, succeeding to
`paid` and declining to `failed`.

And it is now moot anyway. The program became ONE charge on 2026-12-06, taken on
session at checkout, so no payment ever falls due later and nothing is ever
charged off session. `billing-run.js` still runs hourly and still selects
`payments where status = 'pending'`, and that set is now always empty.

The DISTINCTION the section was protecting still stands and is still worth
keeping: a charge that could not be attempted is `blocked`, never `failed`. Only
a Stripe decline is a failure. It is just no longer reachable on the program path.

## 3. Prove the one option with test cards

Repriced 2026-12-06. There are no longer three options, or two. The program is
ONE charge and the proof is correspondingly smaller.

Against the internal member, in test mode, for real:

| What | Expect |
| --- | --- |
| The 90 day program | 1 charge of $149.99 plus tax, once, at checkout |
| Continuing membership, monthly | $9.99 now, then $9.99 a month until cancelled |
| Continuing membership, annual | $79.99 now, then $79.99 a year until cancelled |

The program charge must create exactly ONE entitlement, exactly ONE `payments`
row, and no second row of any kind on a replay. Use `4242 4242 4242 4242` for
success. No clock movement is needed for the program, because nothing falls due
later; a test clock is still needed for the membership renewals.

## 4. Prove the failure policy with test cards

The PROGRAM failure path is now simply "the card is declined at checkout, so there
is no enrolment". Prove that and nothing else:

- `4000 0000 0000 0002` is declined: confirm NO membership, NO entitlement and NO
  `payments` row is created, and that the participant is told plainly rather than
  landing on a success page.

The weekly recovery plan is NOT reachable on the program any more and must not be
exercised against it. It existed to offer an outstanding instalment balance as
four weekly payments, and a single on-session charge never leaves a balance: the
card works and the person is enrolled, or it does not and they are not.
`_billing.js` and the `weekly_recovery` enum value are intact and their fixtures
still pass; they are waiting on a decision, not on a test.

The CONTINUATION failure path is live and does need proving:

- Fail a renewal with `4000 0000 0000 0341`: confirm the entitlement is
  **suspended, not cancelled and not deleted**, and that every program surface
  returns nothing while the participant's own records and export still work.
- Pay it, and confirm access is restored with history intact.

## 5. Prove webhook idempotence against real events

Replay a `payment_intent.succeeded` from the Stripe CLI. `webhook_events` is
unique on `(provider, event_id)`; confirm the replay creates no second payment,
no second entitlement and no second membership. Deliver two events out of order
and confirm the later state wins rather than the last one received.

## 6. Discounts through Stripe

Create a Coupon and a Promotion Code for each discount so the charge and the
record cannot disagree, and store the ids on `discounts.stripe_coupon_id` and
`discounts.stripe_promotion_code_id`. Then re-run the 20 percent case and confirm
Stripe's own charge amount is $119.99, not just ours. ($149.99 less 20 percent,
which rounds to $30.00 off. One charge, so there is no split to check.)

## What must NOT happen

Going to live keys before every line above passes in test mode. CLAUDE.md rule
8c: going live means swapping two secrets, and the test-mode proof is the only
thing standing between that swap and charging a real person wrongly.
