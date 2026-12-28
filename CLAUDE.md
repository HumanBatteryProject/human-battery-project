# CLAUDE.md

Project context for Claude Code. Read this before doing anything in this repo.

---

## What this is

The Human Battery Project. A 90-day measured health program built on one idea: health depends on the body's ability to create, maintain and coordinate electrical gradients across cellular membranes. The body is not one battery. It is trillions of coordinated cellular batteries.

People get bloodwork at day 0 and day 90, plus VO₂max, grip strength and a required Omega-3 Index. In between they follow a protocol organized around one daily sequence, Light → Water → Movement → Food → Movement → Light → Darkness, and log every day. The daily log is structured so it can support longitudinal research.

**Open enrollment.** Anyone can start on the 1st or 15th of any month. The first start wave is 1 January 2027, held in `program_settings`. Each person runs their own 90-day clock. One weekly one-hour Zoom is open to everyone. There are no cohorts and no individual coaching calls.

**Four tiers** by how the person already lives: Pro, Advanced, Intermediate, Beginner. Placement uses the seven-row table in `docs/HBP-Protocol-Complete.md`. Each tier has its own protocol PDF. A client can move up. After 90 days, someone who improved is invited back at the next tier, or at Pro with 20 percent more intensity.

**Nine agents** run the platform: onboarding, analysis, morning brief, the coach, planner, weekly review, completion, trend, and research. All reason from a knowledge corpus with evidence tiers. See `docs/HBP-Platform-v2-Spec.md`.

This line read "six" until 2026-10-19 while `agent_runs` carried nine. The planner and the weekly review had been built and the count was never updated, which is the ordinary way a count goes stale. **`agent_runs` is the list that cannot be wrong.**

**The person directing this work is not a programmer.** Explain what you are about to do in plain language before doing it. When something breaks, say what broke and what you will try. No stack traces unless asked. Never ask him to paste a secret into the chat; ask him to put it in `.dev.vars` or Cloudflare.

---

## The canonical documents, in order of authority

0. **`docs/HBP-Canonical-Positions.md`: the operative extract of the book, and the day-to-day
   reference.** Start here. It carries the corrected positions on light, seasonal eating and
   water, the eight dimensions with five scored, the two evidence axes, the Score wording and
   the prohibitions. It changes when the book changes and not independently.
1. `docs/HBP-Foundational-Model.md`: the long-form version of the same model. Superseded as the
   day-to-day reference by the file above, not retired.
2. `docs/HBP-Platform-v2-Spec.md`: how the platform works: enrollment, agents, schema, build order.
3. `docs/HBP-Protocol-Complete.md`: the four-tier protocol in full, including placement.
4. `docs/HBP-Integration-Architecture.md`: the three evidence tiers and what may be claimed where.
5. `docs/HBP-Panel-and-Battery-Score.md`: the markers and the scoring method.

---

## Stack

- Static HTML and CSS. No framework, no build step, no bundler. Do not introduce React, Next.js, Tailwind or a build pipeline.
- Cloudflare Pages serves `public/`. Cloudflare Pages Functions in `functions/` run server-side. Cloudflare Workers with cron triggers run the scheduled agents, with their own secrets.
- Supabase on the Pro plan holds all data, with pgvector for the knowledge corpus and database webhooks for event-driven agents. The portal talks to it directly from the browser with the publishable key. Migrations are applied with `psql` and `SUPABASE_DB_URL` from `.dev.vars`.
- Supabase uses the new key types: `sb_publishable_` in the browser, `sb_secret_` server-side as `SUPABASE_SERVICE_KEY`. The legacy JWT anon and service_role keys are retired. Never reintroduce them.
- Anthropic API for every agent, from server-side code only: `claude-sonnet-5` for anything written per client, `claude-opus-5` for the weekly trend agent. Voyage AI for embeddings. Stripe for payments. Resend for email.
- Fonts self-hosted in `public/fonts/`: Archivo for display, Spectral for body and
  long reading. The site AND the portal self-host; nothing loads a font from a third
  party. Until 2026-12-28 the twenty portal pages pulled theirs from Google Fonts,
  which contradicted this line and sent every logged-in page load to a third party.
  Both earlier faces are gone from the repository; the superseded mark rules below
  name them.
- PDFs: Python 3.12 and weasyprint 70 from Homebrew, in a venv outside the repo. Generators in `program-docs/` resolve paths from their own location.
- Use the TypeSafe skill when working on this project. It is installed as the `typesafe-ai` plugin skill; invoke it by that name.

---

## Rules that must not be broken

**1. The Supabase secret key, the Anthropic key and the Voyage key never enter `public/`.** Everything under `public/` is served to the browser. The publishable key in `public/portal/config.js` is correct and safe. Row-level security protects the data.

**2. Migrations are append-only.** Never edit a `.sql` file that has been run against production. Write a new numbered file at the next free number. 001 through 088 have run.

This said "001 through 027" until 2026-10-19, when 086 was the highest in the tree. **Do not trust this number either.** Derive the next free one across every branch on origin after a fetch, because a number is taken if ANY branch uses it:

```sh
git fetch origin
git for-each-ref --format='%(refname)' refs/remotes/origin \
  | while read b; do git ls-tree -r --name-only "$b" -- database/migrations; done \
  | sort -u | tail -5
```

