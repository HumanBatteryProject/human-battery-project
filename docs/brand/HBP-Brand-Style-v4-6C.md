# The Human Battery Project™ Brand Style

**Version 4, direction 6C, weight contrast. Ruled 2026-12-28.**

This supersedes `docs/brand/HBP-Brand-Style-v3-Dawn.md` in full. That document
is kept, not deleted, and is marked superseded at its head.

**What changed and what did not.** The MARK changed completely and the DISPLAY
FACE changed with it. The Dawn palette did not change: section 3 below is
carried forward from v3 unaltered, and `brand/tokens.json` is still generated
to agree with it. Spacing, charts and the writing rules are unchanged too.

`public/brand/mark-spec.json` is the source for every ratio, colour and
minimum size in section 2. Where this document and that file disagree, the
file wins, because the files are the mark.

---

## 1. The direction: Dawn, in weight

The field is deep indigo, the hour before sunrise, not pure black. The mark on
it is built from weight rather than finish: there is no gradient, no specular
highlight, no metal. One amber moment per view; everything else is indigo,
ivory and copper.

## 2. The mark

**HUMAN in Archivo 300 beside BATTERY in Archivo 700. THE above and PROJECT
below, in copper, letter-spaced and centred. No symbol.**

The mark is the set of files in `public/brand/`. It is never rebuilt from live
text: the SVGs are OUTLINES, so they need no font installed and render
identically everywhere, and setting the words in Archivo and tracking them by
eye produces something close that is not the mark.

### Two shapes, two jobs

| Shape | Size | Contents | Used for |
| --- | --- | --- | --- |
| Wordmark | 937.70 x 133 | HUMAN BATTERY | Headers, footers |
| Lockup | 937.70 x 251.31 | adds THE and PROJECT | Covers, heroes, title pages |
| Monogram | 205.90 x 133 | HB | Anywhere below the wordmark minimum |
| Icon | 512 x 512 | HB on a rounded field | Favicons, app icons |

### The ground picks the cut

A `-dark` file is ivory ink `#F6F1E7` for dark grounds. A `-light` file is
copper ink `#5E3823` for light grounds. A `-mono` file is `currentColor` and
is for one-colour contexts only; it cannot be used in a PDF `<img>`, which has
no colour to inherit. The whole site and the whole portal sit on the indigo
field, so both are `-dark` throughout; documents are ivory, so they are
`-light`.

### Ratios, all against the cap height of the main line

| Measure | Value |
| --- | --- |
| THE and PROJECT size | 0.235 |
| Tracking on THE and PROJECT | 0.44em |
| Baseline gap | 0.42 |
| Space between HUMAN and BATTERY | 0.21 |
| Clear space, all four sides | 0.3 |

### Small sizes

Below **140px** wide for the wordmark, or **24px** for the icon, HUMAN steps
from weight 300 to weight 400, because the 300 breaks up at small sizes. The
`-small-` files are a different drawing, not the same one scaled. Use them
below the threshold and the full cut at or above it.

### Minimum sizes, which are a harder rule than the threshold

| Shape | Minimum |
| --- | --- |
| Full lockup | 180px wide |
| Wordmark | 110px wide |
| Icon | 16px |

Below the wordmark minimum, use the monogram. Do not shrink the wordmark past
it. `design.wordmark_for()` raises rather than guessing.

### Trademark ™

**The mark carries no symbol.** There is no glyph beside it, and nothing is
positioned against it. The one trademarked mark is a separate file,
`lockup-dark-tm.svg`, with the symbol drawn in; it is used on the home page
hero and nowhere else.

In TEXT the convention is unchanged and is a different thing: the first time
the programme name appears as prose in a document, page or email it carries a
™, via `design.PROGRAM_NAME_TM`. Later mentions do not. Use the trademark
symbol, not the registered symbol, until registration is granted.

### Never

