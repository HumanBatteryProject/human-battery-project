// Discounts, as arithmetic.
//
// Ruled 26 September, replacing the founding price. Nothing is discounted unless
// the owner created a discount. There is no rule that quietly applies to whoever
// turns up before a date.
//
// SIMPLIFIED 2026-12-06 with the move to a single payment. This file used to
// carry a warning that a discount must apply against the list price and then the
// installments be recomputed from the DISCOUNTED total, because taking the
// discount off only the first installment leaves the later ones at list price and
// the total wrong. That failure mode no longer exists: there are no later
// installments to leave at list price. The arithmetic is now one subtraction, and
// quoteBalances() is the one line that still asserts it.

import { money, PROGRAM_TOTAL_CENTS } from './_payments.js';

/**
 * Cents off a list price.
 *
 * A percent is whole percent, 1 to 100, never 0.2 for twenty. A fixed amount is
 * cents. Both are clamped so a discount can make something free but never
 * negative: a negative charge is a refund nobody asked for.
 */
export function discountCents(listCents, kind, amount) {
  if (!Number.isInteger(listCents) || listCents < 0) {
    throw new Error(`list price must be a whole number of cents, got ${JSON.stringify(listCents)}`);
  }
  if (!Number.isInteger(amount) || amount <= 0) {
    throw new Error(`discount amount must be a positive integer, got ${JSON.stringify(amount)}`);
  }
  if (kind === 'percent') {
    if (amount > 100) throw new Error(`a percent discount cannot exceed 100, got ${amount}`);
    // Rounded, not floored: 20 percent of 100000 is exactly 20000, but 15 percent
    // of 33333 is 4999.95 and the participant should not lose the cent.
    return Math.min(listCents, Math.round((listCents * amount) / 100));
  }
  if (kind === 'fixed') return Math.min(listCents, amount);
  throw new Error(`unknown discount kind: ${JSON.stringify(kind)}`);
}

/**
 * The full quote a participant sees before agreeing to anything.
 *
 * One charge, so there is one amount and it is charged at checkout. No plan key
 * and no dayZero: both existed only to place later installments on the calendar.
 *
 * @param {object} o
 *   listCents  defaults to the program price
 *   discount   {kind, amount, name} or null
 */
export function quote({ listCents = PROGRAM_TOTAL_CENTS, discount = null } = {}) {
  if (!Number.isInteger(listCents) || listCents < 0) {
    throw new Error(`list price must be a whole number of cents, got ${JSON.stringify(listCents)}`);
  }
  const off = discount ? discountCents(listCents, discount.kind, discount.amount) : 0;
  const charged = listCents - off;

  return {
    list_cents: listCents,
    list: money(listCents),
    discount_name: discount ? (discount.name || null) : null,
    discount_kind: discount ? discount.kind : null,
    discount_amount: discount ? discount.amount : null,
    discount_cents: off,
    discount_off: money(off),
    charged_cents: charged,
    charged: money(charged),
    // One charge, taken at checkout. Stated as a field rather than left implicit
    // so a screen can say "once, when you start" from the quote itself.
    charges: 1,
    when: 'once, at checkout',
  };
}

/** Does the quote hold together? Used by the endpoint before it writes anything. */
export function quoteBalances(q) {
  return q.list_cents - q.discount_cents === q.charged_cents
      && q.charged_cents >= 0;
}