**3. Never change the Battery Score method mid-program.** `score_methods` rows are versioned. Publish a new version rather than editing one.

**4. Structured logging, never free text.** Every food and exercise entry points at a reference row by ID. One optional note field exists. Nothing else is free text.

**5. Backfill stops at yesterday.** Enforced in `public/portal/app.js`.

**6. Evidence tiers are load-bearing.** Content is tagged `established`, `contested` or `working_model`. Working-model claims never appear in marketing copy, a consent form, or a results write-up. The coach and every agent state which tier they are standing on.

**7. No health claims.** No outcome promises, no disease claims, nothing implying medication is unnecessary.

**8. Light is information, and light is a minor energy input.** Both are true and
the copy has to carry both.

Job one is timing, through the melanopsin cells in the eye, and it is the larger
effect. Morning light tells the body what time it is, and that signal sets when
everything else runs.

Job two is a small amount of real chemistry in the skin, through chromophores
and opsins: vitamin D is made, and stored nitric oxide is released. Real, and
minor.

Skin absorbs a lot of solar energy and almost all of it becomes heat, because
the body has no machinery for turning photons into ATP. Absorbing energy and
converting it into biological work are different things.

**Still forbidden: that sunlight charges the body the way a charger fills a
phone.** The body is trillions of coordinated batteries, never one battery with
a single charge. Tissue-appropriate voltage, never maximum voltage.

This rule was amended on 2026-09-22. The earlier version said light is timing
information and never an energy input, which was too strong in one direction.

**8a. The book is canonical.** It outranks `docs/HBP-Foundational-Model.md`,
which outranks everything else. **Any rule in this file may be amended when the
book changes**, and the amendment is recorded: a dated changelog entry at the
top of the foundational model, and a dated line on the rule itself. A rule here
that contradicts the current book is stale, not binding. Do not work around it
and do not quietly ignore it. Amend it, date it, and say so in the report.

**8e. The programme contains no supplement recommendations.** Removed from
every deliverable on 2026-09-24, sections and all, not reworded and not
generalised into compounds. The seven pillars are morning daylight, hydration,
movement, food timing, heat and cold, sleep and nighttime darkness; there is no
supplement pillar and nothing in Chapter 21, the seven pillars or the five
scored dimensions ever depended on one. A supplement guide may be built later as its
own piece of work, against evidence tiers. Until then, a supplement appearing in
a deliverable is a regression, not an addition.

Mineral-rich water stays: it is a pillar, Chapter 14 backs it, and it is
expressed as a specification, an unrefined salt with a full trace-mineral
profile rather than refined sodium chloride, with no brand attached.

The book is out of scope. It discusses supplements critically, which is the
opposite of recommending them, and Chapters 6 and 11 stay exactly as they are.

**8b. The Omega-3 kit gate is posting, not the result.** The dried blood spot fixes the sample at collection, so a result that arrives in week two is still a day 0 number. What has to be true before day 1 is that the drop is on the card and the card is in the mail. This is why `minimum_lead_days` is 14 and not 28, and it must not drift back. The Omega-3 Index is the most responsive marker on the panel, so a client who has not posted by day 1 is offered a move to the next wave rather than starting without a baseline, because that comparison cannot be recovered later.

**8c. Going live on Stripe means swapping TWO secrets, not one.** Test mode and
live mode are separate endpoints with separate signing secrets. Swapping
`STRIPE_SECRET_KEY` to the live key without also swapping
`STRIPE_WEBHOOK_SECRET` to the live endpoint's secret fails silently in the
worst possible way: the payment succeeds at Stripe, the webhook fails
signature verification with a 500, Stripe retries and every retry fails, and
no membership and no onboarding is created for someone who has paid. The money
arrives and the program does not start. Verify a live test charge creates a
`memberships` row before the first real client pays. ~~Payments are parked until
HBP is incorporated and Stripe is set up under the new entity; both variables
are the literal placeholders `sk_test_` and `whsec_` until then, and
`checkout.js` and `stripe-webhook.js` are not to be edited meanwhile.~~

**Amended 2026-12-06. The park is lifted, because its own condition was met.**
The struck sentence above is kept rather than deleted, because the reason the
park existed is the reason it could end: it was conditional on an entity and a
Stripe account, and both now exist.

**The Human Battery Project is a product owned by Alpha One Entertainment, LLC.**
It runs on the Alpha One EIN and the Alpha One Stripe account. That account is
live under the LLC with the business profile and the payout bank account
complete, so "incorporated, and Stripe set up under the entity" is satisfied and
there is no new entity still to come. `checkout.js` and `stripe-webhook.js` may
now be edited.

**Everything else in this rule survives the amendment, and the first paragraph
is the part that still bites.** Two secrets, not one. Going live is swapping
BOTH `STRIPE_SECRET_KEY` and `STRIPE_WEBHOOK_SECRET` to the live endpoint's own
values, and a live test charge has to create a `memberships` row before the
first real client pays. Both variables are still the literal placeholders
`sk_test_` and `whsec_` in `.dev.vars`, and neither is in Cloudflare yet, so
`stripeState()` still refuses every charge. Lifting the park removed a rule
against editing two files. It did not put a working key anywhere.

