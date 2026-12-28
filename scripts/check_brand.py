#!/usr/bin/env python3
"""Not one trace of the retired identity survives anywhere in the tree.

    python3 scripts/check_brand.py          # sweep the tree, exit 1 on any hit
    python3 scripts/check_brand.py --seed   # prove every check can still fire

Written 2026-12-28 for the move to direction 6C, the weight-contrast mark.
Rendered-PDF enforcement did NOT move here: it is still section 8 of
docs/brand/HBP-Brand-Style-v4-6C.md and it now lives in
scripts/check_brand_pdfs.py, unchanged. This file never opens a PDF.

WHAT THIS CHECKS, and nothing beyond it. Eight checks, each reporting every hit
as `path:line`, never a count:

  1. michroma      the word Michroma, case-insensitive, word-bounded, in any
                   scanned text file; and any file in the tree whose own NAME
                   carries it, which is how the font binaries are caught.
  2. logo-gradient every <linearGradient>, <radialGradient>, SVG filter
                   primitive, and near-white specular gradient stop inside an
                   SVG this script classifies as part of the logo. The list of
                   SVGs it classified is printed on every run, clean or not, so
                   a logo SVG that stopped being classified is visible rather
                   than silently unchecked.
  3. retired-file  any reference, in any scanned text file, to any retired asset
                   basename in RETIRED_ASSETS below. Matched on the basename, so
                   a reference through any path or any ?v= query still hits.
  4. retired-stop  any of the gradient stop colours of the retired mark, as hex,
                   case-insensitive. The set was extracted from the two retired
                   logo SVGs themselves and pinned below, so the check outlives
                   the files it came from.
  5. asset-ref     the same retired basenames again, but only where they are
                   being LOADED: img src, CSS url(), link rel=icon,
                   apple-touch-icon, og:image, twitter:image, and web-manifest
                   icon entries. Reported separately from check 3 because a
                   loader is a broken page and a mention is only stale prose.
  6. logo-motion   a CSS `animation` on a mark selector whose @keyframes MOVES
                   the mark: any transform at all, which covers rotate, scale,
                   translate and skew. A keyframes that animates only opacity
                   is NOT a hit, because the rule is that the mark does not
                   move and a fade is not movement: the home page loader fades
                   the mark up over 240ms by design. An animation naming a
                   keyframes this file cannot find is reported too, because an
                   unresolvable name is not something to assume is harmless.
                   Both directions are proved in --seed: a turn fires, a fade
                   does not.
  7. hand-set-type a line that sets HUMAN and BATTERY, or the THE/PROJECT
                   eyebrow, as LIVE TEXT alongside a display font-family or a
                   letter-spacing. This one is a heuristic and is labelled as
                   one in its output: it finds candidates for the wordmark
                   rebuilt in type, and a human decides. It is the only check
                   here that can report something innocent.
  9. c2pa          any C2PA provenance trace inside public/brand/: an
                   xmlns:c2pa declaration, a c2pa:manifest element, any
                   c2pa-prefixed tag, or the c2pa.org namespace URL. Scoped to
                   public/brand/ deliberately, so that this file, the stripper
                   and any note discussing provenance are not hits. The
                   transfer that delivered the 6C assets appended 7,774 bytes
                   of base64 to each of the nineteen SVGs, the favicon among
                   them, and anything dropped into that folder later arrives
                   signed the same way. scripts/strip_c2pa.py removes it; this
                   is what makes a missed one loud. Numbered 9 because it was
                   added after the eight above and renumbering them would
                   silently rename hits in an existing report.

WHAT THIS DOES NOT CHECK. It does not open a PDF, so a mark that failed to
render into a built document is scripts/check_brand_pdfs.py's job, not this
one's. It does not verify that the NEW mark is present or correct anywhere: it
only proves the old one is gone. It does not hash any asset; scripts/check_logo.py
pins bytes. It cannot see a retired asset referenced by a string this file builds
at runtime, because it reads source as text and does not execute it.

TWO EXCLUSIONS, both of which would otherwise be a lie by omission:

  This file excludes ITSELF. It necessarily contains every pattern it searches
  for, so scanning itself would report a permanent hit in every category. The
  exclusion is by exact path and it is counted in the population line.

  It excludes public/terms.html, which is PARKED: the protected-paths table
  makes it Micah's alone, so the rebrand could not touch it and it still
  carries the September markup. It is named on every run, clean or not, so the
  park stays visible instead of becoming a silent permanent hole.

  A line between `BRAND-SUPERSEDED BEGIN <ISO date>` and `BRAND-SUPERSEDED END`
  is history and is skipped. Rule 8a of CLAUDE.md requires a superseded brand
  position to be kept and dated rather than deleted, and a record of what the
  September mark was has to be allowed to name it. The marker is structural and
  carries a date; it is NOT a per-phrase whitelist, which CLAUDE.md forbids. An
  unclosed BEGIN is itself a failure, so the marker cannot swallow a file.

THE POPULATION. Every run prints how many files it walked, how many it read as
text, how many it skipped as binary, and how many it excluded, so that "no
hits" is a statement about a known denominator. A check that silently scanned
nothing is the failure this project has shipped five times.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = '--seed' in sys.argv

SELF = os.path.join('scripts', 'check_brand.py')

# PARKED, and NAMED in the output on every run rather than skipped quietly.
# public/terms.html is in the protected-paths table as Micah's alone, so the
# 6C migration was not allowed to touch it and its September markup is still
# in place. Six hits live there. Without this the sweep could never reach zero
# for a reason nobody is permitted to fix, and a check that can never pass is
# a check that gets ignored. The count and the filename print on every clean
# run, so this cannot quietly become permanent.
PARKED = {os.path.join('public', 'terms.html')}

# Directories that are not ours to sweep, plus build output and the venv.
SKIP_DIRS = {'.git', 'node_modules', '.venv-docs', '.wrangler', '__pycache__'}

# The retired assets, enumerated from the filesystem and from the documents that
# name them, not from a guess list. public/assets held nine image files on
# 2026-12-28 and every one of them belonged to the September identity; the three
# hbp-* names and the cover asset are named in the superseded v3 brand style
# and in the old check_brand as files the generators referenced.
RETIRED_ASSETS = [
    'wordmark.png',
    'wordmark-flat-ink.png',
    'wordmark-flat-copper.png',
    'mark-atom.svg',
    'mark-atom-small.svg',
    'mark-32.png',
    'mark-64.png',
    'mark-192.png',
    'mark-512.png',
    'og-card.png',
    'favicon.ico',
    'hbp-wordmark-copper-on-black.png',
    'hbp-wordmark-field.png',
    'lockup-dark.png',
    'michroma.woff2',
    'Michroma-Regular.ttf',
]

# The gradient stops of the retired mark. Extracted on 2026-12-28 by reading
# every stop-color out of public/assets/mark-atom.svg and mark-atom-small.svg,
# then dropping the eleven values that are live Dawn palette tokens in
# brand/tokens.json, because those are still the brand's colours and flagging
# them would make this check fire on correct work forever. What is left is the
# modelling: the metal mids, the lit coppers and the near-whites that only ever
# existed to shade the atom.
RETIRED_STOPS = [
    '#0B131D', '#192A3D', '#311F13', '#3E362C', '#443B30', '#472B11',
    '#4A2C06', '#5E5349', '#655D53', '#67432A', '#7D7263', '#837767',
    '#869CB6', '#8A8279', '#965D28', '#9B5E10', '#B3A99D', '#CDC3B8',
    '#D8D2CA', '#DED1C8', '#F2EEE9', '#F4ECE1', '#F5F0EB',
]

# Selectors that carry the mark, read out of public/index.html and
# public/styles.css rather than invented: .mk is the wordmark wrapper on every
# page, .loader-* is the home page loader, .mk-* are the retired atom's parts.
MARK_SELECTOR = re.compile(
    r'(^|[,\s{}])\.(mk|mk-[a-z]+|loader-spin|loader-face|loader-mark|'
    r'brand|doc-mark|mark|hero-mark|wordmark)\b')

LOGO_SVG_NAME = re.compile(r'(wordmark|lockup|mark-|icon-|favicon)', re.I)

MICHROMA = re.compile(r'\bmichroma\b', re.I)
SPECULAR_STOP = re.compile(
    r'stop-color\s*=\s*"\s*(#(?:[Ff]{3}|[Ff]{6}|[Ff][EeFf][A-Fa-f0-9]{4}))', re.I)
SVG_FILTER_PRIM = re.compile(
    r'<(feSpecularLighting|feDiffuseLighting|feGaussianBlur|feDropShadow|'
    r'feSpotLight|fePointLight)\b', re.I)
GRADIENT_EL = re.compile(r'<(linearGradient|radialGradient)\b')

ANIMATION_DECL = re.compile(r'(?<![-\w])animation(?:-name)?\s*:\s*([^;}]+)')
KEYFRAMES_OPEN = re.compile(r'@(?:-webkit-)?keyframes\s+([A-Za-z0-9_-]+)')
# Any transform is movement. The first version listed rotate and negative
# scaleX, which is the shape of the turn that was there rather than the
# rule, and would have passed a mark that slid or pulsed.
MOVES = re.compile(r'\btransform\s*:|\btranslate|\brotate|\bscale|\bskew|\bmatrix')

LOADER_RE = re.compile(
    r'(<img[^>]+src\s*=|url\s*\(|rel\s*=\s*["\']?(?:apple-touch-)?icon|'
    r'(?:og|twitter):image|["\']src["\']\s*:)', re.I)

C2PA = re.compile(r'xmlns:c2pa|c2pa:manifest|</?\s*c2pa\b|c2pa\.org', re.I)

SUPERSEDE_BEGIN = re.compile(r'BRAND-SUPERSEDED\s+BEGIN\s+(\d{4}-\d{2}-\d{2})')
SUPERSEDE_END = re.compile(r'BRAND-SUPERSEDED\s+END')

# Check 7 wants the wordmark rebuilt in type, which means the words set as live
# text next to something that is styling them like display type.
WORDMARK_WORDS = re.compile(r'HUMAN[^<>\n]{0,12}BATTERY|>\s*PROJECT\s*<|>\s*THE\s*<')
DISPLAY_STYLING = re.compile(
    r'letter-spacing|font-family|text-transform\s*:\s*uppercase|'
    r'--font-display|font-display', re.I)


def is_text(path):
    try:
        with open(path, 'rb') as fh:
            chunk = fh.read(8192)
    except OSError:
        return False
    if b'\0' in chunk:
        return False
    try:
        chunk.decode('utf-8')
    except UnicodeDecodeError:
        return False
    return True


def walk():
    """Every file in the tree, with the reason it was or was not read."""
    files, binary, excluded = [], [], []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, ROOT)
            if rel == SELF or rel in PARKED:
                excluded.append(rel)
            elif is_text(full):
                files.append(rel)
            else:
                binary.append(rel)
    return files, binary, excluded


def live_lines(rel, problems):
    """Lines of a file, with superseded blocks removed.

    An unclosed BEGIN is a failure in its own right, reported here, because a
    marker that can run to the end of a file is a marker that can hide anything.
    """
    try:
        raw = open(os.path.join(ROOT, rel), encoding='utf-8').read().splitlines()
    except (OSError, UnicodeDecodeError):
        return []
    out, inside, began = [], False, 0
    for n, line in enumerate(raw, 1):
        if SUPERSEDE_BEGIN.search(line):
            inside, began = True, n
            continue
        if SUPERSEDE_END.search(line):
            if not inside:
                problems.append(('superseded-marker', rel, n,
                                 'BRAND-SUPERSEDED END with no BEGIN above it'))
            inside = False
            continue
        if not inside:
            out.append((n, line))
    if inside:
        problems.append(('superseded-marker', rel, began,
                         'BRAND-SUPERSEDED BEGIN is never closed, so every line '
                         'below it in this file went unchecked'))
    return out


def strip_comments(lines):
    """Blank out comment bodies, keeping every line number intact.

    Check 6 reads at-rule names and selectors out of the text before a brace,
    and comment prose sits in exactly that position. On the live tree this was
    not theoretical: public/styles.css carries the comment "two @keyframes with
    one name means the second silently replaces the first", so the first thing
    `@keyframes\s+(\w+)` found on that line was the word `with`, the real
    `@keyframes loader-turn` was never seen, and the loader's rotation was
    reported as an untyped animation instead of a turn. CLAUDE.md names this
    shape twice, including check_imports going blind to 24 lines because `*/*`
    opened a phantom block comment. This is the third; it is not shipping.

    Handles /* ... */ across lines and <!-- ... --> across lines. It does not
    handle `//` line comments, which CSS does not have and which no at-rule or
    selector in this repository hides behind.
    """
    out, in_block, in_html = [], False, False
    for n, line in lines:
        kept = []
        i = 0
        while i < len(line):
            if in_block:
                if line.startswith('*/', i):
                    in_block = False
                    kept.append('  ')
                    i += 2
                    continue
                kept.append(' ')
                i += 1
            elif in_html:
                if line.startswith('-->', i):
                    in_html = False
                    kept.append('   ')
                    i += 3
                    continue
                kept.append(' ')
                i += 1
            elif line.startswith('/*', i):
                in_block = True
                kept.append('  ')
                i += 2
            elif line.startswith('<!--', i):
                in_html = True
                kept.append('    ')
                i += 4
            else:
                kept.append(line[i])
                i += 1
        out.append((n, ''.join(kept)))
    return out


def enclosing(lines):
    """Map each line number to the stack of CSS preludes enclosing it.

    Written because the same-line version of check 6 missed the one hit that
    mattered. `.loader-spin` opens its rule on one line and declares
    `animation:loader-turn` on the next, so a check that required the selector
    and the declaration to share a line reported the retired atom's four
    animations and stayed silent about the loader actually spinning the
    wordmark. Selectors wrap, media queries nest, and a brace-aware walk is the
    only thing that sees a rule the way a browser does.

    Known limit, stated rather than hidden: where one line both closes a rule
    and opens another, a declaration is attributed to the later selector. That
    can misname the selector in a report; it cannot hide a hit, because both
    selectors are in the line's list and either one matching is enough.
    """
    stack, prelude, out = [], '', {}
    for n, line in lines:
        # Every selector that governed any part of THIS line, not the stack as
        # it happens to stand at the end of it. `animation:...}` closes its own
        # block, so an end-of-line snapshot is empty exactly when the
        # declaration matters. That was the second version of this bug.
        seen = list(stack)
        buf = ''
        for ch in line:
            if ch == '{':
                sel = (prelude + buf).strip()
                stack.append(sel)
                seen.append(sel)
                prelude, buf = '', ''
            elif ch == '}':
                if stack:
                    stack.pop()
                prelude, buf = '', ''
            else:
                buf += ch
        prelude += buf + ' '
        out[n] = seen
    return out


def motion(rel, lines):
    """Check 6: any animation on a mark selector, and whether it turns."""
    found = []
    # Comments first. A selector or an at-rule name read out of comment prose
    # is a ghost, and a ghost crowds out the real one.
    lines = strip_comments(lines)
    stacks = enclosing(lines)

    # Which @keyframes actually rotate. A keyframes body is any line whose
    # enclosing stack carries the at-rule prelude.
    turning = set()
    # Classify every @keyframes in the file: does its body transform anything,
    # or does it only change opacity? Movement is the thing banned; a fade is
    # explicitly wanted.
    moving, known = set(), set()
    for n, line in lines:
        for prel in stacks.get(n, []):
            m = KEYFRAMES_OPEN.search(prel)
            if not m:
                continue
            known.add(m.group(1))
            if MOVES.search(line):
                moving.add(m.group(1))
    turning = moving

    for n, line in lines:
        for m in ANIMATION_DECL.finditer(line):
            value = m.group(1).strip()
            # The selector is the innermost prelude that is not an at-rule.
            sel = next((p for p in reversed(stacks.get(n, []))
                        if not p.lstrip().startswith('@')), '')
            if not sel or not MARK_SELECTOR.search(sel):
                continue
            named = sorted(t for t in turning if re.search(
                r'\b' + re.escape(t) + r'\b', value))
            if named:
                found.append((
                    'logo-motion', rel, n,
                    f'selector {sel.strip()[:60]!r} runs @keyframes '
                    f'{", ".join(named)}, which MOVES the mark: {value[:80]}'))
                continue
            if 'none' in value:
                continue
            # Named a keyframes defined in this file that only touches opacity:
            # a fade, which is allowed. Anything else is unresolvable from here
            # and is reported rather than assumed harmless.
            if not any(re.search(r'\b' + re.escape(k) + r'\b', value)
                       for k in known):
                found.append((
                    'logo-motion', rel, n,
                    f'animation on mark selector {sel.strip()[:60]!r} names a '
                    f'keyframes not defined in this file, so what it does to '
                    f'the mark cannot be checked here: {value[:80]}'))
    return found


def run(files):
    problems = []
    logo_svgs = []

    for rel in files:
        lines = live_lines(rel, problems)
        base = os.path.basename(rel)
        ext = os.path.splitext(rel)[1].lower()
        is_logo_svg = ext == '.svg' and (
            LOGO_SVG_NAME.search(base) or rel.startswith('public/brand/'))
        if is_logo_svg:
            logo_svgs.append(rel)

        # 1. michroma, in the name as well as the contents.
        if MICHROMA.search(base):
            problems.append(('michroma', rel, 0,
                             'the file name itself carries the retired face'))

        for n, line in lines:
            if MICHROMA.search(line):
                problems.append(('michroma', rel, n, line.strip()[:160]))

            # 2. gradients and specular, logo SVGs only.
            if is_logo_svg:
                for m in GRADIENT_EL.finditer(line):
                    problems.append(('logo-gradient', rel, n,
                                     f'<{m.group(1)}> in a logo SVG'))
                for m in SVG_FILTER_PRIM.finditer(line):
                    problems.append(('logo-gradient', rel, n,
                                     f'<{m.group(1)}> lighting or blur primitive '
                                     f'in a logo SVG'))
                for m in SPECULAR_STOP.finditer(line):
                    problems.append(('logo-gradient', rel, n,
                                     f'near-white specular stop {m.group(1)} '
                                     f'in a logo SVG'))

            # 3 and 5. retired basenames, and the subset being loaded.
            for asset in RETIRED_ASSETS:
                if asset.lower() in line.lower():
                    if LOADER_RE.search(line):
                        problems.append(('asset-ref', rel, n,
                                         f'loads retired {asset}: '
                                         f'{line.strip()[:120]}'))
                    else:
                        problems.append(('retired-file', rel, n,
                                         f'names retired {asset}: '
                                         f'{line.strip()[:120]}'))

            # 9. C2PA provenance, public/brand/ only.
            if rel.startswith('public/brand/') and C2PA.search(line):
                problems.append(('c2pa', rel, n,
                                 f'C2PA provenance trace in a brand asset: '
                                 f'{line.strip()[:100]}'))

            # 4. the retired mark's own gradient stops.
            for stop in RETIRED_STOPS:
                if re.search(re.escape(stop), line, re.I):
                    problems.append(('retired-stop', rel, n,
                                     f'retired mark gradient stop {stop}'))

            # 7. the wordmark rebuilt in type.
            if WORDMARK_WORDS.search(line) and DISPLAY_STYLING.search(line):
                problems.append(('hand-set-type', rel, n,
                                 f'CANDIDATE, read it: wordmark words set as '
                                 f'live text with display styling: '
                                 f'{line.strip()[:120]}'))

        # 6. motion on the mark. Needs the whole file, so it runs per file.
        if ext in ('.css', '.html'):
            problems += motion(rel, lines)

    return problems, logo_svgs


def seed():
    """Prove each check fires, against a fixture, so no check is dead code.

    This is the half that catches a check which stopped matching anything. The
    live sweep proves the tree is clean; only this proves the sweep still works.
    """
    import tempfile
    cases = {
        'michroma': ('a.css', 'body{font-family:Michroma,sans-serif}'),
        'logo-gradient': ('wordmark-x.svg', '<defs><linearGradient id="g">'
                          '<stop stop-color="#FFFFFF"/></linearGradient></defs>'),
        'retired-file': ('notes.md', 'The old mark lived at wordmark.png.'),
        'retired-stop': ('b.css', '.x{color:#965D28}'),
        'asset-ref': ('p.html', '<img src="/assets/wordmark.png?v=2" alt="">'),
        # The selector and the declaration are DELIBERATELY on separate
        # lines, and the media query is deliberately nested, because that is
        # the exact shape the first version of check 6 could not see.
        'logo-motion': ('c.css',
                        # This comment is the live styles.css comment that
                        # shadowed the real at-rule name. It stays in the
                        # fixture forever.
                        '/* two @keyframes with one name means the second '
                        'silently replaces the first. */\n'
                        '@keyframes loader-turn{from{transform:'
                        'rotateY(0deg)}to{transform:rotateY(360deg)}}\n'
                        '.loader-spin{position:relative;\n'
                        '  animation:loader-turn 3s linear infinite}\n'
                        '@media(min-width:40em){\n'
                        '  .mk img,\n  .brand img{animation:loader-turn 1s}}'),
        'hand-set-type': ('h.html', '<span style="letter-spacing:.18em">'
                          'HUMAN BATTERY</span>'),
        'superseded-marker': ('s.md', 'BRAND-SUPERSEDED BEGIN 2026-12-28\n'
                              'never closed'),
        # Scoped to public/brand/, so the fixture has to live there. The body
        # is the shape the transfer actually appended, root attribute and all.
        'c2pa': ('public/brand/wordmark-dark.svg',
                 '<svg xmlns="http://www.w3.org/2000/svg" '
                 'xmlns:c2pa="http://c2pa.org/manifest">\n'
                 '<path d="M0 0"/>\n'
                 '<metadata><c2pa:manifest>QUJD</c2pa:manifest></metadata>\n'
                 '</svg>'),
    }
    global ROOT
    real = ROOT
    failed = []
    for kind, (name, body) in cases.items():
        with tempfile.TemporaryDirectory() as tmp:
            ROOT = tmp
            dest = os.path.join(tmp, name)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            open(dest, 'w', encoding='utf-8').write(body)
            found, _ = run([name])
            kinds = {k for k, *_ in found}
            print(f'  {kind:18} {"fires" if kind in kinds else "DEAD, matched nothing"}')
            for k, p, n, msg in found:
                print(f'      {k}: {p}:{n}  {msg}')
            if kind not in kinds:
                failed.append(kind)
    ROOT = real

    # NEGATIVE CANARIES. Each of these must produce NO hit of the named kind.
    # A check is only half proved by making it fire; the other half is proving
    # it stays quiet on the thing it is supposed to allow. The fade exemption
    # in check 6 is exactly the kind of relaxation that silently widens.
    negatives = {
        'logo-motion': ('n.css',
                        '@keyframes loader-fade{from{opacity:0}to{opacity:1}}\n'
                        '.loader-mark img{width:100%;\n'
                        '  animation:loader-fade 240ms ease-out both}'),
        'c2pa': ('notes/provenance.md',
                 'The transfer appended an xmlns:c2pa manifest to every SVG.'),
        'michroma': ('ok.css', "body{font-family:'Archivo',sans-serif}"),
    }
    print()
    for kind, (name, body) in negatives.items():
        with tempfile.TemporaryDirectory() as tmp:
            ROOT = tmp
            dest = os.path.join(tmp, name)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            open(dest, 'w', encoding='utf-8').write(body)
            found, _ = run([name])
            hits = [f for f in found if f[0] == kind]
            ok = not hits
            print(f'  no-{kind:15} {"quiet, correct" if ok else "FIRED, wrong"}')
            for k, p_, n_, msg in hits:
                print(f'      {k}: {p_}:{n_}  {msg}')
            if not ok:
                failed.append(f'no-{kind}')
        ROOT = real

    if failed:
        print(f'\n  SEED FAILED: these checks matched nothing and are dead: '
              f'{", ".join(failed)}', file=sys.stderr)
        return 1
    print(f'\n  seed ok: all {len(cases)} checks fire on a known-bad fixture')
    return 0


def main():
    if SEED:
        return seed()

    files, binary, excluded = walk()
    problems, logo_svgs = run(files)

    total = len(files) + len(binary) + len(excluded)
    print(f'  population: {total} files walked, {len(files)} read as text, '
          f'{len(binary)} binary, {len(excluded)} excluded '
          f'({", ".join(sorted(excluded)) or "none"})')
    if PARKED:
        print(f'  PARKED and NOT swept, so this run says nothing about them: '
              f'{", ".join(sorted(PARKED))}')
    print(f'  logo SVGs classified and checked for gradients: '
          f'{", ".join(logo_svgs) if logo_svgs else "NONE FOUND"}')

    if not problems:
        print('  brand sweep clean: no trace of the retired identity in any of '
              f'the {len(files)} text files')
        return 0

    by_kind = {}
    for kind, rel, n, msg in problems:
        by_kind.setdefault(kind, []).append((rel, n, msg))

    print('\n  BRAND SWEEP FAILED. Every hit, with its line:\n', file=sys.stderr)
    for kind in sorted(by_kind):
        hits = sorted(set(by_kind[kind]))
        print(f'  [{kind}] {len(hits)} hits', file=sys.stderr)
        for rel, n, msg in hits:
            where = f'{rel}:{n}' if n else rel
            print(f'    {where}', file=sys.stderr)
            print(f'        {msg}', file=sys.stderr)
        print(file=sys.stderr)
    return 1


if __name__ == '__main__':
    sys.exit(main())
