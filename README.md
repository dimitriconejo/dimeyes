# Dimeyes

An agent skill that reviews, audits, corrects and designs with the eye of Dimitri Conejo Sanz, a strict, detail-obsessed UX/UI designer in Madrid whose north star is harmony.

It follows the open `SKILL.md` standard, so it works in Claude, Codex and any agent that reads skills.

Skill page: [skills.dimitriconejo.com/dimeyes](https://skills.dimitriconejo.com/dimeyes)

## What it does

Dimeyes looks at a design the way Dimitri looks at it and reviews it as hard as he would: down to the detail, without beating around the bush. Every correction comes with an exact value from the design's own system, such as "24 → 32" or "radius 12 → 8".

**His eye, not his style.** The skill keeps two layers apart. His eye is how he sees and judges design, and it applies to every design, whatever its style, brand or medium. His style is how his own work looks; it is documented as a reference, never a template, and it is only used when designing for him, for his own products, or when asked to design "like him". A colourful kids' app, a brutalist poster or a corporate dashboard is never pushed towards his look.

**Harmony is the north star.** In his words: *"A design is beautiful when you feel a harmony; when the eye feels the beauty."* Harmony comes from a rhythm built from a few repeated values, shared alignment axes, a coherent typographic voice, colour with clear roles, consistent components, and nothing that pulls the eye without a reason. The skill runs a harmony test on every design and keeps the counts (distinct gaps, alignment axes, type sizes and weights, colour roles, the odd element out) as evidence.

**Any design, in its own language.** Web, app, UX flow, dashboard, graphic piece, template or logo. It first reads the design's own system (spacing base, type scale, palette, radii, components, tone) and judges against that system and against his eye. A design built on a base of 4 or 8 is corrected to its own values, not re-scaled to his. Consistently bad is still bad.

**It measures when it can.** On a website it renders at 1440×900 and 390×844 and runs `scripts/measure.js` in the browser. On a graphic piece built in HTML it runs `scripts/measure-graphic.py`, which measures the gaps between letter bodies, the margins, the rhythm between blocks, the safe area and the logo; each flag is checked on the render before anything changes, and a clean report never passes a piece. On a screenshot it calibrates against known references and marks estimates with "~". With a Figma server connected, it takes exact values from Figma. Without a browser tool, it audits the CSS values directly and says the render was not checked.

## Modes

| Mode | What it does | Ask in English | Spanish it also understands | Touches files? |
|---|---|---|---|---|
| **Review** | Verdict, diagnosis and corrections with exact values | "Review this", "What would you change?", "Is this OK?", `/dimeyes` | "pásale el ojo", "revísalo", "critica", "¿qué le cambiarías?", "¿está bien?", "¿lo firmarías?", "dame feedback" | No |
| **Correct** | Reviews, then applies the corrections, finishes them to the pixel and judges the render with fresh eyes beside the original | "Correct it", "Polish it", "Fix it" | "corrígelo", "púlelo", "arréglalo", "mejóralo", "aplícalo" | Editable files only |
| **Audit** | Objective evaluation by dimension and a prioritised list of improvements | "Just audit it", "Only your opinion, don't change anything", `/dimeyes audit` | "solo audita", "solo tu opinión", "sin tocar nada", "qué habría que mejorar" | Never |
| **Design** | Designs or redesigns with his process, then judges the render with fresh eyes | "Design…", "Redesign…", "Design it the way Dimitri would", `/dimeyes design …` | "diseña", "crea", "maqueta", "hazme", "rediseña", "diseña como yo" | Yes |

When the ask is ambiguous, it reviews and offers to correct. It never edits a file you only asked an opinion about.

In correct mode, an editable file in your workspace (HTML, CSS, JSX…) is edited after the corrections are shown, with a list of what changed. For an image, a URL or a Figma frame, the corrections table plus a corrected spec is the correction. In an app or a site whose screens share tokens and components, a fix lands at the source (the token file, the shared component) even when you named one screen, and the answer names the other screens it reaches. A rethink is shown apart and applied only when you pick it.

## Install

### skills CLI

Uses the [`skills`](https://github.com/vercel-labs/skills) CLI, which finds the `SKILL.md` at the root of this repository and installs it for the agents you choose: Claude Code, Codex, Cursor and others.

```bash
npx skills add dimitriconejo/dimeyes
```

This installs into the current project. Add `-g` to make it available in every project.

### Claude Code

Clone it into your personal skills folder:

```bash
git clone https://github.com/dimitriconejo/dimeyes.git ~/.claude/skills/dimeyes
```

If you want to work on the skill, clone it anywhere and link it instead:

```bash
git clone https://github.com/dimitriconejo/dimeyes.git
mkdir -p ~/.claude/skills
ln -s "$PWD/dimeyes" ~/.claude/skills/dimeyes
```

### Codex

Codex reads personal skills from `~/.agents/skills`:

```bash
git clone https://github.com/dimitriconejo/dimeyes.git ~/.agents/skills/dimeyes
```

Mention it with `$dimeyes`, or let Codex pick it when your task matches.

### Other agents

Any agent that supports the `SKILL.md` standard can load the folder as it is. Clone or unzip it into that agent's skills folder.

### Claude.ai and Claude desktop

1. Download [dimeyes.zip](https://github.com/dimitriconejo/dimeyes/releases/latest/download/dimeyes.zip) from the latest release.
2. In Claude, open **Customize → Skills**, click **+**, choose **Create skill → Upload a skill** and select the ZIP as it is, without unzipping it.

Skills on Claude.ai and Claude desktop need code execution turned on.

## Make it govern your design work

Once installed, Dimeyes says it governs every design decision and verdict. An agent still decides when to load a skill, and the instructions it reads in every session load above any skill, so add these two lines there (`CLAUDE.md`, `AGENTS.md` or your agent's equivalent) and remove any line there that names another design skill as the main guide:

```markdown
- Dimeyes governs every design, redesign, review, correction and design verdict: load it before touching a design, in every session and every sub-agent that designs or judges one. Other design skills serve only technical checks it doesn't cover.
- When you coordinate other agents on design work, brief each one as Dimeyes says (Many pieces and other agents) and never lay out, grade, decide or sign a design yourself or with a script.
```

## Usage

It triggers on its own when you ask for a review, a correction or a design. You can also call it by name: `/dimeyes` in Claude Code, `$dimeyes` in Codex. It works on screenshots, mockups, Figma files, websites, UI code, templates and graphic pieces.

```text
Review this checkout screen.                      (attach a screenshot)
/dimeyes audit https://example.com
Pásale el ojo a este post de Instagram.           (attach the image)
Polish the spacing in components/PricingCard.tsx.
Radius 12 or 8 here?
Design the onboarding screen for this brand.
Diseña como yo una pantalla de ajustes.
```

A narrow question about one value or one component gets a short answer, under about 100 words: the answer, the reason and the exception if there is one. A whole screen, page or piece gets the full review.

If other design skills are installed, Dimeyes owns the process, the order, the verdict and the output format, and consults them only for technical checks it doesn't cover, such as accessibility specifics, performance or motion code.

## What you get back

It answers in the language you write in, in the first person and in his voice: direct, short sentences and concrete values. Hard on the design, never on the person.

**Verdict.** One of three, in the language of your request, with one sentence on what makes or breaks the harmony: *I'd sign it*, *I'd sign it with changes* or *I wouldn't sign it*. *I'd sign it* means he would publish that exact render today; when in doubt, the harsher grade. An independent reader gives the verdict when one is available; otherwise the answer says the verdict is the author's. On a screen or a page (never on a graphic piece) the verdict follows what the eye sees: when the corrected version isn't visibly different at real size and nothing about use is wrong, it is *I'd sign it*, with the fixes listed as Details. A problem of use (a small touch target, a missing state) keeps its grade, and the verdict with it.

**Depth.** *Keep*, *Fix as asked*, *Polish*, *Recompose* or *Redesign*, chosen from the grade of the original, with one sentence explaining the choice. A near-copy of a weak original fails, and so does a drift away from its style. Dimeyes looks at what the audience should see, understand or do, recognises what gives the piece its character, and changes what prevents that reading. Several elements may need to move together. For a catalogue template with a weak premise, it compares compositions using the real content and keeps the original visual language through the rebuild. A new visual direction belongs to a brief that asks for one. It delivers the stronger composition in editable layers when available.

**Diagnosis.** Three to six points ordered by impact, not by list position. What repeats is grouped into one finding.

**Corrections.** A table with `# · Severity · Where · What's wrong · Correction`, from critical to detail, with exact values from the design's own system. In a project it is grouped by layer (tokens, components, then each screen), from critical to detail inside each:

| Severity | What it covers |
|---|---|
| Critical | Breaks hierarchy, legibility or use: colour chaos, no structure, illegible text, controls that can't be tapped, a task that can't be completed |
| Important | Inconsistency, compression, broken rhythm, superfluous elements, missing states |
| Detail | Pixels, radii, alignments, microcopy |

**Keep.** What works and shouldn't be touched, three points at most.

**Rethink.** On a screen or a flow, one better structure offered beside the polish (what changes, why it serves the task better, what it costs), only when it leaves less on screen and gets to the content sooner. Otherwise, one line saying the structure holds. It is never applied to your files until you pick it.

**Corrected version.** Only when asked, or in correct mode. When the delivered version is a redo, the corrections table lists its decisions instead of pixel nudges.

Audit mode replaces the corrections with an **evaluation by dimension** (colour, hierarchy and focus, space and composition, coherence and consistency, legibility, interaction and UX, detail and scale), each rated Good, Needs work or Poor with the evidence behind it, followed by **what should improve**. No code and no corrected version.

Anything it corrects or designs is judged on the render before delivery, at the size of use and beside the original: graphic pieces pass fifteen gates (better and the same family, protagonist, reading order, type, space, centring, rows, line breaks, edges, images and gradients, devices, signature, formats, robustness, scope) and interfaces pass eleven (reading order, space, alignment, consistency, type, colour, use, details, ownership, findings, grade), which a review also sweeps before writing.

## Benchmark

The latest benchmark measures **Dimeyes v1.6.6** (2 December 2026). Each of the 23 cases ran with the skill in a clean session, for 146 checks. The run without the skill was not repeated: it is the v1.4 run of 18 November 2026, on the same model, cases and checks, with nothing changed on its side.

| Run | Checks passed | Score |
|---|---|---|
| With Dimeyes v1.6.6 | 140 / 146 | 95.9 % |
| With Dimeyes v1.6.5 | 139 / 146 | 95.2 % |
| With Dimeyes v1.6.4 | 134 / 146 | 91.8 % |
| With Dimeyes v1.4 | 139 / 146 | 95.2 % |
| Without the skill (v1.4 run) | 110 / 146 | 75.3 % |

- **The 14 cases of the 1.0 benchmark:** 80 / 85 with Dimeyes (94.1 %; 92.9 % on v1.6.5, 90.6 % on v1.6.4, 95.3 % on v1.4, 94.1 % on v1.3, 92.9 % on v1.0) and 64 / 85 without (75.3 %).
- **The nine cases added in 1.3:** two near-finished product screens, two live parish and diocese sites, a project whose screens share tokens and components, a dialog, a settings screen that repeats a list, and two catalogue templates: 60 / 61 with Dimeyes (98.4 %, as on v1.6.5; 93.4 % on v1.6.4, 95.1 % on v1.4, 93.4 % on v1.3) and 46 / 61 without (75.4 %).
- **Cost per use**, from the run transcripts: 340k effective input tokens, 17 turns, 6.7 images and 7.2 minutes on average, against 477k, 23, 10.5 and 8.6 on v1.6.5 and 545k, 25, 7.5 and 11.0 on v1.4. Designing and correcting fell from 952k to 461k; a narrow question takes 78k and 20 seconds.
- **What 1.6.6 fixed:** the off-scale values left in the code of three designs and of the shared components, and the flat bottom bar a finance critique didn't flag. The six checks it misses: a near-finished screen graded *with changes* (the evaluation copy cuts the sentence on wording that settles it), the radius answer without its optical exception (the copy cuts the narrow-question line that asks for it), a dashboard critique that opens with colour (two checks, first time in any run), a pill button not called a break of the system, and one switch whose 44 hit area isn't its label.

The cases and checks are the same as for v1.3, fixed before its runs. Each run was graded blind by two independent graders. They agreed on 145 of the 146 checks, and a third grader settled the other one. The evaluation copy omitted the relevant sections of the calibration log, including Dimitri’s thirteenth check, the narrow-question line and the 1.6.5 sentence on wording, written after test cases. Its voice reference still contained his critiques of the account settings, pricing and finance screens, so the skill had seen examples from those cases. Effective input counts fresh tokens, cache writes at 1.25 and cache reads at 0.1, as they are billed. The run sessions could not start another agent, so on the correct and design cases the verdict of step 7 was the author's own check, not an independent reader's. Runs vary from one session to the next (the baseline moved by 6 checks between the v1.3 and v1.4 runs with nothing changed on its side), so a difference of a few checks between versions is within that range. The test cases are kept in a separate private repository so the skill stays lean.

Judged by Dimitri himself, blind. On catalogue templates, the change 1.4 brings and no benchmark case covers: in the last of three A/B rounds on 52 catalogue templates he picked the build 1.4 grew from 12 times, 1.3 4 times, a tie once and neither 3 times (6 to 3 on the twelve templates never tested). On interfaces, for 1.3: he accepted 42 of 45 corrections change by change, and in three A/B rounds on 18 screens he picked the 1.3 rules 11 times, the build before them 4, and neither 3.

## Repository structure

```text
dimeyes/
├── SKILL.md                  The method, modes, depth, verdict, response format and the principles that travel to any style
├── references/
│   ├── graphic.md            His graphic hand: composition, space, type, images, signature, formats, templates, the gates
│   ├── interface.md          Interfaces and projects: correcting at the source, the rethink, grading by sight, the gates
│   ├── eye.md                The harmony test and the checks by dimension, severity calibration
│   ├── voice.md              His real critiques, a complete example, the Spanish labels
│   ├── calibration.md        Evidence log: his tests, picks and words, by date (searched, never read whole)
│   ├── system.md             How he builds: tokens, layout recipes, component specs, screen patterns
│   ├── profile.md            His signature, with evidence
│   ├── layouts.md            Measured layouts of his sites
│   └── referents.md          Measured editorial and catalogue landing pages
├── scripts/
│   ├── measure.js            Measures a rendered layout in the browser
│   ├── measure-graphic.js    Measures a graphic piece's spacing, rhythm and safe area
│   ├── measure-graphic.py    Runs it in headless Chrome at the canvas size
│   ├── measure-ink-field.py  Clearances and centring from visible ink rectangles
│   └── check-scale.py        Spacing values off the design's base or his scale, in CSS and HTML
└── assets/
    ├── tokens.css            His tokens in CSS
    └── tailwind-preset.js    His tokens as a Tailwind preset
```

Read `graphic.md` for any graphic piece, and `eye.md` with `interface.md` for interfaces; `voice.md` before the first critique. The calibration notes record what Dimitri approved, what he asked to change and the reasons he gave. Use `system.md`, `profile.md`, `layouts.md`, `referents.md` and the token assets for Dimitri's own style.

## Updating

skills CLI:

```bash
npx skills update dimeyes
```

Claude Code or Codex, if you cloned or linked the repository:

```bash
git -C ~/.claude/skills/dimeyes pull
git -C ~/.agents/skills/dimeyes pull
```

Claude.ai and Claude desktop: download the latest [dimeyes.zip](https://github.com/dimitriconejo/dimeyes/releases/latest/download/dimeyes.zip) and upload it again in place of the previous version.

## License

[MIT](LICENSE) © 2026 Dimitri Conejo Sanz · [dimitriconejo.com](https://www.dimitriconejo.com) · [hello@dimitriconejo.com](mailto:hello@dimitriconejo.com)

## Changelog

- **1.6.6** (2 December 2026) — Lighter and more exact. A new `scripts/check-scale.py` lists, in one call, every spacing value in CSS or HTML that is off the design's base or his scale; an interface built in code is checked with it before delivery, and it centres with layout, never with a computed offset. "Like him" reads `system.md` by its sections, and `profile.md`, `layouts.md` and `referents.md` are only searched for a value. An interface redesign compares its arrangements and the polish as first views at phone width and builds only the one it keeps. A design plans on one build, one fix round and the final look; a long page is looked at whole at phone width and by its first view at desktop. The interface gates add a bottom bar or sticky header that reads as a layer above the content, and the concentric-radius rule names his exception in his words. Benchmark: 140 of 146 checks (95.9 %), the highest yet, at 29 % fewer tokens per use than 1.6.5 and half on designs and corrections.
- **1.6.5** (2 December 2026) — The 1.6.4 benchmark showed where the 1.6 rewrite lost his eye on interfaces; this release puts it back without making the skill heavier. On an interface, *I'd sign it* again covers a screen whose corrections are all nudges of a few pixels that don't change what is seen first, as he chose in his thirteenth check; graphic pieces keep the strict bar. Interfaces get eleven gates (reading order, space, alignment, consistency, type, colour, use, details, ownership, findings, grade), passed by every delivered design and swept by every review: a value on the design's own base is not a fault, every padding, margin, gap and height in code is checked against the scale, every control has a 44 hit area in every state, nothing of his style goes into someone else's interface, and every correction gives one exact value. An icon that marks practical data (date, time, place, price) is fixed, not removed. Lighter in use: a narrow question reads only the section that holds its rule, with no render and no final check; a review describes its rethink in a few lines instead of rendering a screen; the list of sections read stays out of the reply. Benchmark: 139 of 146 checks (95.2 %), against 134 on 1.6.4 and 139 on 1.4.
- **1.6.4** (27 November 2026) — Same eye, less spend. A designer looks where it decides: every format and candidate rendered in one call and seen first at phone width side by side, 100 % crops only of what it checks, each whole render once when the piece is finished, distances read from a tool that measures the render's ink instead of repeated zooms, independent reads and renders sent together, short notes. The reader gets a prepared pack (both versions at phone width in one image per format, plus the whole renders) and writes a short report. When someone else arranges the reading, the designer delivers and stops; a fix round goes to a fresh designer with the notes and the findings; designers and readers carry only the tools they need. On a catalogue template redesigned in three formats, the designer took 18 minutes instead of 25 with about half the context reads, the blind reader signed it at the first reading, and the run spent about a quarter less. On a second one the designer started and waited on its own reader and spent as much as before, which this release rules out. No rule about how he designs or judges changed.
- **1.6.3** (27 November 2026) — A fix that only answers small adjustments the reader named (a gap, an alignment, a size, a line break, the place of the mark) no longer waits for a final reading: the author checks each named point on the new render and the reader's verdict stands. A change of composition, crop, grouping or style still gets the final reading.
- **1.6.2** (27 November 2026) — The composition leads and the image adapts to it. A redesign no longer shrinks, insets or reshapes a frame, or rebuilds a layout, to show a detail of the photo (hands, a bracelet); it decides the structure for the beauty and hierarchy of the whole, then fills each frame with the photo and moves it so the main subject reads whole. A photo that bleeds keeps bleeding. In a template the photo is sample content the user replaces and reframes. Checked on three catalogue templates by a clean designer and a blind reader: a strong original was polished without bending its layout to the photo, and two weak originals that Dimitri had called «cutre» and «cero creativo» were recomposed in their own style rather than copied.
- **1.6.1** (27 November 2026) — Dimeyes governs every design once installed, named or not: only the person's own words, as they said them, override it; it outranks other design guidance, a coordinator's brief, recipes, scripts, scores, validators and deadlines, and keeps a client's identity and the product's real constraints as inputs. Agents show they read it whole by writing its section titles. A coordinator gives each designer and the independent reader a fixed brief, sends a piece back only with a reader's findings or a failed production check, never lays out, decides or signs a design, and stops at named signs of bypass (code that lays out many pieces, contact sheets, scripts or scores that judge). The description names batches, scripts and coordinated agents and is back under 1,024 characters; the README shows the two lines for an agent's instructions. In a dry run, a coordinator given a request for 90 templates in one hour followed the brief, read the skill whole, set aside the conflicting rules and told the owner what the method could deliver in that time.
- **1.6** (27 November 2026) — From Dimitri's 271 comments on about 300 catalogue templates redesigned in three formats, and from how those rounds were produced. SKILL.md is cut from 64 KB to a method an agent can read whole, opening with eight steps: look at the render, grade the original as hard as he would, write what keeps it recognisable and every defect, choose the depth from what breaks, compose, finish to the pixel, let a reader who didn't make it judge the renders beside the original, deliver. A new composition must beat a polish of the original's own; a near-copy (a named defect still showing) and a drift away from the piece's style are named failures; a concrete request changes only that; *I'd sign it* means publish this exact render; measurement locates and the eye judges; a batch never shrinks the method. New `references/graphic.md` holds his graphic hand and fifteen gates: equal space around an element between two neighbours, close inside and far between groups, the image yields first when space is short, type by role, smooth gradients, concentric curves, a signature aligned with the last line it faces and the same size in every format, each format composed on its own, templates that work with other texts. His spacing scale applies to the distances set in his products. Interface rules move to `references/interface.md`. In his blind check on four unseen templates, each redesigned by a clean session with 1.5.1 and with 1.6, the two tied 2–2, and he would publish all four of his picks as they are.
- **1.5.1** (19 November 2026) — Design examples are identified by what they illustrate. The preset, CSS values and catalogue decisions are preserved. The published benchmark covers v1.4.
- **1.5** (19 November 2026) — Dimeyes can recompose a dense template while preserving the typography, imagery and rhythm that give the original its character. It checks how headings, rows and branding align at reading size. Dimitri approved the five-step Benediction template after comparing it with the original, specifically for its style, clearer steps and the way the service time balances the parish logo. The published benchmark remains v1.4.
- **1.4** (18 November 2026): catalogue templates, from Dimitri's blind rounds on 52 catalogue templates. Lines and frames are judged by their job: an outline that draws the image's shape, a frame with ornaments, the rule a quote stands on or a rule that gives the layout its symmetry stays and gets a clean execution, while a divider between parts the space already separates, an outline around text or the second line of a double frame goes. Stripping a piece's frames and reflowing the rest is no longer a correction: it leaves it bland. The space a correction frees goes first to what matters: when its field has room, the title, the hero figure or the photo ends bigger than in the original. Voids are measured, not eyeballed: in every panel, card or column the space above and below the group is compared, and a void the original already had gets fixed too. The logo slot aligns with the block it faces and uses free space outside the box before anything is squeezed; a line that completes the title joins its group; wide display faces get tighter tracking. In his last blind round the build this release grew from beat 1.3 by 12 to 4, with 1 tie and 3 neither, and by 6 to 3 on the twelve templates never tested.
- **1.3** (17 November 2026): interfaces, from Dimitri's checks on a product he designed and on public websites. In an app or a site whose screens share tokens and components, it corrects at the source, in order: tokens, shared components, each screen, then every screen a fix reaches, with the corrections grouped by layer and no one-screen patches. A repeat that does another job stays (a field's label, a marker in a corner), every control still reads as what it is, and a full view never gets more on its text lines. Beside the polish it questions the structure: one rethink per screen or flow, only when it leaves less on screen and gets to the content sooner, never applied until you pick it. A screen is graded by what the eye sees: when the corrected version isn't visibly different at real size, the fixes are Details and the verdict is *I'd sign it*, unless a problem of use keeps a higher grade. Graphic pieces are judged and corrected as in 1.2.1. Change by change he accepted 42 of 45 corrections, one more with a nuance. In his blind picks the internal builds behind this release won 4 to 2 on the rethink round (1 of 5 rethinks picked), 2 to 1 with none on 3 on fresh screens, and 5 to 1 once screens were graded by sight, all three near-bar screens included.
- **1.2.1** (16 November 2026): the skill reads in English again. Every quote of Dimitri's carries its English rendering, with his original Spanish kept word for word in parentheses, and the example answers are in English. The trigger phrases and the Spanish answer labels stay Spanish on purpose. No rule changed.
- **1.2** (16 November 2026): the correction core, rewritten from nine blind checks against 1.0.2. Dimeyes now respects the piece and makes it work. The voice stays: the structure, the hook, the colour pair, the typefaces (including the face that carries the voice), the concept graphics and every line of content. The execution is fixed without timidity: noise and effects, one clear hierarchy, spacing to the pixel, composition, axes, safe area and logo. Counting typefaces and styles only finds a sprawl, and the numbers measured on the posts he loves describe his taste; they are never imposed on someone else's piece. A calm badge can carry the offer and a starburst cannot; the data the reader acts on reads big; a post is not a flyer, so what overloads it moves to the caption. The polish is the default delivery, and a recomposition comes only when the structure fails. New `scripts/measure-graphic.py` measures a graphic piece's spacing on the render: gaps between letter bodies, rhythm, axes, safe area and logo. In his blind picks the rewritten core won its three checks against 1.0.2, 25 to 18, and of the 25 pieces it won he would sign 14 as they are.
- **1.1** (15 November 2026): from Dimitri's depth test on twelve catalogue templates. It decides how deep to go by comparing a polish with a recomposition. It follows his redo process. His polish removes noise even when it is the template's signature. New rules: two typefaces at most and few text styles, the title's leading and line count, dark scrims, the photo's protagonism and life. Noise is told apart from graphics that say something. The content list is a contract, and the call to action and the piece's hook keep their force. No leftover voids. Safe areas and the logo slot apply to any social post. In Dimitri's own blind check on twelve unseen pieces it won 4, lost 6 and tied 2 against 1.0.2. Judges given only his words had predicted 23 to 1. So a redo must now be clearly more elegant and keep the piece's hook, close calls are shown as alternatives, and spacing inside text blocks has a minimum.
- **1.0.2** (13 November 2026): labels and verdicts follow the language of the answer; the skill is named Dimeyes in prose.
- **1.0.1** (13 November 2026): public release: README, license, release ZIP. Skill behaviour unchanged.
- **1.0** (13 November 2026): first version, built from Dimitri's sites, boards, two calibration tests and seven rounds of corrections with an independent judge.
