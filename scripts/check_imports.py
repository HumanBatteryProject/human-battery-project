#!/usr/bin/env python3
"""Every name a module uses from another module in this project must be imported.

    python3 scripts/check_imports.py
    python3 scripts/check_imports.py --seed   run the fixture suite

WHY THIS EXISTS. plan-run.js called attachPractices() without importing it. That
is not a syntax error, so `node --check` passed, and it is not a module-load
error, so importing the file passed too. It was a ReferenceError thrown inside a
request handler, which meant the planner failed for every member and the only
thing that noticed was the post-deploy failure-mode proof. The code was live by
then.

The gap was specific: a missing import is invisible to every check that does not
do scope analysis. This does the narrow version of that analysis, over the names
this project exports from its own modules, which is where the mistake happens.
"""
import os
import re
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = os.path.join(ROOT, 'functions', 'api')
SEED = '--seed' in sys.argv


def strip_noise(src):
    """Remove comments and string bodies, so a name mentioned in prose is not a use.

    Both false positives this produced on its first run were names inside
    comments: "Thrown by ask() when generation is paused" and a header comment
    naming safetyBlock() as the Safety gate.
    """
    src = re.sub(r'/\*.*?\*/', ' ', src, flags=re.S)
    src = re.sub(r'(?m)//.*$', ' ', src)
    src = re.sub(r'`(?:[^`\\]|\\.)*`', '``', src)
    src = re.sub(r"'(?:[^'\\\n]|\\.)*'", "''", src)
    src = re.sub(r'"(?:[^"\\\n]|\\.)*"', '""', src)
    return src


def exports_of(raw):
    """name -> set of files exporting it."""
    exported = {}
    for f, src in raw.items():
        for m in re.finditer(r'export\s+(?:async\s+)?function\s+(\w+)', src):
            exported.setdefault(m.group(1), set()).add(f)
        for m in re.finditer(r'export\s+(?:const|let|class)\s+(\w+)', src):
            exported.setdefault(m.group(1), set()).add(f)
    return exported


def bindings(src):
    """Every name this file binds: imports and local declarations."""
    names = set()
    for m in re.finditer(r'import\s*\{([^}]*)\}\s*from', src, re.S):
        for part in m.group(1).split(','):
            part = part.strip()
            if part:
                names.add(re.split(r'\s+as\s+', part)[-1].strip())
    for m in re.finditer(r'import\s+(\w+)\s*(?:,|from)', src):
        names.add(m.group(1))
    for m in re.finditer(r'(?:export\s+)?(?:async\s+)?function\s+(\w+)', src):
        names.add(m.group(1))
    for m in re.finditer(r'(?:export\s+)?(?:const|let|var|class)\s+(\w+)', src):
        names.add(m.group(1))
    return names


def analyse(raw, drop=None):
    """raw is {filename: source}. Returns the list of problems."""
    exported = exports_of(raw)
    problems = []
    for f in sorted(raw):
        src = strip_noise(raw[f])
        bound = bindings(src)
        if drop and f == drop[0]:
            bound.discard(drop[1])
        for name, homes in exported.items():
            if f in homes or name in bound:
                continue
            # A call, not a mention. Never preceded by a dot, so `obj.observe()`
            # is a method and not this name.
            if re.search(r'(?<![\w.$])' + re.escape(name) + r'\s*\(', src):
                problems.append(f'{f} calls {name}() and does not import it. '
                                f'It is exported by {", ".join(sorted(homes))}.')
    return sorted(set(problems))


# ---------------------------------------------------------------------------
# THE FIXTURE
#
# Three shapes, and every one of them is a way a checker goes blind to the code
# it claims to read. This project has shipped that failure four times, so the
# shapes are pinned here rather than remembered:
#
#   A  A STRING THAT OPENS A PHANTOM COMMENT. research-run.js:85 contains
#      accept: '*/*'. Comments are stripped before strings, so the /* inside
#      that string opens a block comment that runs to the next */ and swallows
#      24 lines. Anything in them is unreadable, including a genuine fault.
#      Shape A plants a real missing import inside the swallowed region.
#
#   B  A BINDING AND ITS USE ON DIFFERENT LINES. check_brand's first version
#      required a CSS selector and its declaration to share a line and so
#      missed the loader. The same shape here is a parameter list that wraps,
#      which is how proposalVerdict(evaluate, candidate) is written.
#
#   C  THE TARGET INSIDE PROSE. check_brand's @keyframes regex matched the word
#      inside a comment and never saw the real at-rule. The same shape here is
#      an exported name named only in a sentence.
#
# B and C are NEGATIVE: the right answer is silence. A check is only half
# proved by making it fire.
# ---------------------------------------------------------------------------

