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

WHAT IT CHECKS, and nothing more. For each module in functions/api: every name
that another module in functions/api exports, that this module CALLS, must be
bound here by an import, a declaration or a parameter. Globals, Web APIs and
Node builtins are not its business. A call reached through a dot is a method
and is not this name.

WHAT IT DOES NOT CHECK. It is file-scope, not block-scope: a name bound
anywhere in a file counts as bound everywhere in it, so a genuine missing
import that shares a name with a parameter or a local in the same file is
missed. Narrowing that needs a real JavaScript parser and there is none in
this repository; the nearest thing installed is esbuild, which exposes no AST.
It does not check that an imported name EXISTS in the module it is imported
from, and it does not look outside functions/api.

IT FAILS LOUDLY WHEN IT CANNOT READ A FILE. blank() raises on an unterminated
string, comment, template or regex, and that is reported as a finding rather
than swallowed. The whole reason this file was rewritten on 2026-12-28 is that
it had been silently unable to read 24 lines of research-run.js, and silence
was the problem: a checker that cannot see its input must say so.
"""
import os
import re
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = os.path.join(ROOT, 'functions', 'api')
SEED = '--seed' in sys.argv


class LexError(Exception):
    """The lexer could not finish a file. Loud, never silent."""


def blank(src):
    """Blank comments and string TEXT in one pass, preserving every line number.

    This replaces five sequential regex substitutions that could not work,
    because they decided what was a comment before they knew what was a string.
    Two separate phantom comments came out of that order:

      research-run.js:85 is `accept: '*/*'`. The /* inside that string opened a
      block comment which ran to the next */ and swallowed 24 lines, so the
      checker could not see a const declared at line 98 and reported it as a
      missing import. Anything else in those 24 lines was equally invisible.

      Roughly forty strings in functions/api are URLs. The // in `https://`
      opened a line comment and blanked the rest of every one of those lines.

    A single left-to-right pass cannot have either fault: a /* inside a string
    is string text, and a quote inside a comment is comment text, because the
    scanner always knows which it is already in.

    WHAT IS BLANKED. Comment bodies and string bodies become spaces. The same
    number of characters and the same newlines come out, so a line number in a
    report is the line number in the file.

    WHAT IS KEPT. The contents of a template `${...}` are kept, because they
    are code: `${total(x)}` is a call. The old version blanked whole template
    literals and could not see those calls at all.

    REGEX LITERALS are tracked too, and they have to be. `/'/` would otherwise
    open a string on its quote and desync everything after it, which is the
    same failure in a third costume. A `/` starts a regex only where a value
    cannot already have ended, which is the standard test and is why the
    previous significant character is carried along.

    IT FAILS LOUDLY. A file that ends inside a string, comment or template
    raises LexError rather than returning a half-read file. A checker that
    cannot read its input must say so, not report that it found nothing.
    """
    out = []
    i, n = 0, len(src)
    # Stack of open template literals, so `${ }` nesting is tracked.
    tmpl_depth = []
    brace_depth = 0
    prev = ''          # previous significant character, for the regex test

    def keep(c):
        out.append(c)

    def hide(c):
        out.append('\n' if c == '\n' else ' ')

    while i < n:
        c = src[i]
        two = src[i:i + 2]

        if two == '//':
            while i < n and src[i] != '\n':
                hide(src[i]); i += 1
            continue
        if two == '/*':
            start = i
            hide(src[i]); hide(src[i + 1]); i += 2
            closed = False
            while i < n:
                if src[i:i + 2] == '*/':
                    hide(src[i]); hide(src[i + 1]); i += 2
                    closed = True
                    break
                hide(src[i]); i += 1
            if not closed:
                raise LexError(f'unterminated block comment opened at offset {start}')
            prev = ' '
            continue
        if c in '"\'':
            quote = c
            keep(c); i += 1
            while i < n and src[i] != quote:
                if src[i] == '\\':
                    hide(src[i]); i += 1
                    if i < n:
                        hide(src[i]); i += 1
                    continue
                if src[i] == '\n':
                    raise LexError(f'unterminated {quote} string near offset {i}')
                hide(src[i]); i += 1
            if i >= n:
                raise LexError(f'unterminated {quote} string at end of file')
            keep(src[i]); i += 1
            prev = quote
            continue
        if c == '`':
            keep(c); i += 1
            tmpl_depth.append(brace_depth)
            while i < n:
                if src[i] == '\\':
                    hide(src[i]); i += 1
                    if i < n:
                        hide(src[i]); i += 1
                    continue
                if src[i] == '`':
                    keep(src[i]); i += 1
                    tmpl_depth.pop()
                    break
                if src[i:i + 2] == '${':
                    # Code. Hand it back to the main loop by breaking out and
                    # letting the scanner continue normally until the matching }.
                    keep(src[i]); keep(src[i + 1]); i += 2
                    depth = 1
                    while i < n and depth:
                        # Nested strings and comments inside the interpolation
                        # are handled by recursing on the slice.
                        if src[i] == '{':
                            depth += 1
                        elif src[i] == '}':
                            depth -= 1
                            if depth == 0:
                                break
                        if src[i] in '"\'`' :
                            j = _skip_literal(src, i)
                            out.append(blank(src[i:j]))
                            i = j
                            continue
                        if src[i:i + 2] in ('//', '/*'):
                            j = _skip_comment(src, i)
                            for ch in src[i:j]:
                                hide(ch)
                            i = j
                            continue
                        keep(src[i]); i += 1
                    if i < n:
                        keep(src[i]); i += 1    # the closing }
                    continue
                hide(src[i]); i += 1
            else:
                raise LexError('unterminated template literal')
            prev = '`'
            continue
        if c == '/' and _regex_can_start(prev):
            start = i
            keep(c); i += 1
            in_class = False
            closed = False
            while i < n:
                if src[i] == '\\':
                    hide(src[i]); i += 1
                    if i < n:
                        hide(src[i]); i += 1
                    continue
                if src[i] == '[':
                    in_class = True
                elif src[i] == ']':
                    in_class = False
                elif src[i] == '/' and not in_class:
                    keep(src[i]); i += 1
                    closed = True
                    break
                elif src[i] == '\n':
                    raise LexError(f'unterminated regex opened at offset {start}')
                hide(src[i]); i += 1
            if not closed:
                raise LexError(f'unterminated regex opened at offset {start}')
            while i < n and src[i].isalpha():      # flags
                keep(src[i]); i += 1
            prev = '/'
            continue

        if c == '{':
            brace_depth += 1
        elif c == '}':
            brace_depth -= 1
        keep(c)
        if not c.isspace():
            prev = c
        i += 1

    if tmpl_depth:
        raise LexError('unterminated template literal at end of file')
    return ''.join(out)


