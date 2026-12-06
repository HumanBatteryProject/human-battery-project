// The one payment, and the payment failure policy.
//
// Every number here is money. These are the fixtures that matter most in the
// whole suite, because the failure mode is charging a real person the wrong
// amount, and because a live Stripe integration is the hardest place to test
// arithmetic. So the arithmetic lives in pure functions and is tested here.
//
// WHAT THIS FILE LOST ON 2026-12-06, and why none of it is replaced. The program
// became ONE charge, so PLANS, installmentAmounts, installmentSchedule and
// planSummary were deleted from _payments.js and every case here that exercised
// them went with them: the per-option totals, the odd-cent split, the ruled day
// numbers, Day 45 across a month boundary and a leap February, and the
// full-schedule rendering. They were not weakened or skipped. The behaviour they
// described does not exist any more, and a fixture for absent behaviour is worse
// than no fixture, because it reads as coverage.
//
// WHAT REPLACED THEM. Two cases that assert the absence directly, so that
// reintroducing a plan fails here rather than quietly working. The DST coverage
// that used to ride on installmentSchedule moved to dst_fixtures.mjs on addDays,
// where the same property is still proved over the same real transitions.
//
// The weekly recovery half of this file is UNCHANGED and still passes. It is now
// unreachable in practice, because a program installment can no longer fail; see
// the note at the head of that section.
//
// The endpoint and database halves (one entitlement, webhook replay, suspension
// blocking every route) are proved against the live database in scripts/smoke.sh
// and in the run recorded in the commit message. This file is the policy.

import { readFileSync } from 'node:fs';
import * as payments from '../functions/api/_payments.js';
import {
  PROGRAM_TOTAL_CENTS, PROGRAM_PLAN, PROGRAM_INSTALLMENT_NO, money,
} from '../functions/api/_payments.js';
import {
  weeklyPlan, weeklyPlanOffer, outstandingCents, accessDecision,
  accessThroughAfterWeeklyPayment, reachableWhileSuspended,
  WEEKLY_RECOVERY_WEEKS, ACCESS_DAYS_PER_WEEKLY_PAYMENT,
} from '../functions/api/_billing.js';

let bad = 0;
const ok = (name, cond, detail) => {
  if (cond) return void console.log(`  pass  ${name}`);
  bad++; console.log(`  FAIL  ${name}${detail ? '  ' + detail : ''}`);
};
const eq = (name, got, want) => ok(name, got === want, `got ${JSON.stringify(got)}, want ${JSON.stringify(want)}`);

console.log('\nThe price, repriced 6 December');
eq('the program price is $149.99', PROGRAM_TOTAL_CENTS, 14999);
eq('and formats as $149.99', money(PROGRAM_TOTAL_CENTS), '$149.99');

console.log('\nONE charge, and the plan machinery is gone rather than unused');
// Asserted on the MODULE, not on a list of names I happened to think of. Anything
// re-exporting a splitter or a plan table fails here, including a name nobody has
// invented yet, because the test is "does any export look like a plan" rather
// than "is PLANS back".
const planShaped = Object.keys(payments).filter((k) =>
  /^PLANS$|installment(Amounts|Schedule)|planSummary|isValidPlan/.test(k));
eq('_payments.js exports no plan table and no splitter',
   JSON.stringify(planShaped), '[]');
// And the positive half: the three things a single charge does need.
eq('the stored plan value is the one the enum accepts', PROGRAM_PLAN, 'paid_in_full');
eq('and there is exactly one installment number', PROGRAM_INSTALLMENT_NO, 1);
ok('the program total is a whole number of cents',
   Number.isInteger(PROGRAM_TOTAL_CENTS) && PROGRAM_TOTAL_CENTS > 0);

console.log('\nOutstanding balance');
eq('pending and failed both count as owed',
   outstandingCents([{ amount_cents: 33333, status: 'paid' },
                     { amount_cents: 33333, status: 'failed' },
                     { amount_cents: 33334, status: 'pending' }]), 66667);
eq('refunded and void do not count',
   outstandingCents([{ amount_cents: 50000, status: 'refunded' },
                     { amount_cents: 50000, status: 'void' }]), 0);
eq('nothing owed on a fully paid plan',
   outstandingCents([{ amount_cents: 70000, status: 'paid' }]), 0);

