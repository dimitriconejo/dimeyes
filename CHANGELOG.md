# Changelog

## 2.0.0 (14 December 2026)

Same eye, a new architecture: a third faster per use and less than half the time per reading, at the same quality. Measured on his own sessions, the cost of Dimeyes was in the shape of the work, not in its rules: every reader re-read the whole skill on a heavy general agent, rounds and readers multiplied, and reviews spent half their time writing pixel scanners. 2.0 keeps every rule and changes how the work flows. SKILL.md is now the core plus a route table: each task reads only its files (a review of an interface reads `eye.md`, `interface.md` and `voice.md`; a correction or a design skips `voice.md`; a narrow question reads the core and one section), all in one message. The blind reader reads its own contract, `references/reader.md`, and the medium's reference whole, never SKILL.md, and ships as a lean Claude Code agent (`dimeyes:reader`: Read and Bash only, no CLAUDE.md, effort pinned), with `dimeyes:designer` beside it. Coordination moves whole to `references/coordination.md` (same section name), with hard caps: one reader per reading, one fix round, one final reading, then the piece goes to the person with its grade; agents return a short report and pass files by path. A designer works in bounded passes from fixed notes (look, grade, DNA, defects, gates, depth) and writes the answer once from them. New scripts: `render.py` renders pages and canvases in one call at 1× or 2×, long phone pages as tiles, the reader's side-by-side sheet, 100 % crops and the hit areas under 44; `measure-image.py` measures a screenshot without any imaging library. `check-scale.py` reads JSX, TSX, Vue and Svelte (style objects and Tailwind arbitrary values). Every correction prescribes an exact value; only what is measured on a screenshot keeps its "~". It installs as a Claude Code plugin from its own marketplace, as before with the skills CLI and as a ZIP for Claude.ai.

Benchmark (23 cases, 146 checks, two blind graders, a third on disputes): 142 of 146 (97.3 %), against 140 on 1.6.6 and 110 without the skill. Per use, single agent: 256k effective input tokens against 340k (−25 %), 28.6k output against 41.1k (−30 %), 4.8 minutes against 7.2 (−33 %); reviews −36 % time, catalogue templates −35 %, designs −22 %. Reader A/B on 20 pieces Dimitri judged himself: the 2.0 reader picked what he would publish as often as the 1.6.6 reader (13 of 20) and found as many of the defects he named (24 of 45 against 23), in 4.0 minutes against 8.7 and less than half the output.

### Changed behaviour

- Plugin agents: `dimeyes:reader` and `dimeyes:designer`. Without them a general agent is briefed with the same files; with no sub-agents the author does the reader's pass from `reader.md` and labels the verdict as the author's check.
- Rounds are capped: no second or third fix round without the person.
- Signed reference pieces are read from `$DIMEYES_CALIBRATION` or `~/.dimeyes/calibration/` (private, never shipped), no longer from `assets/calibration/`.
- The measuring scripts serve pages on 127.0.0.1 instead of opening them with file access, write to a temporary folder unless `--out` is given, and print UTF-8 on every platform.

## 1.6.6 (2 December 2026)

Lighter and more exact. A new `scripts/check-scale.py` lists, in one call, every spacing value in CSS or HTML that is off the design's base or his scale; an interface built in code is checked with it before delivery, and it centres with layout, never with a computed offset. "Like him" reads `system.md` by its sections, and `profile.md`, `layouts.md` and `referents.md` are only searched for a value. An interface redesign compares its arrangements and the polish as first views at phone width and builds only the one it keeps. A design plans on one build, one fix round and the final look; a long page is looked at whole at phone width and by its first view at desktop. The interface gates add a bottom bar or sticky header that reads as a layer above the content, and the concentric-radius rule names his exception in his words. Benchmark: 140 of 146 checks (95.9 %), the highest yet, at 29 % fewer tokens per use than 1.6.5 and half on designs and corrections.

## 1.6.5 (2 December 2026)

The 1.6.4 benchmark showed where the 1.6 rewrite lost his eye on interfaces; this release puts it back without making the skill heavier. On an interface, *I'd sign it* again covers a screen whose corrections are all nudges of a few pixels that don't change what is seen first, as he chose in his thirteenth check; graphic pieces keep the strict bar. Interfaces get eleven gates (reading order, space, alignment, consistency, type, colour, use, details, ownership, findings, grade), passed by every delivered design and swept by every review: a value on the design's own base is not a fault, every padding, margin, gap and height in code is checked against the scale, every control has a 44 hit area in every state, nothing of his style goes into someone else's interface, and every correction gives one exact value. An icon that marks practical data (date, time, place, price) is fixed, not removed. Lighter in use: a narrow question reads only the section that holds its rule, with no render and no final check; a review describes its rethink in a few lines instead of rendering a screen; the list of sections read stays out of the reply. Benchmark: 139 of 146 checks (95.2 %), against 134 on 1.6.4 and 139 on 1.4.

