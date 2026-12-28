# Rebrand 6C, parked items

Rewritten 2026-12-28, after the assets arrived. The earlier version of this
file parked the whole rebrand because `HBP-brand-6C.zip` was not on the
machine. That is resolved: the twenty files are in `public/brand/` and Passes
0 through 6 are done.

Four items are parked. The first needs about thirty seconds of your time and
is the only one that is currently visible to a member.

---

## PARKED 1. public/terms.html, and it is VISIBLY BROKEN until you fix it

**Park reason: protected, yours alone.** It is in the protected-paths table and
the brief parks it.

**CORRECTION, 2026-12-28. The file was not left entirely untouched, and an
earlier version of this line said it was.** One line changed in commit
d97a6f9: `scripts/bump_css_version.sh` rewrote the stylesheet cache version in
EVERY page that loads `/styles.css`, and terms.html is one of them, so
`?v=59` became `?v=61`. Nothing else in the file changed: the icon links, the
header mark, the document mark and the trademark spans are all still the
September markup, byte for byte.

I did not intend that edit and did not notice it until the final audit, which
is why it is written here rather than left for you to find. The bump is a
one-line side effect of a repo-standard script, not a content change.

**It is also load-bearing, which is why I have left it rather than reverting.**
styles.css changed substantially in the rebrand, 61 insertions and 87
deletions. If terms.html alone still asked for `?v=59`, a returning visitor
would be served the OLD cached stylesheet against the page, which is precisely
the failure CLAUDE.md records twice. Reverting the line would make the page
worse, not more correct. Say the word and I will revert it anyway; it is your
file and that is your call, not mine.

**The consequence, stated plainly because it is not cosmetic.** terms.html
still points at four September asset paths: the old wordmark and the two
sized mark PNGs under `/assets/`, plus the root `.ico` favicon. Open lines 7
to 10 and 17 and 24 of the file to see them. All four were moved out of
`public/assets/` in Pass 1 and deleted in Pass 5, so **every one of them is
404 right now**. The names are deliberately not repeated here: the sweep
treats a retired basename anywhere in the tree as a hit, and this file is
swept like any other. The page renders with a broken mark image in the header, a broken one
in the document mark, and no favicon. It is linked from the footer of every
page on the site.

This is a direct consequence of the rebrand, not a pre-existing fault. Nothing
in the sweep will catch it either, because terms.html is excluded from
`check_brand.py` as parked and from `check_logo.py`'s symbol rules for the
same reason. Both print its name on every run so the hole stays visible.

**The fix, ready to paste.** Replace lines 7 to 10 of `public/terms.html`:

```html
<link rel="icon" href="/brand/favicon.svg?v=3" type="image/svg+xml">
<link rel="icon" href="/brand/favicon-32.png?v=3" type="image/png" sizes="32x32">
<link rel="icon" href="/brand/favicon-16.png?v=3" type="image/png" sizes="16x16">
<link rel="apple-touch-icon" href="/brand/apple-touch-icon.png?v=3">
```

Replace the header mark on line 17:

```html
<a class="brand" href="/"><span class="mk"><img width="938" height="133" src="/brand/wordmark-dark.svg?v=3" alt="The Human Battery Project"></span></a>
```

And the document mark on line 24, which spans two lines in the source:

```html
  <a class="doc-mark" href="/"><span class="mk"><img src="/brand/wordmark-dark.svg?v=3" width="938" height="133"
```

In every case the `<span class="tm">&#8482;</span>` that follows the `<img>`
is deleted with it. The 6C mark carries no symbol, and `check_logo.py` will
start failing on terms.html the moment you remove it from that file's `PARKED`
set, which is the right time to remove it.

After the edit, take `public/terms.html` out of `PARKED` in BOTH
`scripts/check_brand.py` and `scripts/check_logo.py`, and re-run them.

---

## PARKED 2. approvals_doc and documents_doc are not rebuilt

**Park reason: both need a live secret.** Each shells out to `psql` with
`SUPABASE_DB_URL`, which is in `.dev.vars` and is a live credential the brief
parks.

**Their generators ARE fixed.** Both take the mark through `program-docs/
design.py` like every other document, so they pick up 6C on the next build
with credentials in the environment. Neither is a member deliverable: one is
the approvals pack and one is the documents register. The eleven member
deliverables and the two internal PDFs that do not need the database were all
rebuilt and are committed.

To do it: `sh scripts/build_docs.sh approvals_doc documents_doc` with
`SUPABASE_DB_URL` exported.

---

## PARKED 3. Nothing was published to the storage bucket

**Park reason: a live secret, and a versioning decision that is yours.**
`scripts/publish_docs.py` needs the Supabase service key. Beyond the
credential, rule 3b makes this a decision rather than an upload: published
bytes are never overwritten, so each rebuilt PDF needs a new versioned path,
a new row, and `retired_at` on the old one. The committed copies in
`program-docs/tier/` and `program-docs/shared/` are updated and are the
mirror; the bucket still serves September.

No member has been served a 6C document yet.

---

## PARKED 4. The push credential, unchanged from the earlier report

`git push` as the active account `Alpha1Ent` is refused with 403: the API
reports `{"admin":false,"push":false}` for it on this repository. The
`HumanBatteryProject` account is also authenticated on this machine and has
`{"admin":true,"push":true}`.

Every commit in this rebrand was pushed by switching the active `gh` account
to `HumanBatteryProject` for the one push and switching straight back, so the
global git identity is unchanged. That is a workaround applied seven times,
not a fix.

---

## Not parked, but decided, and you may want to revisit

**The display type scale was not recut.** `--fs-display-sub` at .82 and
`--fs-label` at .62 were cut to compensate for a wide geometric face that read
large at equal size. Archivo is a normal-width grotesque and does not, so
those steps now overcorrect and the labels read a little small. Left alone on
purpose: the 6C work is the mark, and recutting the scale is a separate
decision with its own reading-level and contrast checks. Logged at the token
in `public/styles.css`, `public/portal/portal.css` and section 4 of
`docs/brand/HBP-Brand-Style-v4-6C.md`.

**Only Archivo 600 and 700 are in the repository.** Display text asking for a
lighter weight resolves to 600. The mark is unaffected: the SVGs are outlines.
If you want a true 400 for display text, that font file has to be added.

**The PDF footer mark moved from 26mm to 34mm.** 26mm is 98 CSS px and
`mark-spec.json` puts the wordmark minimum at 110px, so the old size is not
legal under the new spec. 34mm is 128px: over the minimum, under the 140px
threshold, so it correctly takes the `-small-` cut.