def _skip_literal(src, i):
    """Index just past the string or template literal starting at i."""
    q = src[i]
    j = i + 1
    while j < len(src):
        if src[j] == '\\':
            j += 2
            continue
        if src[j] == q:
            return j + 1
        j += 1
    raise LexError(f'unterminated {q} literal at offset {i}')


def _skip_comment(src, i):
    """Index just past the comment starting at i."""
    if src[i:i + 2] == '//':
        j = src.find('\n', i)
        return len(src) if j < 0 else j
    j = src.find('*/', i + 2)
    if j < 0:
        raise LexError(f'unterminated block comment at offset {i}')
    return j + 2


# A `/` opens a regex only where a value could not already have ended. After an
# identifier, a number, a closing bracket or a closing paren it is division.
_VALUE_END = set(')]}')


def _regex_can_start(prev):
    if prev == '':
        return True
    if prev.isalnum() or prev in '_$':
        return False
    if prev in _VALUE_END:
        return False
    return True


def strip_noise(src):
    """Comments and string bodies out, so a name in prose is not a use.

    Both false positives this produced on its first run were names inside
    comments: "Thrown by ask() when generation is paused" and a header comment
    naming safetyBlock() as the Safety gate.
    """
    return blank(src)


def exports_of(raw):
    """name -> set of files exporting it."""
    exported = {}
    for f, src in raw.items():
        for m in re.finditer(r'export\s+(?:async\s+)?function\s+(\w+)', src):
            exported.setdefault(m.group(1), set()).add(f)
        for m in re.finditer(r'export\s+(?:const|let|class)\s+(\w+)', src):
            exported.setdefault(m.group(1), set()).add(f)
    return exported


# Keywords that take a parenthesised head which is NOT a parameter list.
# `catch` is deliberately absent: catch (err) really does bind err.
_NOT_PARAMS = {'if', 'for', 'while', 'switch', 'with', 'return', 'typeof',
               'instanceof', 'in', 'of', 'new', 'delete', 'void', 'await',
               'yield', 'do', 'else', 'case'}