FIXTURE = {
    '_lib.js': (
        'export function evaluate(a, b) { return a + b; }\n'
        'export function tag(x) { return x; }\n'
        'export function attachPractices(p) { return p; }\n'
        'export const RESEARCH_AUTONOMY_MODE = "review_all";\n'
    ),

    # A. The phantom comment, exactly as research-run.js writes it, with a
    # genuine missing import planted after it.
    'shape_a.js': (
        'async function eutils(path) {\n'
        "  const res = await fetch(path, { headers: { accept: '*/*' } });\n"
        '  return res.text();\n'
        '}\n'
        'export async function run() {\n'
        '  // attachPractices is NOT imported. This is the planted fault, and\n'
        '  // it sits where the phantom comment hides it.\n'
        '  return attachPractices(await eutils("x"));\n'
        '}\n'
        '/** A doc comment, whose closing marker ends the phantom region. */\n'
        'export const SHAPE_A_END = 1;\n'
    ),

    # B. A parameter list that wraps, and a local arrow binding. Neither is a
    # missing import. Both must be silent.
    'shape_b.js': (
        'export function proposalVerdict(\n'
        '  evaluate,\n'
        '  candidate,\n'
        ') {\n'
        '  return evaluate(candidate);\n'
        '}\n'
        'const tag = (\n'
        '  xml,\n'
        '  name,\n'
        ') => xml + name;\n'
        'export function useTag(x) { return tag(x); }\n'
    ),

    # C. The name only in prose. Must be silent.
    'shape_c.js': (
        '/**\n'
        ' * This module delegates to evaluate() from _lib.js, and the comment\n'
        ' * naming attachPractices() is prose and not a call.\n'
        ' */\n'
        '// tag() is also only mentioned here.\n'
        'export function noop() { return 1; }\n'
    ),
}

# What each fixture file must produce. A name here means "this must be
# reported"; an empty set means "this must be silent".
EXPECTED = {
    'shape_a.js': {'attachPractices'},
    'shape_b.js': set(),
    'shape_c.js': set(),
    '_lib.js': set(),
}


def seed():
    raw = dict(FIXTURE)
    problems = analyse(raw)
    got = {}
    for p in problems:
        f = p.split()[0]
        name = p.split(' calls ')[1].split('(')[0]
        got.setdefault(f, set()).add(name)

    failed = []
    print('  fixture:')
    for f in sorted(EXPECTED):
        want, have = EXPECTED[f], got.get(f, set())
        if want == have:
            verdict = ('reports ' + ', '.join(sorted(want))) if want else 'silent, correct'
            print(f'    {f:14} ok      {verdict}')
        else:
            missing, extra = want - have, have - want
            bits = []
            if missing:
                bits.append('DID NOT SEE ' + ', '.join(sorted(missing)))
            if extra:
                bits.append('FALSE POSITIVE ' + ', '.join(sorted(extra)))
            print(f'    {f:14} FAILED  {"; ".join(bits)}')
            failed.append(f)

    if failed:
        print(f'\n  FIXTURE FAILED: {", ".join(failed)}', file=sys.stderr)
        return 1
    print('\n  fixture ok: all three blindness shapes are pinned')
    return 0


def main():
    if SEED:
        return seed()

    files = sorted(f for f in os.listdir(API) if f.endswith('.js'))
    raw = {f: open(os.path.join(API, f), encoding='utf-8').read() for f in files}
    problems = analyse(raw)

    if problems:
        print('  IMPORT CHECK FAILED:', file=sys.stderr)
        for p in problems:
            print('   ', p, file=sys.stderr)
        return 1

    print(f'  imports ok: {len(files)} module(s), {len(exports_of(raw))} project '
          f'export(s), every cross-module call is imported')
    return 0


if __name__ == '__main__':
    sys.exit(main())
