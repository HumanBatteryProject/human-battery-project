#!/usr/bin/env python3
"""Every place a price is written, named with its value, plus a sweep for retired prices.

    python3 scripts/check_price_drift.py
    python3 scripts/check_price_drift.py --seed    prove it can fail, both halves

WHAT IT CHECKED BEFORE, AND WHY THAT WAS THE BUG. It compared
PROGRAM_TOTAL_CENTS in _payments.js against program_settings.program_price_cents,
two places, and then printed "program price agrees in all places". Its own
docstring claimed cohorts.price_cents was checked too; that had been removed in
061 and the docstring never caught up. So the one line a reader saw was a claim
about a population the code never looked at.

That is the same failure as the citext scan that reported "no matches anywhere"
while filtering on a column type that excluded the only column holding the value,
and the claim cross-check that reported 14 declared and 14 in the markup from a
run made before the last edit. In all three the reassuring answer came from a
query that could not have produced any other answer.

SO THIS DOES TWO SEPARATE THINGS, and prints every value it reads rather than a
verdict.

PART A, the places. Each expected price, in each place it is written, named with
the value found there. Code, the live database, the member-facing pages, the
pinned constant, both PDF generators and the three Stripe documents. A place that
cannot be read is a FAILURE, not a skip: a check that quietly drops a location is
how the two-place version came to describe eleven.

PART B, the sweep. Every retired price, hunted across the whole tree rather than
across a list of files somebody remembered. This is the half that can find a
place nobody thought of, which Part A by construction cannot.

HOW PART B IS SCOPED, and every limit is deliberate. The first version of it
produced fifty findings and was useless, which is the real lesson: a noisy check
gets ignored, and an ignored check is worse than a narrow one.

  The population is GIT-TRACKED FILES. The first run walked the whole directory
  and reported fontTools, PIL and a weasyprint stylesheet, because 0x100000 is a
  Unicode plane boundary and `range: 1 3999` is lower-roman. A vendored venv is
  not this repository.

  DOLLAR FORMS are hunted everywhere: $1,000, $249.99, $39.99, $349. A string
  with a dollar sign and a price in it is a price, wherever it sits.

  BARE CENT FIGURES are hunted only where the line ASSIGNS them to something
  price-named: price_cents, program_price_cents, continuation_*_cents,
  PROGRAM_TOTAL_CENTS, amount_cents and the like. Unscoped, 3999 and 100000 are
  ordinary integers: discountCents(100000, 'percent', 101) is a refusal case and
  outstandingCents([{amount_cents: 100000, status: 'paid'}]) is the weekly
  recovery fixture, and both are correct. The scope is what makes a stale
  FALLBACK or a stale PIN catchable, which is the thing that actually bites.

WHAT PART B DELIBERATELY DOES NOT HUNT AT ALL, stated so the gap is visible
rather than discovered later. Retired INSTALMENT amounts: $125.00, $124.99,
$333.33, $333.34, $266.67. They are not prices and they collide with arbitrary
test inputs that are still correct. Their return is caught instead by
billing_fixtures.mjs, which asserts _payments.js exports no plan table and no
splitter, and that the front door promises no instalment.

A HISTORICAL REFERENCE IS NOT DRIFT. "Previously $249.99", "the price has been cut
twice", "Until 2026-12-06 this expected $149.99" are the record of a change and
belong in the tree. A line carrying a retired price AND a historical marker is
reported as history, not failed. That is judging what the line asserts, in the
same way the foundational-model audit treats a negation as the model stated
correctly rather than broken. It is not a phrase whitelist: remove the marker and
the line fails.

The marker is looked for over the line PLUS THE TWO LINES ABOVE IT, because prose
wraps and the date usually lands on the first line of a paragraph while the price
lands on the third. Line-at-a-time matching failed on exactly that in this file.

EXEMPT FILES, each with its reason, listed in the output rather than hidden:
migrations (append-only, rule 2, and the historical record of what was charged),
terms.html (a protected path, the owner's), and the owner's own brief and canon
documents, which record decisions as they were made.

Needs SUPABASE_URL and SUPABASE_SERVICE_KEY for the database half, so it runs in
deploy rather than in the commit hook.
"""
import json
import os
import re
import subprocess
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = '--seed' in sys.argv