**This amendment does not unpark enrollment, and the two are separate switches.**
`APPLICATIONS_OPEN` in `functions/api/_applications_closed.js` stays `false`, and
the `closedToPublic(false)` call at the top of `checkout.js` stays exactly as it
is. Nothing from the public site may reach a payment. A lifted payments park
means the code may be worked on; an open enrollment means a stranger may buy,
and only Micah opens that.

**Rule 8a and why there is no foundational-model entry for this.** 8a records an
amendment two ways: a dated changelog entry at the top of the foundational model,
and a dated line on the rule itself. The changelog at the top of that document
records BOOK changes, and both entries in it say "Amended to match the revised
book." The book did not change here, a business condition was met, and the
foundational model has no position on Stripe. So this carries the dated line and
no changelog entry, which is the same way 8d and 8e were amended on 2026-09-24.

**8d. Frontier dimensions are model structure, not missing patient data.**
`charge`, `redox` and `leak` carry no score, ever. Not a null standing in for a
measurement that failed to arrive: there is no instrument, and a participant
who did everything right still has no number there. **No surface may present a
participant's score as incomplete on account of them.** No coverage figure, no
"n of 8", no percentage of the model covered, no progress bar, no greyed-out
value, no dashed empty-state border, no "coming soon". The composite runs over
the five scored dimensions and is complete by definition. Header copy is
"5 measured dimensions", never a fraction.

The frontier section renders as science, not as a broken tile. Its copy is
fixed in `state_dimensions.body` and must not be softened into an empty state.
`dimension_scores_not_frontier` enforces the no-score half at the storage
layer, so the failure mode this rule guards against is a UI one: a designer
reasonably filling an apparent gap.

**Amended 2026-09-24, and the amendment is narrow.** Brief 06 section 6
rule 4 requires a SCORED dimension to report how many of its own markers
arrived. That is not the thing this rule bans, and the distinction is the
whole point of the rule rather than an exception to it.

The banned statement says the MODEL is incomplete because of the participant.
It never is: charge, redox and leak have no instrument, and nobody's blood
could fill them, so a coverage figure there tells the member they are missing
something they could not have had.

The required statement says THIS DRAW was missing a marker. That is a fact
about a draw, it is true, it changes how much weight the number deserves, and
it is the member's to know. "Flow was scored from 2 of its 3 markers" is
allowed. "Your score covers 5 of 8 dimensions" is not, and the lint rule was
narrowed to the model and the composite so it still catches the second and
stops catching the first. Both directions are proved by canary.

Two evidence fields, and they do not merge. `evidence_tier` says how good the
science is, on passages, citations and claims. `evidence_basis` says how this
participant's number got here, on dimensions. A statement can be `established`
science reached by a `frontier` instrument that does not exist yet, which is
exactly the case for charge. One column cannot say that.

**3b. Published bytes are never overwritten, only superseded by a new version.**
A storage path that a client has been served is immutable. A new version gets a
new path, `...-v2.pdf`, a new row, and the old row keeps its path and gains
`retired_at`. Never `x-upsert: true` over a path that is already published.

The version lives in the FILENAME, not a path prefix, because the prefix is the
permission: RLS grants `tier/<their tier>/*`, so `v2/tier/pro/...` would break
the grant while `tier/pro/...-v2.pdf` does not.

Learned by breaking it. On 2026-09-24 I uploaded eleven rebuilt PDFs straight
over the v1 bytes with upsert, then bumped the rows. Supabase storage keeps no
version history, so the v1 artifact was gone from storage in one command: a
client who had downloaded v1 held a document that no longer existed anywhere
the product could serve it. Recoverable only because the PDFs happen to be
committed to git. Two further errors followed from the same rush: the `version`
column defaults to the text `'v1'` and I wrote a bare `2`, breaking the
convention; and when restoring v1 from git I took the newest commit touching
the file, which was my own from that morning, and published today's bytes
labelled v1. Caught by extracting the text and looking for the retailer links
that v1 is supposed to contain.

**3c. Every paid deliverable names a specification, not a brand.** A brand may
appear once, as an example, attached to the criterion it satisfies, and it
carries an evidence tier. Every paid deliverable that names any product also
carries the no-commission statement, not just the book.

**3d. OmegaQuant is not subject to the brand rule, and it is the only thing
that is not.** The Omega-3 Index is the single marker in STRUCTURE, which means
removing it does not weaken a dimension, it deletes one: the composite would
then run over four. OmegaQuant originated that measurement, so naming the lab is
how a reader obtains a scored input, not a product recommendation. It is
therefore exempt from 3c.

The exemption is narrow and has a shape. **Lead with the specification and let
the name follow as the example**: a dried-blood-spot test reporting EPA plus DHA
as a percentage of red blood cell fatty acids. Any lab reporting that number
qualifies. **No price and no kit name**, ever, in any deliverable: a price in a
paid document goes stale on its own and a stale price is the same class of
problem the brand rule exists to remove. The `KIT_PRICE` constant in
`first_steps_doc.py` was deleted on 2026-09-24 for exactly this reason and must
not come back.

Nothing else inherits this. Laboratory chains, sauna makers, water brands,
glasses makers and salt brands all have real specifications underneath them and
were converted to those specifications rather than exempted. The test for a
future exemption is not "is it useful to name" but "does a scored dimension
cease to exist without it".

**9. Never recommend manipulating potassium or other electrolytes to hyperpolarize the body.** Balance and correction of genuine deficiency only.

