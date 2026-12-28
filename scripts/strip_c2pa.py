#!/usr/bin/env python3
"""Remove the appended C2PA provenance manifest from every SVG in public/brand/.

    python3 scripts/strip_c2pa.py --check    # report, change nothing, exit 1 if any
    python3 scripts/strip_c2pa.py            # strip, verify, report every file

The transfer that delivered the 6C assets appended a provenance manifest to
each SVG: ` xmlns:c2pa="http://c2pa.org/manifest"` on the root element, and a
`<metadata><c2pa:manifest>BASE64</c2pa:manifest></metadata>` block immediately
before `</svg>`. It renders fine and it is 7,774 bytes of base64 per file, on
assets that include a favicon loaded with every page.

Anything dropped into public/brand/ later arrives signed the same way, so this
is a tool that gets used again. scripts/check_brand.py check 9 is what makes a
missed one loud; this is what fixes it.

WHAT IT REMOVES, and nothing else. Exactly two substrings per file: the
xmlns:c2pa attribute declaration on the root, and one <metadata> element whose
entire content is a single <c2pa:manifest> element. It refuses to touch a
<metadata> element holding anything else, because a provenance manifest is the
only metadata these files were expected to carry and a different payload is a
thing to look at rather than delete.

HOW IT PROVES IT DID NO HARM. For every file it parses the XML before and
after, walks both trees, and asserts the two are identical once the metadata
element is dropped: same elements in the same order, same tags, same attributes,
same text. A byte count cannot tell you a path survived; an element-by-element
comparison can.
"""
import glob
import os
import re
import sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRAND = os.path.join(ROOT, 'public', 'brand')
CHECK = '--check' in sys.argv

XMLNS_ATTR = re.compile(r'\s+xmlns:c2pa\s*=\s*"[^"]*"')
MANIFEST_BLOCK = re.compile(
    r'<metadata>\s*<c2pa:manifest[^>]*>[A-Za-z0-9+/=\s]*</c2pa:manifest>\s*</metadata>',
    re.S)
ANY_METADATA = re.compile(r'<metadata>(.*?)</metadata>', re.S)


def signature(elem):
    """A flat, comparable description of a tree, provenance nodes omitted.

    Both the <metadata> wrapper AND the c2pa manifest inside it have to be
    skipped. ElementTree expands the prefix, so `c2pa:manifest` becomes
    `{http://c2pa.org/manifest}manifest` and skipping the tag name `metadata`
    alone leaves the manifest node in the before-tree and not the after-tree.
    The first version of this function did exactly that and refused all
    nineteen files for a difference that was the removal working.
    """
    out = []
    for node in elem.iter():
        tag = node.tag
        if tag.endswith('}metadata') or tag == 'metadata':
            continue
        if 'c2pa' in tag:
            continue
        out.append((tag, tuple(sorted(node.attrib.items())),
                    (node.text or '').strip()))
    return out


def main():
    paths = sorted(glob.glob(os.path.join(BRAND, '*.svg')))
    if not paths:
        print('  no SVGs in public/brand/', file=sys.stderr)
        return 1

    hits, done, refused = [], [], []
    for p in paths:
        rel = os.path.relpath(p, ROOT)
        src = open(p, encoding='utf-8').read()
        has = ('c2pa' in src)
        if not has:
            continue
        hits.append(rel)
        if CHECK:
            continue

        # Refuse a <metadata> that is not purely a c2pa manifest.
        m = ANY_METADATA.search(src)
        if m and not re.fullmatch(
                r'\s*<c2pa:manifest[^>]*>[A-Za-z0-9+/=\s]*</c2pa:manifest>\s*',
                m.group(1), re.S):
            refused.append((rel, 'the <metadata> element holds something other '
                                 'than a lone c2pa manifest'))
            continue

        before_tree = ET.fromstring(src)
        out = MANIFEST_BLOCK.sub('', src)
        out = XMLNS_ATTR.sub('', out)

        if 'c2pa' in out:
            refused.append((rel, 'a c2pa trace survived the two removals'))
            continue

        after_tree = ET.fromstring(out)   # raises if we broke the XML
        if signature(before_tree) != signature(after_tree):
            refused.append((rel, 'the element tree changed beyond the metadata '
                                 'element, so the drawing is not intact'))
            continue

        open(p, 'w', encoding='utf-8').write(out)
        done.append((rel, len(src.encode()), len(out.encode())))

    if CHECK:
        if hits:
            print('  c2pa manifest still present in:', file=sys.stderr)
            for h in hits:
                print(f'    {h}', file=sys.stderr)
            return 1
        print(f'  clean: no c2pa in any of {len(paths)} SVGs in public/brand/')
        return 0

    for rel, b, a in done:
        print(f'  {os.path.basename(rel):28} {b:>7} -> {a:>6} bytes  '
              f'(-{b - a}), XML parses, tree identical')
    if refused:
        print('\n  REFUSED, left untouched:', file=sys.stderr)
        for rel, why in refused:
            print(f'    {rel}: {why}', file=sys.stderr)
        return 1
    if not done:
        print(f'  nothing to do: no c2pa in any of {len(paths)} SVGs')
    else:
        print(f'\n  stripped {len(done)} of {len(paths)} SVGs, '
              f'{sum(b - a for _, b, a in done)} bytes removed in total')
    return 0


if __name__ == '__main__':
    sys.exit(main())