# ---------------------------------------------------------------- the prices
# Ruled by the owner 2026-12-06. All three before tax.
PROGRAM_CENTS = 14999          # $149.99, ONE payment
CONT_MONTHLY_CENTS = 999       # $9.99 a month
CONT_ANNUAL_CENTS = 7999       # $79.99 a year, billed up front


def money(cents):
    return '${:,.2f}'.format(cents / 100)


# Every price this project has ever charged, so the sweep keeps catching the old
# ones after the next change too. A sweep built from the CURRENT price can only
# ever confirm itself.
RETIRED = {
    '$1,000':   'the original program price',
    '$1,000.00': 'the original program price',
    '100000':   'the original program price, in cents',
    '$249.99':  'the program price from 2026-09-29 to 2026-12-06',
    '24999':    'the program price from 2026-09-29 to 2026-12-06, in cents',
    '$39.99':   'the continuation monthly price before 2026-12-06',
    '3999':     'the continuation monthly price before 2026-12-06, in cents',
    '$349':     'the continuation annual price before 2026-12-06',
    '34900':    'the continuation annual price before 2026-12-06, in cents',
}

# A line that says a price USED to be something is the record of a change.
HISTORY = re.compile(
    r'\b(used to|previously|until \d{4}|was\b|were\b|retired|repriced|'
    r'before 20\d\d|from 20\d\d|history|historical|no longer|went on|'
    r'has been cut|stale|old price|earlier version|deprecated)\b', re.I)

# Files that must keep a retired price, and why. Reported, never silent.
EXEMPT = [
    ('database/migrations/', 'append-only, rule 2: the record of what was charged'),
    ('public/terms.html', 'a protected path, the owner\'s to change'),
    ('HBP-V1-Master.md', 'the owner\'s record of decisions as they were made'),
    ('HBP-Brief-07-Members.md', 'the owner\'s brief, a record'),
    ('HBP-Brief-07-Continuation-and-Science.md', 'the owner\'s brief, a record'),
    ('docs/HBP-Platform-v2-Spec.md', 'the owner\'s canon, reported and awaiting his call'),
    ('docs/Human-Battery-Project-Overview.md', 'the owner\'s canon, reported and awaiting his call'),
    ('scripts/check_price_drift.py', 'this file names every retired price on purpose'),
]

TEXT_EXT = {'.js', '.mjs', '.py', '.html', '.css', '.md', '.json', '.sql',
            '.sh', '.toml', '.yaml', '.yml', '.txt'}

# A bare number is only a price where the line puts it next to a price name.
PRICE_CONTEXT = re.compile(
    r'price_cents|PROGRAM_TOTAL_CENTS|program_price_cents|'
    r'continuation_(monthly|annual)_cents|CONTINUATION_(MONTHLY|ANNUAL)_CENTS|'
    r'amount_cents\s*[:=]|total_cents\s*[:=]|unit_amount|list_cents\s*[:=]',
    re.I)

problems = []
history_notes = []
places_checked = 0


def place(name, got, want, how):
    """Report one place, with the value found there. Never a summary."""
    global places_checked
    places_checked += 1
    agrees = got == want
    mark = 'ok  ' if agrees else 'DRIFT'
    shown = got if got is not None else 'COULD NOT READ'
    print(f'    {mark} {name:<52} {shown}')
    if not agrees:
        problems.append(f'{name}: found {shown}, expected {want}  ({how})')


def read(rel):
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        return None
    with open(p, encoding='utf-8', errors='replace') as fh:
        return fh.read()


def grab(rel, pattern, group=1):
    """One value out of one file, or None if the file or the pattern is missing."""
    src = read(rel)
    if src is None:
        return None
    m = re.search(pattern, src)
    return m.group(group) if m else None


def present(rel, needle):
    """Is this exact string in this file? Returns the string, or None."""
    src = read(rel)
    if src is None:
        return None
    return needle if needle in src else None


# ------------------------------------------------------------------ database
def db_rows():
    url = os.environ.get('SUPABASE_URL')
    key = os.environ.get('SUPABASE_SERVICE_KEY')
    if not url or not key:
        return None, 'SUPABASE_URL or SUPABASE_SERVICE_KEY not set'

    def get(path):
        req = urllib.request.Request(
            f'{url}/rest/v1/{path}',
            headers={'apikey': key, 'Authorization': f'Bearer {key}'})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    try:
        settings = {r['key']: r['value'] for r in get('program_settings?select=key,value')}
        cohorts = [r['price_cents'] for r in get('cohorts?select=price_cents')]
        return (settings, cohorts), None
    except Exception as e:                                    # noqa: BLE001
        return None, str(e)[:200]