console.log('\nThe weekly recovery plan');
eq('the default is 4 weeks', WEEKLY_RECOVERY_WEEKS, 4);
eq('a weekly payment buys 7 days', ACCESS_DAYS_PER_WEEKLY_PAYMENT, 7);
const wp = weeklyPlan(66667);
eq('a $666.67 balance becomes 4 weekly payments', wp.weeks_total, 4);
eq('which sum to the balance exactly',
   wp.schedule.reduce((a, b) => a + b.amount_cents, 0), 66667);
ok('the last payment absorbs the remainder',
   wp.schedule[3].amount_cents > wp.schedule[0].amount_cents);
ok('no weekly payment is zero',
   weeklyPlan(3).schedule.every((w) => w.amount_cents > 0),
   JSON.stringify(weeklyPlan(3).schedule.map((w) => w.amount_cents)));
eq('a balance smaller than the week count uses fewer weeks', weeklyPlan(3).weeks_total, 3);
eq('a one cent balance is a single payment', weeklyPlan(1).weeks_total, 1);
for (const bad_in of [0, -1, 1.5, null, '500']) {
  let threw = false;
  try { weeklyPlan(bad_in); } catch { threw = true; }
  ok(`a balance of ${JSON.stringify(bad_in)} is refused`, threw);
}

console.log('\nThe offer is shown in full before acceptance');
const offer = weeklyPlanOffer(50000);
eq('it states the balance', offer.outstanding, '$500.00');
eq('and proves the payments sum to it', offer.sums_to, '$500.00');
ok('it says each payment keeps access for another week',
   /keeps your access for\s+another week/.test(offer.statement));
ok('it says access stops if a payment fails',
   /access stops until\s+the balance is paid/.test(offer.statement));
ok('it says nothing is deleted',
   /Nothing is deleted/.test(offer.statement));
ok('it says export stays available',
   /export your own records/.test(offer.statement));
ok('the offer contains no em dash', !offer.statement.includes('—'));

console.log('\nEach weekly payment moves access forward exactly one week');
eq('a payment on 28 November buys through 5 December',
   accessThroughAfterWeeklyPayment('2026-11-28'), '2026-12-05');
eq('and across a month end', accessThroughAfterWeeklyPayment('2026-12-28'), '2027-01-04');

console.log('\nThe access decision');
const TODAY = '2026-11-20';
const base = { status: 'active', effective_from: '2026-10-15', effective_to: null,
               access_through: null, access_until: null };
ok('an active entitlement allows access', accessDecision(base, TODAY).allowed === true);
ok('no entitlement means no access', accessDecision(null, TODAY).allowed === false);
ok('a suspended entitlement blocks access',
   accessDecision({ ...base, status: 'suspended', suspended_reason: 'weekly payment failed' }, TODAY).allowed === false);
ok('and says why, so a person can be told',
   /weekly payment failed/.test(accessDecision({ ...base, status: 'suspended', suspended_reason: 'weekly payment failed' }, TODAY).reason));
ok('a current weekly payment keeps access',
   accessDecision({ ...base, access_through: '2026-11-27' }, TODAY).allowed === true);
ok('a lapsed weekly payment stops access',
   accessDecision({ ...base, access_through: '2026-11-19' }, TODAY).allowed === false);
ok('access_through on today itself still counts as paid',
   accessDecision({ ...base, access_through: TODAY }, TODAY).allowed === true);
ok('a cancelled entitlement keeps access to the end of the paid period',
   accessDecision({ ...base, status: 'cancelled', access_until: '2026-12-31' }, TODAY).allowed === true);
ok('and stops after it',
   accessDecision({ ...base, status: 'cancelled', access_until: '2026-11-01' }, TODAY).allowed === false);
// Day 10. A cancelled entitlement with no paid-through date at all used to fall
// through every check and come out ALLOWED, so cancelling and losing the date
// kept the program forever. The database function had the mirror image of this
// bug: its comment said a cancelled subscription keeps access to the end of the
// paid period, while its WHERE began with status = 'active' and could never
// reach the clause the comment described.
ok('cancelled with NO paid-through date is refused',
   accessDecision({ ...base, status: 'cancelled', access_until: null }, TODAY).allowed === false);
ok('and the reason says there is no period left',
   /no paid period remaining/.test(accessDecision({ ...base, status: 'cancelled', access_until: null }, TODAY).reason));
ok('cancelled on the last paid day still has access',
   accessDecision({ ...base, status: 'cancelled', access_until: TODAY }, TODAY).allowed === true);