_IDENT_BEFORE = re.compile(r'([A-Za-z_$][\w$]*)\s*$')


def _match_paren(src, i):
    """Index just past the ) matching the ( at i, or -1."""
    depth = 0
    while i < len(src):
        if src[i] == '(':
            depth += 1
        elif src[i] == ')':
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    return -1


def _names_in_params(text):
    """Binding names in a parameter list.

    Deliberately narrow rather than every identifier in the text. A key in
    `{ a: b }` binds b and not a, a default value may contain a call, and a
    default may reach through a member expression. Counting those as bindings
    would silence real findings, which is the direction that costs something.
    """
    names = set()
    for m in re.finditer(r'[A-Za-z_$][\w$]*', text):
        name = m.group(0)
        before = text[:m.start()].rstrip()
        after = text[m.end():].lstrip()
        if before.endswith('.'):
            continue                      # a member expression in a default
        if after.startswith('('):
            continue                      # a call in a default
        if after.startswith(':'):
            continue                      # a destructuring key, not the binding
        names.add(name)
    return names


def parameters(src):
    """Every name bound as a function parameter anywhere in this file.

    Added 2026-12-28. proposalVerdict(evaluate, candidate) in _research.js
    takes evaluate as a PARAMETER, injected by the caller so that the autonomy
    bounds are not reimplemented here. The checker knew about imports and about
    const/let/var/function/class and nothing about parameters, so a call to a
    parameter read exactly like a call to a missing import.

    THIS IS FILE-SCOPE, NOT BLOCK-SCOPE, and that is a real limit rather than
    an oversight. A name bound as a parameter in one function is treated as
    bound for the whole file, so a genuine missing import of the same name in
    a different function of the same file would be missed. Narrowing it needs
    a real JavaScript parser and there is none in this repository: the nearest
    thing installed is esbuild, which exposes no AST. The existing treatment of
    const and function was already file-scope, so this is the same resolution
    the check has always had, now stated.
    """
    names = set()
    i = 0
    while i < len(src):
        c = src[i]

        # x => ...   a single bare parameter
        if c == '=' and src[i:i + 2] == '=>':
            before = src[:i].rstrip()
            m = _IDENT_BEFORE.search(before)
            if m and not before[:m.start(1)].rstrip().endswith(')'):
                names.add(m.group(1))
            i += 2
            continue

        if c != '(':
            i += 1
            continue

        end = _match_paren(src, i)
        if end < 0:
            i += 1
            continue
        head = src[:i].rstrip()
        prev_word = _IDENT_BEFORE.search(head)
        word = prev_word.group(1) if prev_word else ''
        tail = src[end:].lstrip()

        is_params = False
        if word == 'function' or re.search(r'\bfunction\s+[\w$]*\s*$', head):
            is_params = True
        elif word == 'catch':
            is_params = True
        elif word in _NOT_PARAMS:
            is_params = False
        elif tail.startswith('=>'):
            is_params = True
        elif tail.startswith('{') and word:
            is_params = True            # method shorthand: name(args) { ... }

        if is_params:
            names |= _names_in_params(src[i + 1:end - 1])
        i += 1
    return names


def bindings(src):
    """Every name this file binds: imports, declarations and parameters."""
    names = parameters(src)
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
        try:
            src = strip_noise(raw[f])
        except LexError as e:
            # Not readable is not the same as clean, and this is the whole
            # lesson of the rewrite. Report it instead of scanning a file the
            # lexer has lost its place in.
            problems.append(f'{f} could not be read: {e}. The checker cannot '
                            f'say anything about this file.')
            continue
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
#   D  A FILE THAT CANNOT BE READ AT ALL. The common thread in all four
#      shipped failures is a checker that could not see its input and said
#      nothing. A file the lexer cannot finish must be REPORTED, never passed.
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

    # D. A file the lexer cannot finish. It must be REPORTED. Passing a file
    # you could not read is the fault this whole rewrite exists to remove.
    'shape_d.js': (
        'const s = "this string is never closed\n'
        'export function d() { return 1; }\n'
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
    'shape_d.js': {'<unreadable>'},
    '_lib.js': set(),
}


def seed():
    raw = dict(FIXTURE)
    problems = analyse(raw)
    got = {}
    for p in problems:
        f = p.split()[0]
        if ' could not be read' in p:
            got.setdefault(f, set()).add('<unreadable>')
            continue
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
    print('\n  fixture ok: all four blindness shapes are pinned')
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