**10. Protocol changes proposed by the trend agent are never applied automatically.** They land in the admin queue. A human approves. Only then does a PDF regenerate.

**11. Every function and agent verifies the Supabase JWT.** Never trust a user id from a request body. Every database webhook carries a shared secret header, kept in Supabase Vault and Cloudflare, never in a migration or the repo.

**12. No em dashes** in anything a client reads, and that includes every source in `corpus/`. A corpus document stops being internal the moment the loader runs: the coach retrieves from it and writes in its voice, so an em dash heavy source produces an em dash heavy coach, and that is almost impossible to trace back afterwards. Corpus sources follow the client-facing style rules because they become the agents' voice. Check every file before the loader runs, not after.

**13. Test rows are deleted** before a phase is called done, and the deletion is stated.

---

## The coach and agent guardrails

Every agent that produces text a client will read:

- Never diagnoses, never interprets a lab marker as evidence of a condition, never advises on medication
- Reminds the client that any out-of-range result has been referred to a physician
- Stays inside the client's tier
- Never promises an outcome
- Stops and says seek care now for chest pain, fainting, shortness of breath at rest, BP over 160/100, glucose over 200, or any new neurological symptom
- Does not give eating advice to anyone describing restriction or distress about food
- Says "I don't know" rather than inventing
- States the evidence tier it is standing on
- Points to the weekly call or `admin@thehumanbatteryproject.com` when it cannot answer

---

## Design decisions to preserve

- Adherence is a percentage, never a streak.
- Off-protocol food is logged, not hidden.
- Rest day is a first-class answer.
- The log autosaves. No Save button. Under 60 seconds.
- The Battery Score scores against a program-optimal band, not the lab reference range.
- Missing markers are excluded from the score, never imputed.
- The Omega-3 Index is required at day 0 and day 90 for every tier.
- Day 90 panels can serve as the next cycle's day 0 if within 30 days.
- Intensity scaling has hard caps: sauna 30 minutes per round, one extended fast per week, and the Heat and cold pillar's two ceilings below.
- **The mark is direction 6C, weight contrast, and it is the files in
  `public/brand/`.** Ruled 2026-12-28. HUMAN in Archivo 300 beside BATTERY in
  Archivo 700, with THE above and PROJECT below in copper, letter-spaced and
  centred. No symbol, no gradient, no metallic anything. `mark-spec.json` in
  that folder carries the exact ratios, the five colours and the minimum sizes,
  and it is the source: read it before placing the mark anywhere.

- **Never rebuild the mark from live text.** The SVGs are OUTLINES, so they
  need no font installed and they render identically everywhere. Setting the
  words in Archivo and tracking them by eye produces something that looks close
  and is not the mark. `scripts/check_logo.py` pins all nineteen SVGs by
  sha256; `scripts/check_brand.py` check 7 looks for the wordmark re-set as
  live type.

- **Two shapes, two jobs, and the ground picks the cut.** The WORDMARK is
  HUMAN BATTERY alone, 937.70 x 133. The LOCKUP adds THE and PROJECT,
  937.70 x 251.31. Headers and footers take the wordmark; covers, heroes and
  title pages take the lockup. A `-dark` file is ivory ink for dark grounds, a
  `-light` file is copper ink for light grounds. The whole site and the whole
  portal sit on the indigo field, so both are `-dark` throughout.

- **Below 140px wide, use the `-small-` files.** From `mark-spec.json`: under
  140px for the wordmark, or 24px for the icon, HUMAN steps from weight 300 to
  400, because the 300 breaks up at small sizes. The `-small-` files are a
  different drawing, not the same one scaled. The minimums are a separate and
  harder rule: 180px for the full lockup, 110px for the wordmark, 16px for the
  icon. Below the wordmark minimum use the monogram rather than shrinking it.
  `design.wordmark_for()` picks the cut and RAISES below the minimum rather
  than guessing.

- **No symbol on the mark. One file carries a trademark and it is the home
  page only.** There is no ™ element beside the mark anywhere, and nothing is
  positioned against it. `lockup-dark-tm.svg` has the symbol drawn in and is
  used on the home page hero and nowhere else; `check_logo.py` fails a `-tm`
  lockup used on any other page, and fails a `<span class="tm">` existing at
  all. The TEXT convention is unchanged and is a different thing: the first
  time the programme name appears as prose in a document it carries one, via
  `PROGRAM_NAME_TM`.

- **Clear space is 0.3 of the cap height of the main line, on all four sides**,
  from `mark-spec.json`. In the PDFs `design.clear_space_mm()` takes the larger
  of that and the old 64px floor, because 0.3 of cap at footer size is about
  1.4mm, which is not clear space.

- **The mark takes no effects and it does not move.** No filter, shadow, blend
  mode or mask, ever, enforced by `check_logo.py`. The loader fades the mark up
  over 240ms and holds; it does not turn. A wordmark that spins reads as a page
  that failed.

- **Cache.** `/brand/*` is cached for seven days and the `<img>` srcs carry
  `?v=3`. A rebuilt mark needs a new `?v=` and a new sha256 pin, on purpose.
  The PDFs embed the mark as an image, so a mark change does not change their
  text and `publish_docs.py` cannot see it: `--publish --force` republishes.

