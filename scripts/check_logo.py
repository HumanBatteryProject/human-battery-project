#!/usr/bin/env python3
"""The 6C mark is shown as the file is, and the symbol appears in one place.

    python3 scripts/check_logo.py
    python3 scripts/check_logo.py --seed

Rewritten 2026-12-28 for direction 6C. The September rules it used to hold are
gone with the mark they described, and two of them INVERTED, which is why this
is a rewrite rather than an edit:

  The sha256 pins were on three wordmark PNGs. They are now on the nineteen
  SVGs in public/brand/, which are the mark.

  The old rule was "every wordmark image carries a ™ beside it", as a separate
  <span class="tm">. The 6C mark carries NO symbol. The only trademark is drawn
  into lockup-dark-tm.svg and lockup-light-tm.svg, and the home page hero is
  the one placement allowed to use them. So the check now fails on a .tm span
  existing at all, and on a -tm lockup used anywhere but the home page.

FOUR RULES, each of which can be broken silently:

  1. No CSS rule may apply filter, box-shadow, text-shadow, mix-blend-mode or
     mask to the mark. 6C has no gradient and no metal; an effect is the way
     one gets added back.
  2. The nineteen SVGs in public/brand/ ARE the delivered files, byte for byte,
     by sha256. Rebuilding the mark means re-pinning these on purpose.
  3. No <span class="tm"> anywhere in public/. The symbol is not a separate
     element any more; it is drawn or it is absent.
  4. A -tm lockup appears on the home page and nowhere else.

WHAT THIS DOES NOT CHECK. It does not sweep for traces of the retired identity;
that is scripts/check_brand.py, which also owns the C2PA rule. It does not open
a PDF. It does not verify the rasters in public/brand/ are current with the SVGs
they came from, because nothing here can tell a stale render from a fresh one;
re-run scripts/build_brand_rasters.py after any change to the SVGs.

public/brand/_retired/ is a TEMPORARY holding area for the September assets and
is deliberately not flagged here. It is deleted at the end of the rebrand, and
scripts/check_brand.py is what proves nothing still points into it.
"""
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = '--seed' in sys.argv

# The delivered 6C assets, pinned. favicon.svg and icon-small-copper.svg are
# byte-identical on purpose: the favicon IS the small icon.
CLEAN = {
    'public/brand/favicon.svg':              'a5c93b8378bf9739f28fdce7474b1ddb1aec25f8bd1f75ee4337884d9962c9ef',
    'public/brand/icon-copper.svg':          '15354540d28bd1d2b5cb33342b00a8c07ac2ab2af6781c300f1a95460f85b47e',
    'public/brand/icon-indigo.svg':          '8adaa42fadce5ee6a9fb2a7795f659569b9ecd58f9a269ae988498d0a8428744',
    'public/brand/icon-ivory.svg':           'faa1255daf7448d9b0c13f9d56f339c577fdb84537d35d3d94a2c6175f1ac6c9',
    'public/brand/icon-small-copper.svg':    'a5c93b8378bf9739f28fdce7474b1ddb1aec25f8bd1f75ee4337884d9962c9ef',
    'public/brand/icon-small-indigo.svg':    '2bdd11660aa451451066c0cec0b05929818a0e99ee6c064688787cb47c508f9b',
    'public/brand/lockup-dark-tm.svg':       '6ad2b7d1dbae034c4cfd5b6856cefc44a4423545a5f5ccf4416a8b556ef70818',
    'public/brand/lockup-dark.svg':          'a8cc63d81adbe4ebd03946c2f3f5952e035117be4465eb6afd6813769890af79',
    'public/brand/lockup-light-tm.svg':      '56143cb027d8edbb3b0942f4a59166ed60f578f89491ce408ca68bc7cad0912f',
    'public/brand/lockup-light.svg':         '12bffaf5bd5a6971a2defcaf3b9f5ae36e23a77d329abe96b4465acd6251c126',
    'public/brand/lockup-mono.svg':          '40214dd3f337f5b37f1c72b9ed6ab7a643ffc2f497000e12df446c046dd6e5dc',
    'public/brand/monogram-dark.svg':        '8ae66f9c90066876770151315f29cbdaf718ea2cf3fb96fffad49a1325bb6a6c',
    'public/brand/monogram-light.svg':       '9312f0433192b3b7b355fd583efc36b517e40aa2b6bd64237fa102ecf8b6bd9e',
    'public/brand/monogram-mono.svg':        '5e966d4ae10b2ac3c3892b2edd02f0cd660bab414f4ee1ee15507d9fbb73d6f4',
    'public/brand/wordmark-dark.svg':        'e2a0a03f3c2ce0f0f5a2c55dfa5f7d12fca7fba97422143c07224363b73a11eb',
    'public/brand/wordmark-light.svg':       '2a242f61a04df64e6e5737442e21033e252dfb53b1470ff8c7adbbe05dbecf19',
    'public/brand/wordmark-mono.svg':        '571895989819986d619597ea525fb2b2903dd30596ecdaac18d172425495f100',
    'public/brand/wordmark-small-dark.svg':  'ccc6e60e7480764be0112d8e1ee9a99a61f5adc05b747cab23496ac423aebdaa',
    'public/brand/wordmark-small-light.svg': '91a6affdc31863549e015d10485e619478a0ed09cf773e3e21ff36e751938d79',
}

