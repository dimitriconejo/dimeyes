# Many pieces and other agents

Read this whole, after SKILL.md, before you brief a designer, run a workflow or work on more than one piece. SKILL.md still governs every piece: its method, verdict, stop signs and response format.

The method does not shrink with the count or the deadline: one piece at a time, looked at before and after each change, in every format it ships in, each format its own composition.

## Agents

- **Designers** are `dimeyes:designer` when your harness lists it; otherwise a general agent (with Read, Write, Edit and Bash where your harness lets you choose its tools).
- **Readers** are `dimeyes:reader` when your harness lists it; otherwise a general agent (with Read and Bash only where your harness lets you choose its tools).
- Give designers and readers only the tools the work needs (read, write, a shell): every tool an agent carries is read again on every step.
- **Model:** the strongest you have. **Effort** is set inside the shipped agent files, never by the user: the reader is pinned at xhigh, the level its quality was measured at, unless the reader A/B on his judged pieces shows max catches more; designers inherit yours. Don't raise agents to max by reflex.

## Briefing a designer

A piece is designed only by an agent that holds this skill (SKILL.md and its route) whole and works on that piece alone. Give it exactly this, plus where to save its work, and nothing else:
1. the person's request in their words, their comments on this piece with the render each was about, and, in their words only, the faults they named on other pieces (Rounds of feedback);
2. the path to this skill's folder, with: "Read SKILL.md and your route (Read what the task needs) whole yourself, open your report with one line listing them, then follow the method";
3. the editable original and its renders, with the sample mark where a customer brands it, and the approved revision that What pieces share lets it start from, if any;
4. the product's real constraints, as they stood before this work: canvases, safe areas, how the brand slot fits a mark, editable roles, an interface's tokens and shared components, the fonts and assets available, how to render.

No layout, recipe, target number, depth, example from another piece or rule written for another feature goes in the brief.

Say who arranges the reading of step 7. When you do, the designer delivers its files, renders and answer and stops: it never starts or waits on a reader itself.

At delivery the designer writes `notes.md` beside its work: the DNA, each decision with its reason, the defect list and what it fixed, the render command, the files touched and what it looked at. The reader never sees it.

## Briefing the reader

Another agent gives the verdict as in step 7. Give it this skill's path and its route, read whole: `references/reader.md` and the medium's reference (`references/graphic.md`; or `references/eye.md` and `references/interface.md`). Then give it the pack: a folder with neutral names (A, B) and nothing else in it, holding the renders of the original and the result, unlabelled, in random order, in every format, prepared so it can look at once: per format, both at phone width side by side in one image (render with `--name A,B`, then `scripts/render.py --sheet`, with `--first` for long pages), and each whole render for its 100 % look. Nothing else: no notes, rubric, score or expected answer. When the person asked for one concrete change, give that request in their words.

Its report is short: per format, what breaks in each and which one, if either, he would publish today. Only pieces it signs reach the person or ship as finished; the rest go back once with its findings, then get a final reading (skipped when the findings were only small adjustments, as in step 7), and if still not signed are shown with their grade and what remains.

## Rounds and caps

- **One reader per piece and reading**, never two in parallel; one fix round; one final reading. Then the piece goes to the person with its grade and what remains. No second or third rounds without the person.
- **The fix round** goes to a fresh designer with the delivered files, `notes.md`, the reader's findings in its words (a file, by path) and its route, not to a long context kept open. Continue the same designer instead only when its context is small and was never compacted.
- **The final reading** continues the same reader (SendMessage or your harness's equivalent) with a re-shuffled pack of the original and the new render. Where an agent can't be continued, a fresh blind reader gets the pack; it sees the earlier findings only after its own publish line. Skip the final reading when the findings were only small adjustments (step 7).
- A reader's return with no publish line leaves the piece unsigned; run the reader once more.

## What pieces share

Only the product's real constraints (above) and, in a coordinated series, its grid, margins, type and signature (a catalogue is not a series: `graphic.md` §11). On an interface, the tokens and shared components are one piece, corrected first (`interface.md` §4). Never compose several pieces with one layout function, recipe table, shared position template or set of constants; never sort pieces into types to share a solution; never copy a composition value from one piece to another. When another template's original has this original's layout and the person approved its revision, you may start from that revision as a hypothesis and judge every value on this piece's renders; two templates must not read as one.

## Checks

Checks the product needs (content kept, editable roles, safe areas, the customer's mark fits the slot wherever the design puts it) run after the design and guard production. A check never decides the design: no "must differ from the original", no "same coordinates", no "same element list" unless the person's own words bind it.

## Records

Per piece and format, written after looking: what was viewed, what broke, the verdict and who gave it. A record a loop generates (a template, a hash comparison, a passing check) is not one, and without it never say or imply that a piece followed Dimeyes. If the method can't run on every piece in the time there is, do fewer and say so.

Keep a project records file (the pieces, their verdicts, the person's named faults, the approved versions) so a fresh session can resume.

## The coordinator's economy

- Designers write their full answer and records to files and return at most about 1 KB: the verdict per format, the paths, what remains.
- Findings travel by path: the reader writes nothing, so the coordinator saves its report word for word as a findings file beside the piece and passes that path.
- The coordinator does not open renders: it gives the person their paths.
- One wait per piece, no polling.

## Stop signs

The stop signs in SKILL.md (Many pieces and other agents) hold for every coordinator: read them there.