Recolour it, add a gradient, glow, shadow, outline or blend mode, stretch it,
set it in another face, separate PROJECT from the lockup, or animate it. The
mark does not move. The home page loader fades it up over 240ms and holds; a
wordmark that spins reads as a page that failed.

## 3. Colour tokens

Carried forward from v3 unchanged. `brand/tokens.json` is generated to agree
with this table.

| Token | Ivory (page) | Field (dark) | Use |
| --- | --- | --- | --- |
| `surface-page` | #FBF9F5 | #000000 | The page. Ivory for documents, the book, PDFs |
| `surface-raised` | #F4EFE4 | #1C2742 | Panels, callouts, table headers. No shadows |
| `surface-field` | #0E1424 | #0E1424 | The brand field: covers, site header, title pages, anywhere the mark appears |
| `surface-night` | #000000 | #000000 | Book jacket only |
| `ink` | #1A1714 | #F6F1E7 | Body text |
| `ink-muted` | #6E655C | #A8A096 | Captions, secondary labels |
| `rule` | #E4DED2 | #2A3550 | Hairlines, borders, dividers. Never text |
| `copper` | #B4794F | #B4794F | Identity on the field only |
| `copper-light` | #D9A87A | #D9A87A | Copper text on dark. The only copper that passes on a raised panel |
| `copper-deep` | #7A4A2E | #7A4A2E | Headings and rules on ivory |
| `copper-ink` | #5E3823 | #5E3823 | Copper body text and small text on ivory |
| `copper-mid` | #9C603C | #9C603C | Large accents and figure strokes on ivory, 18pt and up |
| `specular` | #FEFBF6 | #FEFBF6 | Decoration only, never text. It is no longer a highlight on the mark: the 6C mark has none |
| `dawn-deep` | #2E4A6B | #2E4A6B | A fill on the field, never text on it |
| `dawn-ember` | #C25A3A | #C25A3A | Emphasis, large text only, never a large area |
| `dawn-amber` | #E8A24A | #E8A24A | First light. Once per view |
| `chart-1` | #BC6630 | #D2732F | First data series |
| `chart-2` | #2A78D6 | #3987E5 | Second data series |
| `chart-3` | #1BAF7A | #199E70 | Third data series. Always direct-labelled |
| `status-good` | #1F6B4A | #3FA97D | Pass states, always with an icon and a word |
| `status-warn` | #8A5A0F | #D9A441 | Caution and out-of-range |
| `status-critical` | #A32E22 | #E0705E | Failure and out-of-reference |

The five colours the mark itself uses are a subset, and they are listed in
`mark-spec.json`: copper `#B4794F`, ink on light `#5E3823`, ivory on dark
`#F6F1E7`, field indigo `#0E1424`, page ivory `#FBF9F5`.

### Two grounds, two coppers

The brand copper fails body text on ivory (3.45:1 against a 4.5:1
requirement). Documents use `copper-deep` for headings and `copper-ink` for
text. The field is for covers, title pages, the site header and the mark.

### Two surfaces

- **The app is dark.** The portal, site and dashboards sit on `surface-field`
  with panels on `surface-raised`.
- **Documents are ivory.** Program PDFs, the book, the Battery Kitchen and
  anything printed sit on `surface-page`.

## 4. Type

Two faces, three jobs. Both are SIL Open Font License and both are self-hosted
in `public/fonts/`; nothing loads a font from a third party.

| Role | Family | Rules |
| --- | --- | --- |
| Display | Archivo | Headings, eyebrows, labels and buttons. Tracked out for eyebrows and micro labels |
| Headings, labels, figures | Archivo | h1 34/40 700, h2 24/30 700, h3 17/24 600 +0.02em |
| Reading text | Spectral | body 16/26, small 13/20. The book and program documents |

**Only Archivo 600 and 700 are in the repository.** A lighter display weight
resolves to 600. The mark uses Archivo 300 and 700, but ships as outlines, so
it needs neither.