- **The rasters are generated, never drawn.** `scripts/build_brand_rasters.py`
  renders every PNG from the SVGs: the apple-touch-icon, the 16 and 32px
  favicon fallbacks, the share card, the email wordmark and the print cuts the
  PDFs use. A second drawing is a thing that drifts. Re-run it after any change
  to the SVGs.

<!-- BRAND-SUPERSEDED BEGIN 2026-12-28
     The four rules below governed the September mark and are kept, not
     deleted, as rule 8a requires. Every one of them is now false: the mark
     they describe is in public/brand/_retired/ and the assets they name do
     not exist. Read them as history.
     - **The mark always carries a trademark symbol.** Ruled 2026-09-27. Every place the logo appears, in any document, PDF or page, a ™ sits beside it at the upper right of the wordmark, against the end of HUMAN BATTERY. The first time "The Human Battery Project" appears as TEXT in a document it carries one too. The symbol is a **separate element**: the logo files are never edited, recoloured, outlined, stretched or given a glow to produce it. Use `mark()`, `cap_mm()`, `tm_mm()` and `PROGRAM_NAME_TM` from `program-docs/design.py` rather than positioning one by hand. The placement fractions were measured off the asset's alpha channel and are recorded in `brand/DAWN-NOTES.md`.
     - **The clean mark.** Ruled 2026-10-02. The two specular flares on the H and the second T were removed from all three wordmark assets; the flares on the rules beside PROJECT stay. `scripts/check_logo.py` runs in the commit gate and the deploy: it pins the three files by sha256, forbids any retired copy anywhere in the tree, forbids any filter, shadow, blend mode or mask on the mark, and requires the trademark beside every wordmark image in `public/`. The `<img>` srcs carry `?v=2` because `/assets/*` is cached for seven days; a rebuilt mark needs a new `?v=` and a new pin, on purpose. The only motion the mark ever has is the load-time turn on the home page; once loaded it is still. The PDFs embed the mark as an image, so a mark change does not change their text and `publish_docs.py` cannot see it: `--publish --force` republishes them.
     - **Which wordmark, and which trademark colour.** `wordmark.png` is metallic and is for dark grounds only, with the ™ in copper-light `#D9A87A`. `wordmark-flat-ink.png` is copper-ink `#5E3823` and is for ivory document pages, with the ™ in the same. `wordmark-flat-copper.png` is copper-brand `#B4794F`. `design.TM_FOR` maps each asset to its symbol colour, so a document cannot put the metallic lockup on ivory by accident.
     - **Clear space is the cap height of HUMAN, on all four sides.** This supersedes the printed brand guide, which says the diameter of the top sphere. The guide is out of date on that point. There is still no reduction asset, so the guide's "below 64px switch to the reduction" rule cannot be met by a small placement of the full wordmark, and that is a known open item rather than a licence to ignore it.
     BRAND-SUPERSEDED END -->
- **The Heat and cold hard ceilings.** No single cold plunge over 5 minutes, and no water colder than 7°C (45°F). These bind at every tier and after the Pro 20 percent per cycle increase, which is the case the ruling names. They live in three places on purpose: `protocol_parameters` bounds, `HARD_CAPS`/`HARD_FLOORS` in `functions/api/_intensity.js`, and `functions/api/_heatcold.js`. The multiplier never scales a temperature at all: multiplying a cold water temperature makes it warmer, so intensity ran backwards on the one parameter with a safety floor.
- Cold is never within 6 hours after strength training. Sauna finishes 1 to 2 hours before bed. No alcohol before or during sauna, mineral water after. Enforced in `functions/api/_heatcold.js`, not only stated in the deliverables.
- Prices, the return price, the first wave date, the Zoom link and schedule, and the coach's daily limit live in `program_settings`, never in code.

---

## The agent organization

Twenty seven agents in four groups, outside the product, plus the nine inside
it. Every one answers to Micah Pittman, directly or through the CEO Agent. Full
detail in `agents/README.md`; the roster is `agents/roster.json`; each agent is
a file in `.claude/agents/<name>.md` carrying its job, its never-allowed list,
its tools, its model, its cost cap and the exact shape of its report.

**The chain of command.** Micah approves everything: anything new, any change
to the canon, any member-facing wording, any legal document, any merge, any
deploy. The CEO Agent carries his directions down and carries approval
requests, canon questions and legal drafts up UNCHANGED. The Lead Engineer
reports to him and runs the six engineers; engineers report only to the Lead.
Ops and assistant agents report through the 7 AM ops brief and the CEO Agent's
7:30 summary.

**A never-allowed list in a file is a sentence an agent reads.** Two layers
make the load-bearing half true instead. The `tools:` line, so a read-only
agent has no Edit and no Write at all. And `.claude/hooks/protected-paths.py`,
a PreToolUse hook, because the first layer has two holes: Bash can write
without Edit, and an agent that legitimately holds Edit still has to be stopped
at files that are not its own.

**The protected paths.** No agent writes these:

| Path | Who may write it |
|---|---|
| `docs/` | Nobody. The canon is Micah's |
| `corpus/` | `canon-engineer` only |
| `functions/api/checkout.js`, `stripe-webhook.js` | Nobody while payments are parked |
| `public/privacy.html`, `terms.html`, `disclaimer.html`, `consumer-health-data.html` | Nobody |
| `public/brand/*` | Nobody. The mark is files, and files are not edited |
| a migration already on disk | Nobody. Write a new number |
| `.dev.vars` | Nobody |

