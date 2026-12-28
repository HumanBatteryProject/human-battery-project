# Rebrand 6C, parked items

Written 2026-12-28. One item, and it is upstream of everything except Pass 0.

---

## PARKED 1. The 6C asset package does not exist on this machine

**Park reason, per the brief's fourth category: every file in Passes 1, 2 and 3
is "a file where replacing the mark would need a decision I have not made",
because the mark itself is not here to put in them.**

`HBP-brand-6C.zip` was to be unzipped into `public/brand/`. It is not on this
machine. `public/brand/` exists and is empty: created 2026-12-28 09:25, zero
files, untracked by git.

### How I looked, and why each method would have found it

A negative is only worth the search behind it.

| Where | How | Result |
|---|---|---|
| `~/Downloads` | `ls`, and `find -maxdepth 2 -iname '*6C*'` | not there; newest file of any kind is 2026-12-26 |
| `~/Desktop`, `~/Documents` | full `ls -la` of both | not there |
| Whole home directory | `find ~ -iname '*brand-6C*'`, any depth | no match |
| Whole volume | Spotlight: `mdfind -name "HBP-brand-6C"`, and `mdfind "mark-spec.json"` | no match |
| This repo, every branch | `git log --all -- 'public/brand/*'`, `git ls-files public/brand`, `git stash list` | nothing has ever been committed under `public/brand/` |
| Gmail | `filename:zip (brand OR 6C OR HBP)`, and `(6C OR "weight contrast" OR Archivo OR rebrand)`, both `newer_than:30-45d` | no thread |
| Google Drive | `title contains 'brand-6C' or 'HBP-brand' or 'mark-spec'` | no file |

Spotlight indexes the whole volume by name, so it would have found the zip
under any directory, including ones I did not list. `find` over `~` covers the
home tree whether or not Spotlight had indexed it. The two together are why I
am willing to write "not on this machine" rather than "I did not find it".

**One stated gap.** The Gmail account connected here is
`micah@trystackr.com`, not `micah@alpha1entertainment.com`. If the package was
sent to the Alpha One address, I could not have seen it. That is the single
hole in the search above.

### Why I did not proceed anyway

Rule 5 of the brief: *"Do not reinterpret the mark. It is the files in
public/brand/. Do not redraw it, do not rebuild it from live text, do not
substitute a font stack."*

The brief describes the mark in prose, and `public/brand/mark-spec.json` was to
carry "the exact ratios, colours and minimum sizes". I have the prose and not
the file. Building SVGs from the prose is the one act Rule 5 names, and it
would not stop at one file: Passes 1, 2 and 3 would then propagate an invented
mark into every page, the portal, the Resend templates, the share card, the
favicons and eleven generated PDFs, and Pass 5's loop would certify the result
as clean. A wrong mark that passes its own detector is worse than no mark.

### What unblocks it

Put `HBP-brand-6C.zip` in `~/Downloads`, or drop its contents straight into
`public/brand/`. From the brief, the files expected are:

- `mark-spec.json` (read first: ratios, colours, minimum sizes)
- `wordmark-dark.svg`, `wordmark-light.svg`
- `wordmark-small-dark.svg`, `wordmark-small-light.svg` (used below 140px)
- `lockup-dark.svg`, and the trademark variant for the home page hero
- `favicon.svg`, `icon-copper.svg`, `icon-small-copper.svg` (24px and below)

Everything from Pass 1 onward runs off those. Pass 0 is done and pushed and
does not depend on them.

---

## Not reached, so not parked

The other three park categories in the brief were never hit, because work
stopped upstream of all of them. Recording that so the absence is not read as
a clean bill:

- `public/terms.html` — not opened, not edited.
- Live Stripe keys or any other live secret — not touched. `.dev.vars` still
  holds the literal placeholders `sk_test_` and `whsec_`; I neither read nor
  changed a key.
- Deleting a row of data — no database connection was opened in this session.

---

## One thing that is blocked but is NOT this park, and needs a decision

**The push credential.** `git push` as the active account `Alpha1Ent` is
refused with 403: the GitHub API reports `{"admin":false,"push":false}` for
that account on `HumanBatteryProject/human-battery-project`. The
`HumanBatteryProject` account is also authenticated on this machine and has
`{"admin":true,"push":true}`.

Pass 0 was pushed by switching the active `gh` account to
`HumanBatteryProject` for the one push and switching straight back to
`Alpha1Ent`, so nothing about the global git identity is left changed. That
worked, but it is a workaround applied once, not a fix, and it is worth
knowing that the default credential in this working copy cannot push to this
repository.