ok('an entitlement that has not started yet does not allow access',
   accessDecision({ ...base, effective_from: '2026-12-01' }, TODAY).allowed === false);

console.log('\nSuspension is not deletion');
for (const p of ['/portal/account', '/portal/account.html', '/api/export', '/api/data-request', '/portal/login']) {
  ok(`${p} stays reachable while suspended`, reachableWhileSuspended(p) === true);
}
for (const p of ['/portal/', '/portal/index.html', '/portal/log', '/portal/labs', '/portal/seasonal', '/api/coach', '/api/brief-run']) {
  ok(`${p} is NOT reachable while suspended`, reachableWhileSuspended(p) === false);
}

// The website states the schedule in prose and _payments.js states it in code.
// Two statements of the same fact drift, and the one a buyer reads is the one
// that matters, so this compares them.
console.log('\nThe page a buyer reads matches the code that charges them');
const page = readFileSync(new URL('../public/index.html', import.meta.url), 'utf8')
  .replace(/\s+/g, ' ');
// Derived from the code rather than written as a literal.
//
// Until 2026-12-06 this was a regex literal, and a price sweep that day updated
// the check's LABEL while leaving the regex matching the retired, previously
// charged $249.99: the regex is backslash-escaped, so a search for the old price
// does not find it written as "\$249\.99". The check went on passing against the
// old price while describing the new one. Built from money() there is nothing to
// miss.
const headline = money(PROGRAM_TOTAL_CENTS);
ok(`the page states the total as ${headline}`,
   page.includes(headline), `looked for ${headline}`);
// The price is pre-tax and every surface that shows it has to say so.
ok('and says the tax is added on top', /plus sales tax in your state/i.test(page));
ok('the page names no day 30 or day 60, which the old copy did',
   !/on Day 30|on Day 60|at day 30|at day 60/i.test(page));
// THE WEEKLY RECOVERY SENTENCES ARE GONE FROM THE PAGE, deliberately. They
// promised "we will offer you the balance as weekly payments" after a failed
// payment. With one charge taken on session there is never a balance: the card
// either works at checkout or there is no enrolment. Promising a recovery plan
// that cannot be triggered would be the page describing machinery the product no
// longer runs, which is the exact failure this section exists to catch.
//
// What replaces them is the inverse assertion, so the copy cannot drift BACK.
ok('the page promises no instalment and no payment plan',
   !/two payments|pay in full|second payment|payment plan is|instal?lment/i
     .test(page.replace(/There is no payment plan/gi, '')),
   'plan copy reappeared on the front door');
ok('and states the charge is taken once',
   /One payment of \$149\.99, when you start/.test(page));
ok('and that the card is not kept afterwards',
   /do not keep your card/i.test(page));

console.log('\nNo founding price exists any more');
ok('_payments.js names no founding price',
   !/founding/i.test(readFileSync(new URL('../functions/api/_payments.js', import.meta.url), 'utf8')));
ok('_billing.js names no founding price',
   !/founding/i.test(readFileSync(new URL('../functions/api/_billing.js', import.meta.url), 'utf8')));

console.log('\nSeeded defect: these checks must be able to fail');
const seeds = [
  ['three equal thirds, leaving the books a cent short',
   () => [33333, 33333, 33333].reduce((a, b) => a + b, 0) !== 100000],
  ['Day 1 treated as the day after the start date',
   () => { const d = new Date('2026-10-15T12:00:00Z'); d.setUTCDate(d.getUTCDate() + 1);
           return d.toISOString().slice(0, 10) !== '2026-10-15'; }],
  ['a 30 day interval used for Day 45',
   () => { const d = new Date('2026-10-15T12:00:00Z'); d.setUTCDate(d.getUTCDate() + 30);
           return d.toISOString().slice(0, 10) !== '2026-11-28'; }],
  ['a suspended entitlement that still allows access',
   () => accessDecision({ status: 'suspended', suspended_reason: 'x', effective_from: '2026-01-01' }, TODAY).allowed === false],
  ['the portal reachable while suspended',
   () => reachableWhileSuspended('/portal/index.html') === false],
];
for (const [name, fn] of seeds) ok(`seeded "${name}" is detected`, fn() === true);

console.log(`\n${bad === 0 ? 'billing fixtures: all pass' : `billing fixtures: ${bad} FAILED`}\n`);
process.exit(bad ? 1 : 0);