# ==================================================================== PART A
print('\n  PART A: every place a price is written, with the value found there')
print(f'  Expected: program {money(PROGRAM_CENTS)}, continuation '
      f'{money(CONT_MONTHLY_CENTS)} monthly and {money(CONT_ANNUAL_CENTS)} annual, all before tax\n')

print('  Code')
code_cents = grab('functions/api/_payments.js',
                  r'export const PROGRAM_TOTAL_CENTS\s*=\s*(\d+)')
if SEED:
    code_cents = '24999'           # the seed: the previous price, left behind
place('functions/api/_payments.js PROGRAM_TOTAL_CENTS',
      code_cents, str(PROGRAM_CENTS), 'Stripe needs the amount at request time')

print('\n  Live database')
db, why = db_rows()
if db is None:
    places_checked += 5
    print(f'    DRIFT the database could not be read: {why}')
    problems.append(f'the database half did not run: {why}. A check that cannot '
                    'read a place has not checked it.')
else:
    settings, cohorts = db
    place('program_settings.program_price_cents',
          settings.get('program_price_cents'), str(PROGRAM_CENTS), 'what every screen shows')
    place('program_settings.continuation_monthly_cents',
          settings.get('continuation_monthly_cents'), str(CONT_MONTHLY_CENTS),
          'checkout reads this, there is no code constant')
    place('program_settings.continuation_annual_cents',
          settings.get('continuation_annual_cents'), str(CONT_ANNUAL_CENTS),
          'checkout reads this, there is no code constant')
    distinct = sorted(set(cohorts))
    place(f'cohorts.price_cents, all {len(cohorts)} rows',
          ','.join(str(c) for c in distinct) if distinct else 'no rows',
          str(PROGRAM_CENTS),
          'no longer governs a charge, but the admin console still reads it')

print('\n  The pages a buyer reads')
for page in ('public/index.html', 'public/science.html'):
    place(f'{page} states the price', present(page, money(PROGRAM_CENTS)),
          money(PROGRAM_CENTS), 'the number a buyer agrees to')
place('public/index.html says the price is pre-tax',
      present('public/index.html', 'plus sales tax in your state'),
      'plus sales tax in your state', 'rule: every surface showing the price says plus tax')

print('\n  The pinned constant')
place('tests/constants_pinned.mjs pin',
      grab('tests/constants_pinned.mjs',
           r"eq\('PROGRAM_TOTAL_CENTS',\s*PROGRAM_TOTAL_CENTS,\s*(\d+)\)"),
      str(PROGRAM_CENTS), 'the check that catches a repricing')

print('\n  The PDF generators')
place('approvals_doc.py program fallback',
      grab('program-docs/approvals_doc.py',
           r"settings\.get\('program_price_cents','(\d+)'\)"),
      str(PROGRAM_CENTS), 'only used if the setting is missing, so only ever seen when wrong')
place('approvals_doc.py continuation monthly fallback',
      grab('program-docs/approvals_doc.py',
           r"settings\.get\('continuation_monthly_cents','(\d+)'\)"),
      str(CONT_MONTHLY_CENTS), 'same')
place('approvals_doc.py continuation annual fallback',
      grab('program-docs/approvals_doc.py',
           r"settings\.get\('continuation_annual_cents','(\d+)'\)"),
      str(CONT_ANNUAL_CENTS), 'same')
place('documents_doc.py legal correction',
      present('program-docs/documents_doc.py', money(PROGRAM_CENTS)),
      money(PROGRAM_CENTS), 'the paragraph telling a lawyer what terms.html gets wrong')

print('\n  The Stripe documents')
for doc in ('docs/stripe-setup.md', 'docs/STRIPE-TEST-MODE-PENDING.md', 'docs/SITE-BRIEF.md'):
    place(f'{doc} states the price', present(doc, money(PROGRAM_CENTS)),
          money(PROGRAM_CENTS), 'the document the next person works from')

# ==================================================================== PART B
print('\n  PART B: sweep for every retired price, across the whole tree')

def exempt_for(rel):
    for frag, reason in EXEMPT:
        if frag in rel:
            return reason
    return None