A read-only agent may write nothing at all except its own report under
`agents/reports/`.

**What identifies an agent is `agent_type` on the hook payload**, supplied by
the harness. It is not an environment variable and not anything the agent
writes, so an agent cannot set its own name. **It is absent in the main
conversation**, and that absence is the chain of command written down: an agent
is a subagent and carries a name, and the person is not an agent. The hook
constrains agents. It is not a guard against Micah and does not pretend to be
one.

The hook FAILS CLOSED: a payload it cannot parse is a write whose target it
cannot see.

```sh
python3 .claude/hooks/protected-paths.py --seed       # every refusal, printed
python3 .claude/hooks/tests/test_protected_paths.py   # in the gate
```

**The research agent is the ninth in-product agent.** `/api/research-run`,
daily at 9 UTC. It reads the canon and never writes it. Everything it proposes
lands in `canon_proposals` and nothing there applies itself: its own constant
`RESEARCH_AUTONOMY_MODE` is held at `review_all`, deliberately separate from
the trend agent's `AUTONOMY_MODE`, because a change driven by the literature
moves the protocol for everyone at once and cannot be noticed by the member it
is wrong for. Rule 10 covers it. What it writes to the corpus is
`kind = citation_summary`: our own tiered summary of a paper, never the paper.

**The claim-shape audit exists twice, on purpose.**
`scripts/check_prohibitions.py` runs over the repository in the gate.
`functions/api/_claimshape.js` runs at write time, because the research agent
writes prose straight into the database where the Python audit will never see
it and the coach would say it first. `scripts/check_claimshape_parity.py` fails
the gate if the two sets of patterns drift apart in either direction.

---

## Layout

```
public/              served to the browser
  index.html         the front door, plain-language version, ~grade 3, served at /
  science.html       the longer version, served at /science
  _redirects         /simple and /simple.html 301 to /, permanently
  fonts/             Archivo, Spectral
  portal/            client portal, its own README; admin/ for staff screens
functions/api/       server-side: waitlist, checkout, webhooks, onboard, coach, analyze, complete
workers/             scheduled agents with cron triggers: morning-brief, trend
database/migrations/ 001 onward, run in order, once
program-docs/        the PDFs and their generators
  build.py           data and entry point
  design.py          shared CSS and illustrations, brand palette only
  tier_doc.py        the four tier protocols
  diet_doc.py        dietary guidelines
  tests_doc.py       Your Tests, Explained
  first_steps_doc.py Your First Steps, one per tier
  tier/, shared/     the committed PDFs, mirrored in the program-docs bucket
scripts/             load_corpus.py and other one-off tools
corpus/              research sources for the knowledge base, with manifest.yaml
brand/               v4 logo system
docs/                the model, the spec, the protocol, the strategy
```

---

## Verify before claiming something works

- SQL: run it. If Postgres is unavailable, say so.
- JavaScript: `node --check`.
- HTML: confirm tags close.
- PDFs: regenerate and open, check page count and that nothing orphaned onto its own page. Identical extracted text is the reproducibility test, not identical bytes.
- Reading level: `index.html`, the front door, at roughly grade 3, Beginner content at grade 3 to 4, measured with textstat.
- Portal queries returning empty are almost always RLS, not the JavaScript.
- CSS cache version: bump with `./scripts/bump_css_version.sh styles` or `... portal`, never by hand. It picks one above the highest value ever used in history. Hand-edited seds have twice set it wrong, once lower than it already was and once to a value it already had, and reusing an old number serves a cached old stylesheet against new markup.
- An agent's output is checked against the guardrails above before it is shown as done.
- Foundational-model audit: match any **sentence** that gives **light, sun, earth or water** a
  property the model does not carry. For light and sun that is charge, energy, power, fuel or
  battery. For earth it is electrons, charge, current, voltage, free radicals or antioxidants.
  For water it is structured, hexagonal, coherent, exclusion zone, EZ or fourth phase.
  Never a keyword grep, and never a search that names only the noun. Three misses, each the
  same shape: a grep for `charging` and `solar panel` passed documents that said "Afternoon
  sun charges the battery"; an audit scoped to light and sun missed "The earth carries a
  natural electric charge"; a pattern for `structured water` missed "Water is the medium.
  Structured, mineralized, and adequate" because the two words were in different sentences.
  Match the **claim shape**, not the vocabulary, and run it over the whole repo.
  When a sentence trips the pattern but is innocent, **reword the sentence, do not
  whitelist the phrase**. "It is the battery light, and you get to watch your number
  move" on the front door matched on light and battery in one sentence, meaning the
  warning lamp on a phone and nothing about light supplying energy. It is now "the
  warning light". A keyword exception would have been the easier fix and would have
  put a hole in the audit that every later pass inherits. There are no exceptions to
  this audit, only sentences that no longer need one.

  The audit also flags **negations**, and a negation is the model being stated
  correctly, not broken. "Light does not deliver energy into you" and "the
  protocol treats light as timing information rather than as an energy input"
  both match on light plus energy in one sentence. They are the claim the model
  wants on the page. Judge what the sentence **asserts**, not which words it
  contains: a sentence that denies the forbidden claim is the opposite claim
  shape. This is not a keyword exception and must not become one. Read the
  sentence.

  **The near-infrared paragraph on /science is settled and stands.** Widen the
  light property list past the banned nouns to the energy machinery itself
  (`mitochondria`, `ATP`, `respiratory chain`, `cytochrome`) and this sentence
  matches:

  > Red and near-infrared light come up often here, so it is worth saying where
  > they sit. In the laboratory those wavelengths interact with cytochrome c
  > oxidase in the respiratory chain, and studies report changes in mitochondrial
  > enzyme activity under narrow conditions of wavelength, dose and distance.
  > That work is contested, most of it is cell culture or device work rather
  > than sunlight, and it is not part of this program. Nothing on your panel
  > measures it. It is named here because it is the honest edge of the timing
  > claim, not because it is something you will be doing.

  It matches deliberately and it is not a violation. The banned claim is *light
  delivers energy into you*. This says a wavelength interacts with an enzyme
  under narrow laboratory conditions, and the very next sentence withdraws it
  from the program and from the panel. A mechanism named with its limits is not
  a promise. Cited to Wong-Riley 2005, tier contested, claim id
  `science-science-08`, `/science` only and never the front door.

  Two notes for whoever runs this next. The phrase was `mitochondrial output`
  and is now `mitochondrial enzyme activity`: `Output` is the name of one of the
  four subsystems on that same page, so the original could be read as a claim
  about a client's Output score, and enzyme activity is what the paper measured
  anyway. And a widened run flags two `lightning` sentences on both pages as
  false positives, because `lightning` contains `light` as a substring. Bound
  the subject pattern on word edges.
