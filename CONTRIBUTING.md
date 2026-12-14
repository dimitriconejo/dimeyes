# Contributing to Dimeyes

Dimeyes encodes one designer's eye: Dimitri Conejo Sanz's. Its rules change only from his own words or his checks (his verdicts on renders, his blind picks, his corrections). A pull request that changes what the skill sees, grades or corrects without that evidence won't be merged, however good the idea; open an issue instead, and he decides.

## Welcome

- **Scripts:** fixes, cross-platform support, clearer errors, faster runs. Everything in `scripts/` stays standard-library Python 3.8+ (or browser JavaScript), runs on Windows, macOS and Linux, and has a `--selftest`. Exit codes: 0 ok, 1 findings, 2 could not run, with a one-line reason that tells the agent what to do instead.
- **Harness compatibility:** a harness where the skill, a script or the reader agent doesn't work as the README says.
- **Bug reports with renders:** use the "Bug" issue template.
- **A verdict you disagree with:** use the "A verdict I disagree with" issue template, with the request, the render, the full output, the harness and the version. These are read as evidence; they change a rule only when Dimitri agrees.

## Editing the skill text

When a change to the text is agreed:
- Move a rule, don't rewrite it; his quotes stay his words.
- Keep every `##` and `###` heading and its number in `eye.md`, `interface.md`, `graphic.md` and `system.md`: other files cite them as `file.md` §n. Add sections at the end; never renumber.
- Keep the section names quoted outside the repo: "Many pieces and other agents", "Respect the piece, make it work", "The verdict", "Response format", "Depth", "Rounds of feedback", "His redo process", and the gates in `graphic.md` §12 and `interface.md` §6.
- Use relative paths (`scripts/…`, `references/…`) in `SKILL.md` and the references. `${CLAUDE_PLUGIN_ROOT}` belongs only in `.claude-plugin/agents/`.
- Keep exactly one `SKILL.md` in the repository.
- `tools/anchors.json` lists the load-bearing lines. If a change moves or rewords one, update it in the same change and say why.

## Checks

```bash
python tools/check.py        # Windows: py -3 tools/check.py
```

It needs only Python 3.8+ and git. It checks the frontmatter, that there is one `SKILL.md`, that every `file.md` §n and every `scripts/`, `references/` and `assets/` path resolves, the anchors in `tools/anchors.json`, that the version in `.claude-plugin/plugin.json` matches the top of `CHANGELOG.md` (and the tag in CI), that the release ZIP holds no dev files, and every script's `--selftest`. Self-tests that need Chrome, Chromium or Edge are skipped when none is installed. CI runs it on Ubuntu, Windows and macOS with Python 3.8 and 3.12.

## Releasing

1. Set the new version in `.claude-plugin/plugin.json`; plugin users only see an update when it changes.
2. Add `## X.Y.Z (date)` at the top of `CHANGELOG.md`.
3. Run `python tools/check.py`, then tag `vX.Y.Z` and push the tag. The release workflow builds `dimeyes.zip` and takes the notes from that `CHANGELOG.md` section.
