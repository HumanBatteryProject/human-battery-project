// Discounts, replacing the founding price.
//
// Ruled 26 September. The four cases the ruling names are here, plus the ones
// that protect the money: a percent stored as a fraction, a discount larger than
// the price, and installments that stop summing to the discounted total.
//
// The database half (validity windows, use limits, redemption audit) is proved
// against the live database in the run recorded in the commit message, because a
// use limit is a concurrency property and a pure function cannot hold one.

import { readFileSync } from 'node:fs';
import { discountCents, quote, quoteBalances } from '../functions/api/_discounts.js';
import { money, PROGRAM_TOTAL_CENTS } from '../functions/api/_payments.js';

let bad = 0;
const ok = (name, cond, detail) => {
  if (cond) return void console.log(`  pass  ${name}`);
  bad++; console.log(`  FAIL  ${name}${detail ? '  ' + detail : ''}`);
};
const eq = (name, got, want) => ok(name, got === want, `got ${JSON.stringify(got)}, want ${JSON.stringify(want)}`);

console.log('\nThe ruled case: 20 percent off the one charge');
// HISTORY. This case ran on three payments at $1,000, then on two payments at
// $249.99, and the cases that checked the DISCOUNTED SPLIT went when payment
// plans were removed on 2026-12-06. What they guarded was taking the discount off
// only the first installment and leaving the later ones at list price. There are
// no later installments, so that cannot happen, and a fixture for it would be
// describing machinery the product does not run.
//
// What is left is the arithmetic that still decides what a real card is charged.
const q = quote({ discount: { kind: 'percent', amount: 20, name: 'Launch 20' } });
eq('the list price is $149.99', q.list, '$149.99');
eq('$30.00 comes off', q.discount_off, '$30.00');
eq('leaving $119.99', q.charged, '$119.99');
eq('charged as one payment', q.charges, 1);
eq('taken at checkout', q.when, 'once, at checkout');
ok('the quote balances', quoteBalances(q) === true);
// The rounding rule still matters, because a percent of an odd price is rarely a
// whole number of cents. 20 percent of 14999 is 2999.8, and the participant
// should not be charged the extra cent that flooring the DISCOUNT would cost them.
eq('the discount is rounded, not floored', q.discount_cents, 3000);
ok('flooring the discount would have charged a cent more',
   14999 - Math.floor(14999 * 20 / 100) === 12000 && q.charged_cents === 11999);

console.log('\nEvery percent balances, 1 to 100');
let mismatches = [];
for (let pct = 1; pct <= 100; pct++) {
  const qq = quote({ discount: { kind: 'percent', amount: pct } });
  if (!quoteBalances(qq)) mismatches.push(`${pct}% unbalanced`);
  if (qq.list_cents - qq.discount_cents !== qq.charged_cents) mismatches.push(`${pct}% arithmetic`);
  if (qq.charged_cents < 0) mismatches.push(`${pct}% negative`);
}
ok('100 percentages all balance and none goes negative',
   mismatches.length === 0, mismatches.slice(0, 6).join(', '));

console.log('\nThe quote offers no plan to choose');
ok('it carries no installments array',
   q.installments === undefined, JSON.stringify(q.installments));
ok('and no plan key or label',
   q.plan === undefined && q.label === undefined);

console.log('\nFixed amounts');
// WATCH THIS ONE ON THE NEXT REPRICE. Until 2026-12-06 the list price was
// $249.99 and this case expected $149.99, which is now the list price itself. A
// search-and-replace sweep over the old price could not see it, because the
// stale expectation had become the correct headline. Derive it, do not match it.
eq('$100 off the program leaves $49.99',
   quote({ discount: { kind: 'fixed', amount: 10000 } }).charged, '$49.99');
eq('a fixed discount larger than the price makes it free, never negative',
   quote({ discount: { kind: 'fixed', amount: 500000 } }).charged, '$0.00');
eq('100 percent makes it free',
   quote({ discount: { kind: 'percent', amount: 100 } }).charged, '$0.00');