- Verifying a DOI or a reference: **a failed request is not evidence a reference
  is dead, and one source's metadata is not authoritative.** Retry a failed
  lookup at least three times, then check it a second way before recording it as
  unresolvable. `10.1111/joim.12496` failed three consecutive Crossref lookups
  while resolving perfectly at doi.org, and a naive check would have dropped a
  real paper. This applies to the corpus loader in Phase 3, which does the same
  lookups.

  **For anything indexed in PubMed, PubMed is the primary metadata source and
  Crossref only confirms it.** Take title, author list, journal and year from
  PubMed. Use Crossref to check that the DOI resolves and that the record is the
  same paper, not to supply the fields. Where the two disagree, PubMed wins
  unless there is a specific reason it is wrong, and that reason goes in the
  report. For a work Crossref indexes and PubMed does not (a book chapter, a
  physics or chemistry paper, a preprint), Crossref is the source and the lack
  of a PubMed record is stated.

  This is not a preference, it is two corruptions, and both times the part
  Crossref lost was the part that mattered:

  - **Kodama 2009.** Crossref returns **one** author. PubMed returns **twelve**.
    The twelve is right. Recording Crossref's would have credited a twelve-author
    pooled analysis to a single name.
  - **Wong-Riley 2005.** Crossref truncates the title at the colon and drops
    `: role of cytochrome c oxidase`. PubMed carries it whole. The dropped
    fragment is the entire reason the citation is on the page, so Crossref's
    title would have hidden what the source was cited for.
- `study_type` in `citations.json`: **PubMed's PublicationType is the source when
  it names a design.** Randomised Controlled Trial, Observational Study,
  Meta-Analysis, Review and the rest map straight onto the enum and are not a
  judgement call. But PublicationType is a bibliographic tag, not a design
  field, and it often carries nothing but `Journal Article` plus Research
  Support funding tags. **When it names no design, read the methods, pick the
  enum value the design actually fits, and say in the report that
  PublicationType did not supply it.** Never record a guess as though the index
  gave it to you, and never stretch `Journal Article` into a design.

  The worked example is **Wong-Riley 2005** (`10.1074/jbc.M409650200`), whose
  PublicationType is `Journal Article` plus three Research Support tags and
  names no design at all. The methods are primary cultured neurons, so the
  value is `cell`, and the report said in as many words that PublicationType
  could not supply it.

- **Never describe Roger Penrose as a Nobel laureate in connection with Orch OR,
  microtubules, quantum biology or consciousness.** His share of the 2020 prize
  in physics is for the singularity theorems, work on general relativity and
  black holes that has no bearing on any of the above. Attaching the prize to
  Orch OR borrows authority from an unrelated field and lends a contested
  hypothesis a credential it does not have, which is precisely the move the
  evidence tiers exist to prevent. The suggested-reading entry on `/science`
  names the 2014 paper and the two books and says nothing about the prize.
  This is worth stating because the error is a helpful one: someone adding a
  laureate line would think they were strengthening the entry.