## 1.6.4 (27 November 2026)

Same eye, less spend. A designer looks where it decides: every format and candidate rendered in one call and seen first at phone width side by side, 100 % crops only of what it checks, each whole render once when the piece is finished, distances read from a tool that measures the render's ink instead of repeated zooms, independent reads and renders sent together, short notes. The reader gets a prepared pack (both versions at phone width in one image per format, plus the whole renders) and writes a short report. When someone else arranges the reading, the designer delivers and stops; a fix round goes to a fresh designer with the notes and the findings; designers and readers carry only the tools they need. On a catalogue template redesigned in three formats, the designer took 18 minutes instead of 25 with about half the context reads, the blind reader signed it at the first reading, and the run spent about a quarter less. On a second one the designer started and waited on its own reader and spent as much as before, which this release rules out. No rule about how he designs or judges changed.

## 1.6.3 (27 November 2026)

A fix that only answers small adjustments the reader named (a gap, an alignment, a size, a line break, the place of the mark) no longer waits for a final reading: the author checks each named point on the new render and the reader's verdict stands. A change of composition, crop, grouping or style still gets the final reading.

## 1.6.2 (27 November 2026)

The composition leads and the image adapts to it. A redesign no longer shrinks, insets or reshapes a frame, or rebuilds a layout, to show a detail of the photo (hands, a bracelet); it decides the structure for the beauty and hierarchy of the whole, then fills each frame with the photo and moves it so the main subject reads whole. A photo that bleeds keeps bleeding. In a template the photo is sample content the user replaces and reframes. Checked on three catalogue templates by a clean designer and a blind reader: a strong original was polished without bending its layout to the photo, and two weak originals that Dimitri had called «cutre» and «cero creativo» were recomposed in their own style rather than copied.

## 1.6.1 (27 November 2026)

Dimeyes governs every design once installed, named or not: only the person's own words, as they said them, override it; it outranks other design guidance, a coordinator's brief, recipes, scripts, scores, validators and deadlines, and keeps a client's identity and the product's real constraints as inputs. Agents show they read it whole by writing its section titles. A coordinator gives each designer and the independent reader a fixed brief, sends a piece back only with a reader's findings or a failed production check, never lays out, decides or signs a design, and stops at named signs of bypass (code that lays out many pieces, contact sheets, scripts or scores that judge). The description names batches, scripts and coordinated agents and is back under 1,024 characters; the README shows the two lines for an agent's instructions. In a dry run, a coordinator given a request for 90 templates in one hour followed the brief, read the skill whole, set aside the conflicting rules and told the owner what the method could deliver in that time.

## 1.6 (27 November 2026)

From Dimitri's 271 comments on about 300 catalogue templates redesigned in three formats, and from how those rounds were produced. SKILL.md is cut from 64 KB to a method an agent can read whole, opening with eight steps: look at the render, grade the original as hard as he would, write what keeps it recognisable and every defect, choose the depth from what breaks, compose, finish to the pixel, let a reader who didn't make it judge the renders beside the original, deliver. A new composition must beat a polish of the original's own; a near-copy (a named defect still showing) and a drift away from the piece's style are named failures; a concrete request changes only that; *I'd sign it* means publish this exact render; measurement locates and the eye judges; a batch never shrinks the method. New `references/graphic.md` holds his graphic hand and fifteen gates: equal space around an element between two neighbours, close inside and far between groups, the image yields first when space is short, type by role, smooth gradients, concentric curves, a signature aligned with the last line it faces and the same size in every format, each format composed on its own, templates that work with other texts. His spacing scale applies to the distances set in his products. Interface rules move to `references/interface.md`. In his blind check on four unseen templates, each redesigned by a clean session with 1.5.1 and with 1.6, the two tied 2–2, and he would publish all four of his picks as they are.

## 1.5.1 (19 November 2026)

Design examples are identified by what they illustrate. The preset, CSS values and catalogue decisions are preserved. The published benchmark covers v1.4.

## 1.5 (19 November 2026)

Dimeyes can recompose a dense template while preserving the typography, imagery and rhythm that give the original its character. It checks how headings, rows and branding align at reading size. Dimitri approved the five-step Benediction template after comparing it with the original, specifically for its style, clearer steps and the way the service time balances the parish logo. The published benchmark remains v1.4.