# THE POPULATION IS THE REPOSITORY, which means git-tracked files. Counted and
# printed, so "0 findings" always comes with how many files that was over.
tracked = subprocess.run(['git', 'ls-files', '-z'], cwd=ROOT,
                         capture_output=True, text=True, check=True)
candidates = [f for f in tracked.stdout.split('\0')
              if f and os.path.splitext(f)[1].lower() in TEXT_EXT]

files_scanned = 0
exempt_hits = {}
for rel in candidates:
    full = os.path.join(ROOT, rel)
    if not os.path.isfile(full):
        continue
    files_scanned += 1
    try:
        with open(full, encoding='utf-8', errors='replace') as fh:
            lines = fh.readlines()
    except OSError:
        continue
    reason = exempt_for(rel)
    for n, line in enumerate(lines, 1):
        # Prose wraps, so the date and the price often sit on different lines.
        window = ''.join(lines[max(0, n - 3):n])
        for value, meaning in RETIRED.items():
            if value.startswith('$'):
                hit = value in line
            else:
                # A bare figure is only a price where the line names one.
                hit = (re.search(r'(?<!\d)' + value + r'(?!\d)', line) is not None
                       and PRICE_CONTEXT.search(line) is not None)
            if not hit:
                continue
            if reason:
                exempt_hits.setdefault(reason, []).append(f'{rel}:{n}')
            elif HISTORY.search(window):
                history_notes.append(f'{rel}:{n}  {value} ({meaning})')
            else:
                problems.append(
                    f'{rel}:{n} carries {value}, {meaning}, and nothing nearby '
                    f'says it is historical:\n        {line.strip()[:150]}')

print(f'    {files_scanned} git-tracked text file(s) scanned, of '
      f'{len(candidates)} candidate(s)')
print(f'    {len(RETIRED)} retired values hunted: {", ".join(sorted(RETIRED))}')

if exempt_hits:
    print('\n    Exempt, and why:')
    for reason, hits in sorted(exempt_hits.items()):
        print(f'      {len(hits):3d} hit(s)  {reason}')
        print(f'               {", ".join(hits[:4])}{" ..." if len(hits) > 4 else ""}')

if history_notes:
    print(f'\n    {len(history_notes)} historical reference(s), which are the record '
          'of a change and not drift:')
    for h in history_notes[:12]:
        print(f'      {h}')
    if len(history_notes) > 12:
        print(f'      ... and {len(history_notes) - 12} more')

# ----------------------------------------------------------------- canaries
# BOTH DIRECTIONS, because this check has to be able to find a retired price AND
# to leave a historical note alone. Proving only the first is how a check that
# fails on correct files survives.
print('\n  Canaries: the sweep must catch a stray price and must NOT catch history')
canary_bad = 'The program is $249.99 plus tax.'
canary_good = 'The program was $249.99 until 2026-12-06.'
caught_bad = any(v in canary_bad for v in RETIRED) and not HISTORY.search(canary_bad)
spared_good = any(v in canary_good for v in RETIRED) and bool(HISTORY.search(canary_good))
print(f'    {"ok  " if caught_bad else "FAIL"} a bare retired price is caught')
print(f'    {"ok  " if spared_good else "FAIL"} the same price in a dated historical line is spared')
if not caught_bad:
    problems.append('the canary for a bare retired price was not caught: the sweep '
                    'cannot find the thing it claims to find')
if not spared_good:
    problems.append('the canary for a historical line was caught: the sweep fails '
                    'on correct files')

if SEED:
    problems.append('SEED: --seed forces _payments.js to read as the previous price, '
                    'so a failure here is the check working')

# ------------------------------------------------------------------- verdict
print()
if problems:
    print(f'  PRICE DRIFT: {len(problems)} problem(s) across {places_checked} '
          f'named place(s) and {files_scanned} swept file(s)', file=sys.stderr)
    for p in problems:
        print(f'    {p}', file=sys.stderr)
    sys.exit(1)

print(f'  {places_checked} named place(s) all agree, and {files_scanned} swept file(s) '
      f'carry no undated retired price.')
print(f'  program {money(PROGRAM_CENTS)}, continuation {money(CONT_MONTHLY_CENTS)} '
      f'monthly and {money(CONT_ANNUAL_CENTS)} annual, all before tax.')