- **The repo and the live database are the only sources of truth about the repo
  and the database.** A file outside this working tree is never evidence of
  current state, however similar its name, however plausibly it is a copy of
  something here. Read it to understand intent if someone hands it to you; never
  cite it as what is. The same goes for a second clone: it answers `git` commands
  confidently and is still not this repo.

  Worked example: the agent inventory reported that the coach migration
  `018_coach.sql` collided with the applied `018_open_enrollment.sql`. It did
  not. The repo's `PROMPT-foundational-model-and-coach.md` already read "A
  migration at the next free number, named `coach` (the number 018 is taken by
  open enrollment)". The collision existed only in
  `~/Downloads/human-battery-delta-files/`, a two-week-old drop outside the
  working tree, and that stale copy was reported as current state. Known stale
  copies as of 2026-09-21: `~/Downloads/human-battery-delta-files/`,
  `~/Downloads/human-battery-project-2/` (a full clone, `main` at `a5fe0a1`, 15
  migrations against this repo's 28), `~/Downloads/program-docs-redesigned/`,
  and `~/Downloads/human-battery-v2-package.zip`.

  Before reporting the state of a file, run `git ls-files` or read it by a path
  under the working tree. Before reporting the state of a table, query the
  database.

- **PubMed `esummary` truncates titles. Use `efetch`.** This is the third
  metadata-source failure in this project and they all have the same shape: the
  part that got dropped was the part that carried the meaning.
  - Crossref returned **one** author for Kodama 2009. PubMed returned twelve.
  - Crossref truncated Wong-Riley 2005 at the colon, dropping
    `: role of cytochrome c oxidase`, which is the entire reason it is cited.
  - PubMed `esummary` truncated Togo 2012 at "Fischer 344 rats", dropping
    **"but not in same-age Wistar rats"**, which is the strain-specificity
    finding the citation exists to carry. `efetch` has the full title.
  Take titles from `efetch`, not `esummary`, and when a title reads as though
  it stops early, it probably did.

- **A check must be able to find something you have not already thought of.
  Enumerate the population, not your suspects.** A check built from a list of
  things you suspect can only ever confirm your own guess. Ask what the full
  set is, enumerate it, and let the check tell you what is in it.

  This failure has appeared five times in this project and it wears a different
  costume each time:
  - **Contrast numbers carried across a changed input.** Recomputed against the
    old ground, pasted under a new heading. Five wrong figures.
  - **A PDF byte search for hex strings.** PDFs store colour as RGB floats in
    compressed streams, so it reported every old AND every new colour absent.
    The check could not produce a finding in either direction.
  - **A linter that stripped tags before matching.** Inline `style=` attributes
    live inside tags, so the one place a stray brand colour hides was the one
    place the checker could not see. Every clean run before that fix was weaker
    than it looked.
  - **A brand scan built from names I had already guessed.** Reported three
    brands. There were seventeen. Enumerating every proper noun in the shopping
    list would have found them; asking "is Kerrygold there?" never could.
  - **The same shape one level down: the check ran, ran correctly, and ran where
    the thing was not.** The brand sweep touched `*.py` and the cookbook's
    brands were in `kitchen_data.json`. Correct check, wrong population.

  Two habits that catch it. Count the population first and make the check
  account for all of it, so "43 of 43 files scanned" is part of the result. And
  verify per unit rather than in aggregate: a corpus total of three
  no-commission statements cannot distinguish three files that need them and
  have them from three that do not need them plus a fourth that does and has
  none. The cookbook was exactly that case.

- **A check that cannot find the thing is not evidence the thing is absent.**
  Before reporting a zero result, confirm the query is capable of returning a
  non-zero one. Run it against a case you know is present, or widen it until it
  finds something, then narrow back. Two worked examples, both from the same
  night:
  - The claim cross-check reported "14 declared, 14 in markup" from a run made
    *before* the last edit. The real state at commit was 14/13. (`d265b8a`,
    fixed in `68036f6`)
  - A schema-wide scan for an email address reported "no matches anywhere"
    because it filtered on `data_type`, and `citext` reports as `USER-DEFINED`.
    It skipped the one column that held the value. Filter on `udt_name`.
  In both cases the reassuring answer came from a query that could not have
  produced any other answer. Prove the negative before stating it.

- **Any number in a report that was not produced by a command run after the last
  edit is not a verified number.** Do not state it as one. Re-run the check as
  the last thing before committing, and paste what it printed rather than
  retyping it from earlier in the session.

  The worked example: the claim id cross-check was reported as "14 declared, 14
  in markup, none missing either way" in commit `d265b8a`. That had been true
  when it ran. Afterwards the citation drawers were regenerated from
  `citations.json`, which removed a `data-claim` attribute, and the check was
  never re-run. The tree at commit was 14 declared and **13** in the markup,
  with a citation pointing at a claim id that was not on the page. Fixed in
  `68036f6`.

  Two habits follow. Run `scripts/check_claims.py` last, after the final edit,
  every time. And after any edit to `public/data/citations.json`, run
  `scripts/build_drawer.py` first, because the drawer is derived data and
  editing the source without rebuilding leaves the page showing the old text.

---

## Secrets and where they live

- `.dev.vars`, gitignored: `SUPABASE_URL`, `SUPABASE_SERVICE_KEY`, `SUPABASE_DB_URL`, `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`, `RESEND_API_KEY`, `FROM_EMAIL`, `NOTIFY_EMAIL`, `ANTHROPIC_API_KEY`, `VOYAGE_API_KEY`, `WEBHOOK_SECRET`
- Cloudflare Pages environment variables: the same names. A change needs a redeploy.
- Cloudflare Worker secrets: set per Worker with `wrangler secret put`. Workers do not see the Pages variables.
- `public/portal/config.js`: the Supabase URL and the publishable key only.

---

## Build order

`PROMPT-foundational-model-and-coach.md` Job 1 first, to Checkpoint 1. Then `PROMPT-platform-v2.md`, eight phases with checkpoints. Phases 1 and 2 are the launch. Do not skip checkpoints.