## 1.4 (18 November 2026)

catalogue templates, from Dimitri's blind rounds on 52 catalogue templates. Lines and frames are judged by their job: an outline that draws the image's shape, a frame with ornaments, the rule a quote stands on or a rule that gives the layout its symmetry stays and gets a clean execution, while a divider between parts the space already separates, an outline around text or the second line of a double frame goes. Stripping a piece's frames and reflowing the rest is no longer a correction: it leaves it bland. The space a correction frees goes first to what matters: when its field has room, the title, the hero figure or the photo ends bigger than in the original. Voids are measured, not eyeballed: in every panel, card or column the space above and below the group is compared, and a void the original already had gets fixed too. The logo slot aligns with the block it faces and uses free space outside the box before anything is squeezed; a line that completes the title joins its group; wide display faces get tighter tracking. In his last blind round the build this release grew from beat 1.3 by 12 to 4, with 1 tie and 3 neither, and by 6 to 3 on the twelve templates never tested.

## 1.3 (17 November 2026)

interfaces, from Dimitri's checks on a product he designed and on public websites. In an app or a site whose screens share tokens and components, it corrects at the source, in order: tokens, shared components, each screen, then every screen a fix reaches, with the corrections grouped by layer and no one-screen patches. A repeat that does another job stays (a field's label, a marker in a corner), every control still reads as what it is, and a full view never gets more on its text lines. Beside the polish it questions the structure: one rethink per screen or flow, only when it leaves less on screen and gets to the content sooner, never applied until you pick it. A screen is graded by what the eye sees: when the corrected version isn't visibly different at real size, the fixes are Details and the verdict is *I'd sign it*, unless a problem of use keeps a higher grade. Graphic pieces are judged and corrected as in 1.2.1. Change by change he accepted 42 of 45 corrections, one more with a nuance. In his blind picks the internal builds behind this release won 4 to 2 on the rethink round (1 of 5 rethinks picked), 2 to 1 with none on 3 on fresh screens, and 5 to 1 once screens were graded by sight, all three near-bar screens included.

## 1.2.1 (16 November 2026)

the skill reads in English again. Every quote of Dimitri's carries its English rendering, with his original Spanish kept word for word in parentheses, and the example answers are in English. The trigger phrases and the Spanish answer labels stay Spanish on purpose. No rule changed.

## 1.2 (16 November 2026)

the correction core, rewritten from nine blind checks against 1.0.2. Dimeyes now respects the piece and makes it work. The voice stays: the structure, the hook, the colour pair, the typefaces (including the face that carries the voice), the concept graphics and every line of content. The execution is fixed without timidity: noise and effects, one clear hierarchy, spacing to the pixel, composition, axes, safe area and logo. Counting typefaces and styles only finds a sprawl, and the numbers measured on the posts he loves describe his taste; they are never imposed on someone else's piece. A calm badge can carry the offer and a starburst cannot; the data the reader acts on reads big; a post is not a flyer, so what overloads it moves to the caption. The polish is the default delivery, and a recomposition comes only when the structure fails. New `scripts/measure-graphic.py` measures a graphic piece's spacing on the render: gaps between letter bodies, rhythm, axes, safe area and logo. In his blind picks the rewritten core won its three checks against 1.0.2, 25 to 18, and of the 25 pieces it won he would sign 14 as they are.

## 1.1 (15 November 2026)

from Dimitri's depth test on twelve catalogue templates. It decides how deep to go by comparing a polish with a recomposition. It follows his redo process. His polish removes noise even when it is the template's signature. New rules: two typefaces at most and few text styles, the title's leading and line count, dark scrims, the photo's protagonism and life. Noise is told apart from graphics that say something. The content list is a contract, and the call to action and the piece's hook keep their force. No leftover voids. Safe areas and the logo slot apply to any social post. In Dimitri's own blind check on twelve unseen pieces it won 4, lost 6 and tied 2 against 1.0.2. Judges given only his words had predicted 23 to 1. So a redo must now be clearly more elegant and keep the piece's hook, close calls are shown as alternatives, and spacing inside text blocks has a minimum.

## 1.0.2 (13 November 2026)

labels and verdicts follow the language of the answer; the skill is named Dimeyes in prose.

## 1.0.1 (13 November 2026)

public release: README, license, release ZIP. Skill behaviour unchanged.

## 1.0 (13 November 2026)

first version, built from Dimitri's sites, boards, two calibration tests and seven rounds of corrections with an independent judge.