console.log('\nA percent is whole percent, and a bad discount is refused');
eq('20 percent of $149.99 is $30.00', discountCents(14999, 'percent', 20), 3000);
// A percent stored as 0.2 and read as 20 is the same class of error as dollars
// read as cents, so a fraction must not be accepted as a percent.
for (const [label, fn] of [
  ['a fractional percent like 0.2', () => discountCents(100000, 'percent', 0.2)],
  ['a percent above 100', () => discountCents(100000, 'percent', 101)],
  ['a zero discount', () => discountCents(100000, 'percent', 0)],
  ['a negative discount', () => discountCents(100000, 'fixed', -500)],
  ['an unknown kind', () => discountCents(100000, 'bogof', 20)],
  ['a non integer list price', () => discountCents(1000.5, 'percent', 20)],
  ['a string amount', () => discountCents(100000, 'fixed', '500')],
]) {
  let threw = false;
  try { fn(); } catch { threw = true; }
  ok(`${label} is refused`, threw);
}
eq('a percent that lands on a half cent rounds rather than dropping it',
   discountCents(33333, 'percent', 15), 5000);

console.log('\nNo discount means no discount');
const plain = quote({ discount: null });
eq('nothing comes off', plain.discount_cents, 0);
eq('and the charge is the list price', plain.charged_cents, PROGRAM_TOTAL_CENTS);
eq('with no discount name', plain.discount_name, null);

console.log('\nThe founding price is gone from the code');
const settingsSrc = readFileSync(new URL('../functions/api/_settings.js', import.meta.url), 'utf8');
const code = (s) => s.replace(/\/\*[\s\S]*?\*\//g, '').replace(/\/\/[^\n]*/g, '');
ok('_settings.js declares no founding key', !/FOUNDING|founding_price|founding_window/.test(code(settingsSrc)));
// Comments stripped first. The file's own note saying inFoundingWindow was
// removed is not a use of it, and a check that cannot tell the difference
// fails on a correct file.
ok('inFoundingWindow is not exported any more', !/inFoundingWindow/.test(code(settingsSrc)));
const mig = readFileSync(new URL('../database/migrations/066_discounts.sql', import.meta.url), 'utf8');
ok('first_start_date is dropped, the helper founding pricing needed',
   /drop function if exists first_start_date/.test(mig));
ok('and the migration says why a retired helper is not kept',
   /waiting to come back/.test(mig.replace(/\s+/g, ' ')));

console.log('\nThe schema enforces what code alone should not');
ok('a percent above 100 is refused by a constraint', /percent_is_a_percent/.test(mig));
ok('a discount is a code OR a per member discount, never both',
   /discount_is_code_or_member/.test(mig));
ok('a redemption must balance: list minus discount equals charged',
   /redemption_arithmetic/.test(mig));
ok('one redemption per participant per discount', /unique \(discount_id, client_id\)/.test(mig));
ok('the use limit is re-checked inside the statement that increments it',
   /use_limit is null or times_used < use_limit/.test(mig));
ok('codes are unique case insensitively', /upper\(code\)/.test(mig));
ok('revoking keeps the history rather than deleting it',
   /Past redemptions are kept|revoked_at/.test(readFileSync(new URL('../functions/api/discount.js', import.meta.url), 'utf8')));

console.log('\nSeeded defect: these checks must be able to fail');
const seeds = [
  // The two seeds that stood in for installment defects are gone with the
  // installments. These two are the defects that remain POSSIBLE on one charge.
  ['flooring the discount instead of rounding it',
   () => 14999 - Math.floor(14999 * 20 / 100) !== 11999],
  ['a quote that does not balance',
   () => quoteBalances({ list_cents: 14999, discount_cents: 3000, charged_cents: 12000 }) === false],
  ['a percent stored as a fraction', () => {
    let threw = false; try { discountCents(100000, 'percent', 0.2); } catch { threw = true; }
    return threw; }],
  ['a discount making the charge negative',
   () => quote({ planKey: 'paid_in_full', discount: { kind: 'fixed', amount: 500000 } }).charged_cents === 0],
];
for (const [name, fn] of seeds) ok(`seeded "${name}" is detected`, fn() === true);

console.log(`\n${bad === 0 ? 'discount fixtures: all pass' : `discount fixtures: ${bad} FAILED`}\n`);
process.exit(bad ? 1 : 0);