**Open: the display scale has not been recut.** The `--fs-display-sub` .82 and
`--fs-label` .62 steps were cut to compensate for a wide geometric face that
read large at equal size. Archivo is a normal-width grotesque and does not, so
those steps now overcorrect slightly and the labels read a little small. This
is logged in `public/styles.css` and `public/portal/portal.css` at the token
and is a separate decision with its own reading-level and contrast checks.

## 5. Spacing and corners

- Spacing: `space-1` 4px, `space-2` 8px, `space-3` 16px, `space-4` 24px,
  `space-5` 40px, `space-6` 64px (page margin).
- Clear space around the mark is 0.3 of its cap height, per section 2, NOT
  `space-6`. In the PDFs `design.clear_space_mm()` takes the larger of the two,
  because 0.3 of cap at footer size is about 1.4mm, which is not clear space.
- Corners: `radius-none` 0px is the default. `radius-sm` 4px for chips and
  badges. `radius-md` 10px is the largest radius anywhere. The icon's own
  rounded field is part of the drawing and is not a radius token.

## 6. Charts

- Up to three series only: `chart-1`, `chart-2`, `chart-3`. Past three, fold
  into "Other" or use small multiples.
- Sequential data: one hue, light to dark. Diverging: copper against blue with
  a warm grey middle, never copper against green.
- Status colours are separate from series colours and always come with an icon
  and a word.

## 7. Writing style (all member-facing copy)

- Third-to-fifth grade reading level. Every instruction says what to do and why.
- No em dashes. Use commas or periods.

## 8. Retired values

`brand/tokens.json` carries the machine-readable list and
`scripts/check_brand_pdfs.py` fails a commit that reintroduces one in a
generator. As of 2026-12-28 the retired set also includes the September mark
in all its files, its copper gradient stops, and the previous display face.

`scripts/check_brand.py` sweeps the whole tree for any trace of the retired
identity and is the check that matters here.

## 9. Logo files

Every file lives in `public/brand/`. `mark-spec.json` lists them and is the
source of truth.

| File | Use |
| --- | --- |
| `wordmark-dark.svg` / `wordmark-light.svg` | Headers and footers, at or above 140px |
| `wordmark-small-dark.svg` / `wordmark-small-light.svg` | The same, below 140px |
| `wordmark-mono.svg` | One-colour contexts, `currentColor` |
| `lockup-dark.svg` / `lockup-light.svg` | Covers, heroes, title pages |
| `lockup-dark-tm.svg` / `lockup-light-tm.svg` | The trademark lockup. Home page hero only |
| `lockup-mono.svg` | One-colour lockup |
| `monogram-dark.svg` / `monogram-light.svg` / `monogram-mono.svg` | Below the wordmark minimum |
| `icon-copper.svg` / `icon-indigo.svg` / `icon-ivory.svg` | Icons above 24px |
| `icon-small-copper.svg` / `icon-small-indigo.svg` | Icons at 24px and below |
| `favicon.svg` | The favicon. Byte-identical to `icon-small-copper.svg` |

The PNGs beside them are generated, never drawn:
`scripts/build_brand_rasters.py` renders the apple-touch-icon, the 16 and 32px
favicon fallbacks, the share card, the email wordmark and the print cuts the
PDFs use. Re-run it after any change to the SVGs. A second drawing is a thing
that drifts.

## 10. What enforces this

| Check | What it holds |
| --- | --- |
| `scripts/check_brand.py` | No trace of the retired identity anywhere in the tree, and no C2PA manifest in `public/brand/` |
| `scripts/check_logo.py` | The nineteen SVGs by sha256, no effect on the mark, no `.tm` span, the `-tm` lockup on the home page only |
| `scripts/check_brand_pdfs.py` | Every built PDF carries the mark, a trademark in its text, a brand face, and no retired value or missing asset in a generator |
| `scripts/check_palette.py` | Every colour resolves to a token |
| `.claude/hooks/protected-paths.py` | No agent writes anything in `public/brand/` |
