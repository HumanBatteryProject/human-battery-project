#!/usr/bin/env python3
"""Render the PNGs that SVG cannot cover, from the 6C SVGs in public/brand/.

    python3 scripts/build_brand_rasters.py
    python3 scripts/build_brand_rasters.py --check   # verify, render nothing

Three places need a raster and an SVG will not do:

  apple-touch-icon.png  iOS home-screen icons are PNG. Safari does not take an
                        SVG here and silently falls back to a screenshot.
  favicon-32/16.png     the SVG favicon covers every current browser, these are
                        the fallback for the ones that want a sized PNG. 16px is
                        at or below the 24px threshold in mark-spec.json, so it
                        comes from icon-small-copper.svg; 32px is above it and
                        comes from icon-copper.svg.
  share-card.png        og:image and twitter:image. Crawlers do not render SVG.

  wordmark-email@2x.png  email clients do not render SVG at all. Exported at 2x
                        the display width so it is sharp on a retina client.
  *-print.png           the PDFs. WeasyPrint gets a PNG so the mark stays one
                        countable image object per placement, which is what
                        scripts/check_brand_pdfs.py proves is there.

The share card is composed here rather than kept as a checked-in SVG, because
it is the lockup on the indigo field and nothing else: a rect and the lockup's
own geometry, so there is nothing to draw by hand and nothing to keep in sync.
The lockup is inlined from lockup-dark.svg at render time, which means a change
to the mark reaches the share card by re-running this and not by anyone
remembering to redraw it.

NOT named after the September share card on purpose. That basename is on the
retired list, and scripts/check_brand.py check 3 would flag any reference to
it, correctly.

Requires rsvg-convert (Homebrew librsvg). Every SVG in public/brand/ is
outlines, not live text, so no font needs to be installed for these to render.
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRAND = os.path.join(ROOT, 'public', 'brand')
CHECK = '--check' in sys.argv

FIELD_INDIGO = '#0E1424'

# (output, source, width, height) for the straight renders.
ICONS = [
    ('apple-touch-icon.png', 'icon-copper.svg', 180, 180),
    ('favicon-32.png', 'icon-copper.svg', 32, 32),
    ('favicon-16.png', 'icon-small-copper.svg', 16, 16),
]

SHARE = ('share-card.png', 'lockup-dark.svg', 1200, 630)
EMAIL = ('wordmark-email@2x.png', 'wordmark-dark.svg', 960)

# The PDFs. WeasyPrint is given PNGs and not the SVGs, so that the mark stays
# one embedded image object per placement and scripts/check_brand_pdfs.py can
# still count it: that check proves the mark is ON the page, and against a
# vector mark it would have nothing to count and would pass an empty cover.
# Rendered far above print resolution. The largest placement is the 90mm cover,
# which at 2400px is about 677dpi.
PRINT = [
    ('lockup-dark-print.png', 'lockup-dark.svg', 2400),
    ('wordmark-light-print.png', 'wordmark-light.svg', 2400),
    # The footer, at 34mm, is 128 CSS px: under the 140px threshold, so it is
    # the -small- cut with HUMAN at weight 400. Both grounds, because the tier
    # documents put the same footer on ivory content pages AND on dark section
    # dividers, and one cut cannot serve both: the ink cut on indigo is dark on
    # dark and effectively invisible, which is what it was until 2026-12-28.
    ('wordmark-small-light-print.png', 'wordmark-small-light.svg', 1200),
    ('wordmark-small-dark-print.png', 'wordmark-small-dark.svg', 1200),
]


def need_rsvg():
    if not subprocess.run(['which', 'rsvg-convert'],
                          capture_output=True).stdout.strip():
        print('  rsvg-convert not found. brew install librsvg', file=sys.stderr)
        sys.exit(1)


def render(src, out, w, h=None):
    cmd = ['rsvg-convert', '-w', str(w)]
    if h:
        cmd += ['-h', str(h)]
    cmd += ['-o', out, src]
    subprocess.run(cmd, check=True, capture_output=True)


def share_card(out_path):
    """The lockup centred on the indigo field, composed as one SVG then rendered."""
    src = open(os.path.join(BRAND, SHARE[1]), encoding='utf-8').read()
    vb = re.search(r'viewBox="([\d.\s]+)"', src).group(1).split()
    vw, vh = float(vb[2]), float(vb[3])
    inner = re.sub(r'^.*?<svg[^>]*>', '', src, count=1, flags=re.S)
    inner = re.sub(r'</svg>\s*$', '', inner, flags=re.S)

    W, H = SHARE[2], SHARE[3]
    # 62 percent of the card width. Far above the 180px full-lockup minimum.
    target_w = W * 0.62
    scale = target_w / vw
    tx = (W - target_w) / 2
    ty = (H - vh * scale) / 2

    card = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
            f'viewBox="0 0 {W} {H}">'
            f'<rect width="{W}" height="{H}" fill="{FIELD_INDIGO}"/>'
            f'<g transform="translate({tx:.3f} {ty:.3f}) scale({scale:.6f})">'
            f'{inner}</g></svg>')
    tmp = os.path.join(BRAND, '.share-card.tmp.svg')
    open(tmp, 'w', encoding='utf-8').write(card)
    try:
        render(tmp, out_path, W, H)
    finally:
        os.unlink(tmp)


def main():
    wanted = [i[0] for i in ICONS] + [SHARE[0], EMAIL[0]] + [p[0] for p in PRINT]
    if CHECK:
        missing = [w for w in wanted if not os.path.exists(os.path.join(BRAND, w))]
        if missing:
            print('  missing rasters: ' + ', '.join(missing), file=sys.stderr)
            return 1
        print(f'  rasters present: {", ".join(wanted)}')
        return 0

    need_rsvg()
    for out, src, w, h in ICONS:
        render(os.path.join(BRAND, src), os.path.join(BRAND, out), w, h)
        print(f'  {out:24} {w}x{h}  from {src}')

    share_card(os.path.join(BRAND, SHARE[0]))
    print(f'  {SHARE[0]:24} {SHARE[2]}x{SHARE[3]}  '
          f'{SHARE[1]} centred on the indigo field')

    render(os.path.join(BRAND, EMAIL[1]), os.path.join(BRAND, EMAIL[0]), EMAIL[2])
    print(f'  {EMAIL[0]:24} {EMAIL[2]}px wide  from {EMAIL[1]} (2x of 480)')

    for out, src, w in PRINT:
        render(os.path.join(BRAND, src), os.path.join(BRAND, out), w)
        print(f'  {out:24} {w}px wide  from {src} (print)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
