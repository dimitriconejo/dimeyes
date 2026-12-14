# Dimeyes

An agent skill that reviews, audits, corrects and designs with the eye of Dimitri Conejo Sanz, a strict, pixel-level UX/UI and product designer in Madrid whose north star is harmony. Interfaces and graphic pieces, in their own language, graded as hard as he would, corrected to the exact value.

```bash
/plugin install dimeyes --marketplace dimitriconejo/dimeyes     # Claude Code
npx skills add dimitriconejo/dimeyes                             # Codex, Cursor and other agents
```

Claude.ai and Claude desktop: upload [dimeyes.zip](https://github.com/dimitriconejo/dimeyes/releases/latest/download/dimeyes.zip) (details below). Skill page: [skills.dimitriconejo.com/dimeyes](https://skills.dimitriconejo.com/dimeyes)

**2.0 in numbers** (same 146 checks as every release, graded blind): 142 / 146 with Dimeyes against 110 without it; a third faster and a quarter fewer tokens per use than 1.6.6; the blind reader judges as well as before in less than half the time. [Benchmark](#benchmark)

## What it does

Dimeyes looks at a design the way Dimitri looks at it and reviews it as hard as he would: down to the detail, without beating around the bush. Every correction comes with one exact value from the design's own system, such as "24 → 32" or "radius 12 → 8", never "a touch more".

**His eye, applied to any design.** It judges a colourful kids' app, a brutalist poster, a dashboard or a parish template in its own language: it reads the design's own system first (spacing base, type scale, palette, radii, components, tone) and corrects to that system, not to his. Consistently bad is still bad. His own visual style (his tokens, his web patterns) is kept for his products and for designs asked "like him"; a client's brand keeps its identity.

**Harmony is the north star.** *"A design is beautiful when you feel a harmony; when the eye feels a harmony."* A few repeated distances, shared axes, a coherent typographic voice, colour with clear roles, consistent components and nothing that pulls the eye without a reason. When something follows every rule and still jars, it says what pulls the eye and why.

**It respects the piece and makes it work.** It names what keeps a design recognisable (its concept, palette pair, faces, devices, images, axis) and changes what breaks the reading, at the depth the piece needs: keep, fix as asked, polish, recompose in its style, or redesign. A near-copy of a weak original fails, and so does a drift away from its style.

**It looks before it judges.** It renders the piece where people meet it (a story at phone width, a screen at its device width), measures with its own scripts, and lets a reader who didn't make the piece give the verdict on the renders, beside the original.

## Modes

| Mode | What it does | Ask in English | Spanish it also understands | Touches files? |
|---|---|---|---|---|
| **Review** | Verdict, diagnosis and corrections with exact values | "Review this", "What would you change?", "Is this OK?", `/dimeyes` | "pásale el ojo", "revísalo", "critica", "¿qué le cambiarías?", "¿está bien?", "¿lo firmarías?" | No |
| **Correct** | Reviews, applies the corrections, finishes them to the pixel and has the render judged beside the original | "Correct it", "Polish it", "Fix it" | "corrígelo", "púlelo", "arréglalo", "mejóralo", "aplícalo" | Editable files only |
| **Audit** | Objective evaluation by dimension and a prioritised list of improvements | "Just audit it", "Don't change anything", `/dimeyes audit` | "solo audita", "sin tocar nada", "qué habría que mejorar" | Never |
| **Design** | Designs or redesigns with his process, then has the render judged | "Design…", "Redesign…", "Design it the way Dimitri would", `/dimeyes design …` | "diseña", "crea", "maqueta", "rediseña", "diseña como yo" | Yes |

When the ask is ambiguous, it reviews and offers to correct. In an app or a site whose screens share tokens and components, a fix lands at the source (the token file, the shared component) and the answer names the other screens it reaches. A better structure for a screen is offered beside the polish and applied only when you pick it.

## Install

### Claude Code (plugin, recommended)

```bash
/plugin install dimeyes --marketplace dimitriconejo/dimeyes
```

Or in two steps: `/plugin marketplace add dimitriconejo/dimeyes`, then `/plugin install dimeyes@dimeyes`. The plugin adds the skill and its two lean agents: `dimeyes:reader` (the blind reader) and `dimeyes:designer` (one designer per piece when work is coordinated). It adds about 370 tokens to a session until it is used.

### skills CLI (Codex, Cursor, Claude Code and others)

```bash
npx skills add dimitriconejo/dimeyes        # add -g for every project
```

### Manual

Clone it into your agent's skills folder: `~/.claude/skills/dimeyes` for Claude Code, `~/.agents/skills/dimeyes` for Codex, or your agent's equivalent.

```bash
git clone https://github.com/dimitriconejo/dimeyes.git ~/.claude/skills/dimeyes
```

### Claude.ai and Claude desktop

1. Download [dimeyes.zip](https://github.com/dimitriconejo/dimeyes/releases/latest/download/dimeyes.zip) from the latest release.
2. In Claude, open **Customize → Skills**, click **+**, choose **Create skill → Upload a skill** and select the ZIP as it is.

Skills there need code execution turned on.

### Requirements

- Python 3.8 or later for the scripts (`python` or `py -3` on Windows). Standard library only.
- Google Chrome, Chromium or Edge to render and measure pages (`scripts/render.py`, `measure-graphic.py`). Set `CHROME` to its path if it isn't found. Without a browser, Dimeyes reviews from the files and screenshots and says the render was not checked.

### What works where

| | Claude Code plugin | skills CLI or manual | Claude.ai |
|---|---|---|---|
| The method, modes and verdicts | Yes | Yes | Yes |
| Lean reader and designer agents | Yes | General agents briefed with the same files | No sub-agents: the author does the reader's pass and says so |
| Rendering and measuring scripts | Yes | Yes | Without a browser: measures screenshots, reviews code |

## Usage

It triggers on its own when a design is reviewed, corrected or made, and you can call it by name: `/dimeyes` in Claude Code, `$dimeyes` in Codex.

```text
Review this checkout screen.                      (attach a screenshot)
/dimeyes audit https://example.com
Pásale el ojo a este post de Instagram.           (attach the image)
Polish the spacing in components/PricingCard.tsx.
Radius 12 or 8 here?
Design the onboarding screen for this brand.
Diseña como yo una pantalla de ajustes.
```

A narrow question about one value or one component gets a short answer, under about 100 words. A whole screen, page or piece gets the full review.

### Optional: make it your lead design skill

An agent decides when to load a skill. If you want Dimeyes to lead every design task and every sub-agent that designs or judges one, add these two lines to the instructions your agent reads in every session (`CLAUDE.md`, `AGENTS.md`):

```markdown
- Dimeyes governs every design, redesign, review, correction and design verdict: load it before touching a design, in every session and every sub-agent that designs or judges one. Other design skills serve only technical checks it doesn't cover.
- When you coordinate other agents on design work, brief each one as Dimeyes says (Many pieces and other agents) and never lay out, grade, decide or sign a design yourself or with a script.
```

## What you get back

It answers in the language you write in, in the first person and in his voice: direct, short sentences and concrete values. Hard on the design, never on the person.

- **Verdict:** *I'd sign it*, *I'd sign it with changes* or *I wouldn't sign it*, with one sentence on what makes or breaks the harmony. *I'd sign it* means he would publish that exact render today. On a screen, corrections that are all nudges of a few pixels don't hold back the signature; on a graphic piece they do.
- **Depth:** *Keep*, *Fix as asked*, *Polish*, *Recompose* or *Redesign*, and why.
- **Diagnosis:** three to six points ordered by impact.
- **Corrections:** `# · Severity · Where · What's wrong · Correction`, from critical to detail, each with one exact value. In a project, grouped by layer: tokens, components, then each screen.
- **Keep:** what works and must not be touched.
- **Rethink** (screens and flows): one better structure beside the polish, or one line saying the structure holds.
- **Corrected version:** in correct and design modes.
- **Final check:** what was read, what was viewed, what the last look caught, and who gave the verdict.

Audit mode replaces the corrections with an evaluation by dimension (colour, hierarchy and focus, space and composition, coherence and consistency, legibility, interaction and UX, detail and scale) and what should improve. Anything it corrects or designs passes the medium's gates on the render before delivery: fifteen for graphic pieces, eleven for interfaces.

Verdicts are the skill's reading of Dimitri's bar, not his personal endorsement of a piece.

## How 2.0 stays fast

Measured on his own sessions, the cost of earlier versions sat in the shape of the work, not in its rules. 2.0 keeps every rule and changes the flow:

- **Each task reads only its files.** `SKILL.md` is the core and a route table; a review of a screen, a correction of a template and a narrow question each read their own set, in one step.
- **A lean reader.** The blind reader reads its contract (`references/reader.md`) and the medium's reference, never the whole skill, on an agent that carries two tools.
- **Bounded rounds.** One build, one batched look, one fix round, one confirming look; one reader, one fix round and one final reading per piece, then the piece goes to you with its grade.
- **Scripts instead of guesswork.** Pages and canvases render in one call; screenshots are measured without imaging libraries; spacing in code is checked against the design's base.

## Benchmark

**Dimeyes 2.0** (14 December 2026): 23 cases, 146 checks, each case run in a clean session and graded blind by two independent graders, with a third on the checks they disagreed on (4 of 146). The 1.6.6 row is its run of 2 December 2026 and the row without the skill is the v1.4 run of 18 November 2026: same model, cases and checks.

| Run | Checks passed | Score |
|---|---|---|
| With Dimeyes 2.0 | 142 / 146 | 97.3 % |
| With Dimeyes 1.6.6 | 140 / 146 | 95.9 % |
| With Dimeyes 1.6.5 | 139 / 146 | 95.2 % |
| With Dimeyes 1.4 | 139 / 146 | 95.2 % |
| Without the skill | 110 / 146 | 75.3 % |

**Cost per use**, from the run transcripts (effective input counts fresh tokens, cache writes at 1.25 and cache reads at 0.1, as billed):

| | 1.6.6 | 2.0 |
|---|---|---|
| Effective input tokens | 340k | 256k (−25 %) |
| Output tokens | 41.1k | 28.6k (−30 %) |
| Minutes | 7.2 | 4.8 (−33 %) |
| Turns | 17.3 | 12.9 |

By kind: reviews 4.2 minutes (−36 %), catalogue templates 7.9 (−35 %), designs and corrections 6.3 (−22 %).

**The blind reader**, on 20 pieces Dimitri had judged himself (19 catalogue templates in one to three formats and one interface), with his own verdicts and named defects as the answer key: the 2.0 reader picked what he would publish as often as the 1.6.6 reader (13 of 20 each) and found as many of the defects he named (24 of 45 against 23), in 4.0 minutes per reading against 8.7, with less than half the output.

What the numbers don't cover: one run per case, and runs vary by a few checks from one session to the next (the baseline moved by 6 between two runs with nothing changed), so a difference of two checks is within that range. The run sessions could not start other agents, so on correct and design cases the verdict was the author's check, not an independent reader's. The evaluation copy omits the sections of the calibration log written after the test cases; its voice reference still holds his critiques of three of the test screens. The test cases live outside this repository.

## Repository

```text
dimeyes/
├── SKILL.md                  The core: it governs, what each task reads, the method, verdict, depth and response format
├── references/
│   ├── eye.md                Interfaces: the harmony test and the checks by dimension
│   ├── interface.md          Interfaces: correcting at the source, the rethink, grading by sight, the gates
│   ├── graphic.md            Graphic pieces: composition, space, type, images, signature, formats, templates, the gates
│   ├── voice.md              His real critiques and a complete example (reviews and audits)
│   ├── reader.md             The blind reader's contract
│   ├── coordination.md       Many pieces and other agents: briefs, caps, what pieces share, records
│   ├── system.md             His own interface style: tokens, recipes, component specs, screen patterns
│   ├── profile.md, layouts.md, referents.md   The measured evidence behind system.md (searched, never read whole)
│   └── calibration.md        Evidence log: his tests, picks and words, by date (searched, never read whole)
├── scripts/
│   ├── render.py             Renders pages and canvases; tiles, side-by-side sheets, 100 % crops, hit areas
│   ├── measure-image.py      Measures a screenshot or exported image
│   ├── measure-graphic.py    Measures a graphic piece built in HTML (with measure-graphic.js)
│   ├── measure.js            Measures a rendered web layout
│   ├── check-scale.py        Spacing off the design's base or his scale, in CSS, HTML, JSX, TSX, Vue and Svelte
│   ├── measure-ink-field.py  Clearances and centring from ink rectangles
│   └── _chrome.py            Headless Chrome helper shared by the scripts
├── assets/                   His tokens in CSS and as a Tailwind v3 preset
└── .claude-plugin/           Plugin and marketplace manifests, and the reader and designer agents
```

## Updating

- Claude Code plugin: `/plugin marketplace update dimeyes`, then `/plugin update dimeyes@dimeyes`, and restart.
- skills CLI: `npx skills update dimeyes`.
- Manual: `git -C ~/.claude/skills/dimeyes pull` (or your skills folder).
- Claude.ai: upload the latest [dimeyes.zip](https://github.com/dimitriconejo/dimeyes/releases/latest/download/dimeyes.zip) in place of the previous one.

**From 1.x to the plugin:** remove the old copy (`~/.claude/skills/dimeyes`) before installing the plugin, so only one Dimeyes loads. Signed reference pieces, if you keep any, now live in `~/.dimeyes/calibration/` (or `$DIMEYES_CALIBRATION`). See [CHANGELOG.md](https://github.com/dimitriconejo/dimeyes/blob/main/CHANGELOG.md) for what changed.

## Contributing

Bug reports with renders, script fixes and harness compatibility are welcome; the rules change only from Dimitri's own words and checks. See [CONTRIBUTING.md](https://github.com/dimitriconejo/dimeyes/blob/main/CONTRIBUTING.md).

## License

[MIT](LICENSE) © 2026 Dimitri Conejo Sanz · [dimitriconejo.com](https://www.dimitriconejo.com) · [hello@dimitriconejo.com](mailto:hello@dimitriconejo.com)