MARK_SEL = re.compile(r'(\.mk\b[^{]*|\.landing-mark[^{]*|\.brand\s+img|\.loader-mark[^{]*|'
                      r'\[src\*=["\']?(?:wordmark|lockup|monogram))', re.I)
EFFECTS = re.compile(r'\b(filter|box-shadow|text-shadow|mix-blend-mode|mask|mask-image|'
                     r'-webkit-mask-image|backdrop-filter)\s*:', re.I)
OFF = re.compile(r':\s*(none|normal|initial|unset)\s*(!important)?\s*$', re.I)

TM_SPAN = re.compile(r'<span[^>]*\bclass="[^"]*\btm\b[^"]*"', re.I)
TM_LOCKUP = re.compile(r'(?:lockup-(?:dark|light)-tm\.svg)', re.I)
HOME_PAGES = {'public/index.html'}

# PARKED, and reported on every run rather than skipped quietly. terms.html is
# in the protected-paths table as Micah's alone, so the 6C migration cannot
# touch it and its September markup is still in place. Without this the gate
# would be red for a reason nobody is allowed to fix, and a gate that is always
# red is a gate that gets ignored. The count prints in the ok line, so the
# exemption cannot go unnoticed once terms.html is migrated.
PARKED = {'public/terms.html'}

problems = []


def rules(css):
    css = re.sub(r'/\*.*?\*/', ' ', css, flags=re.S)
    for m in re.finditer(r'([^{}]+)\{([^{}]*)\}', css):
        yield m.group(1).strip(), m.group(2)


# ---- 1. no effect on the mark -------------------------------------------
styled = []
for base, dirs, files in os.walk(os.path.join(ROOT, 'public')):
    dirs[:] = [d for d in dirs if d != '_retired']
    for f in files:
        if f.endswith(('.css', '.html')):
            styled.append(os.path.join(base, f))

for path in sorted(styled):
    src = open(path, encoding='utf-8').read()
    rel = os.path.relpath(path, ROOT)
    if SEED and rel == 'public/styles.css':
        src += '\n.landing-mark img{filter:drop-shadow(0 0 12px gold)}\n'
    blocks = [src]
    if path.endswith('.html'):
        blocks = re.findall(r'<style[^>]*>(.*?)</style>', src, re.S)
    for block in blocks:
        for sel, body in rules(block):
            if not MARK_SEL.search(sel):
                continue
            for decl in body.split(';'):
                decl = decl.strip()
                if not decl or not EFFECTS.match(decl) or OFF.search(decl):
                    continue
                problems.append(f'{rel}: "{sel.strip()[:48]}" applies {decl[:44]} to the mark')

# ---- 2. the assets are the delivered files -------------------------------
for rel, want in CLEAN.items():
    path = os.path.join(ROOT, rel)
    if not os.path.exists(path):
        problems.append(f'{rel} is missing')
        continue
    got = hashlib.sha256(open(path, 'rb').read()).hexdigest()
    if SEED and rel.endswith('/wordmark-dark.svg'):
        got = '0' * 64
    if got != want:
        problems.append(f'{rel} is not the delivered 6C file '
                        f'(sha256 {got[:12]}, delivered is {want[:12]})')

# ---- 3 and 4. the symbol ---------------------------------------------------
n_pages = n_tm = n_parked = 0
for base, dirs, files in os.walk(os.path.join(ROOT, 'public')):
    dirs[:] = [d for d in dirs if d != '_retired']
    for f in sorted(files):
        if not f.endswith('.html'):
            continue
        path = os.path.join(base, f)
        rel = os.path.relpath(path, ROOT)
        src = open(path, encoding='utf-8').read()
        if rel in PARKED:
            n_parked += 1
            continue
        n_pages += 1
        if SEED and rel.endswith('404.html'):
            src += '<span class="tm">&#8482;</span>'
        for _ in TM_SPAN.finditer(src):
            problems.append(f'{rel}: a <span class="tm"> survives. The 6C mark '
                            f'carries no separate symbol')
        for _ in TM_LOCKUP.finditer(src):
            n_tm += 1
            if rel not in HOME_PAGES:
                problems.append(f'{rel}: uses a -tm lockup. The trademark lockup '
                                f'is the home page hero and nowhere else')

if problems:
    print('  LOGO CHECK FAILED:', file=sys.stderr)
    for p in sorted(set(problems)):
        print('   ', p, file=sys.stderr)
    sys.exit(0 if SEED else 1)

print(f'  logo ok: {len(CLEAN)} brand SVGs are the delivered 6C files by hash, '
      f'no effect applied to the mark in {len(styled)} file(s), no .tm span in '
      f'{n_pages} page(s), {n_tm} -tm lockup placement(s) and all on the home '
      f'page'
      + (f'. PARKED and NOT checked for the symbol rules: '
         f'{", ".join(sorted(PARKED))}' if n_parked else ''))
