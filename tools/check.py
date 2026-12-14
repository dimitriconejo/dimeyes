#!/usr/bin/env python3
"""Release checks for Dimeyes. Stdlib only, Python 3.8+, Windows, macOS and Linux.

    python tools/check.py        (Windows: py -3 tools/check.py)

Prints PASS, FAIL or SKIP per check and exits 1 when any check fails.
Script self-tests that need Chrome, Chromium or Edge are skipped when none is installed.
"""
import io
import json
import os
import re
import subprocess
import sys
import tarfile

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Dev files .gitattributes keeps out of the release ZIP (the ZIP is the skill only).
DEV_PATHS = ('.claude-plugin', '.github', 'tools', 'CHANGELOG.md', 'CONTRIBUTING.md',
             '.gitignore', '.gitattributes', 'assets/calibration')
counts = {'PASS': 0, 'FAIL': 0, 'SKIP': 0}


def out(status, name, detail=''):
    counts[status] += 1
    print('%-4s  %s%s' % (status, name, ': ' + detail if detail else ''))


def rel(path):
    return os.path.join(ROOT, *path.split('/'))


def read(path):
    with open(rel(path), encoding='utf-8') as f:
        return f.read()


def listdir(folder, ext='.md'):
    if not os.path.isdir(rel(folder)):
        return []
    return [folder + '/' + f for f in sorted(os.listdir(rel(folder))) if f.endswith(ext)]


def skill_text():
    return ['SKILL.md'] + listdir('references')


def agents():
    return listdir('.claude-plugin/agents')


def line_of(text, pos):
    return text.count('\n', 0, pos) + 1


def frontmatter(path):
    """The simple YAML subset a SKILL.md or agent file uses: key: value, quoted values, indented continuations."""
    with open(rel(path), encoding='utf-8', newline='') as f:
        text = f.read()
    if '\r' in text:
        raise ValueError('CRLF line endings')
    if not text.startswith('---\n'):
        raise ValueError('does not start with a --- line')
    end = text.find('\n---\n', 3)
    if end < 0:
        raise ValueError('frontmatter is not closed by a --- line')
    data, key = {}, None
    for line in text[4:end + 1].splitlines():
        if not line.strip() or line.startswith('#'):
            continue
        if line[0] in ' \t':
            if key is None:
                raise ValueError('indented line before any key')
            data[key] = (data[key] + ' ' + line.strip()).strip()
            continue
        m = re.match(r'([A-Za-z][\w-]*):(?:\s+(.*))?$', line)
        if not m:
            raise ValueError('not a "key: value" line: ' + line[:60])
        key, val = m.group(1), (m.group(2) or '').strip()
        if key in data:
            raise ValueError('duplicate key ' + key)
        if val[:1] in ('"', "'"):
            if len(val) < 2 or val[-1] != val[0]:
                raise ValueError(key + ': unclosed quote')
            val = val[1:-1]
        elif val in ('|', '>', '|-', '>-'):
            val = ''
        elif (val and val[0] in '[{&*!%@`|>') or ': ' in val or ' #' in val:
            raise ValueError(key + ': quote this value, YAML would misread it')
        data[key] = val
    return data


def check_frontmatter():
    for path in ['SKILL.md'] + agents():
        try:
            fm = frontmatter(path)
        except ValueError as e:
            out('FAIL', path + ' frontmatter', str(e))
            continue
        name = 'dimeyes' if path == 'SKILL.md' else os.path.basename(path)[:-3]
        problems = [k + ' missing' for k in ('name', 'description') if not fm.get(k)]
        if fm.get('name') and fm['name'] != name:
            problems.append('name is not ' + name)
        detail = ''
        if path == 'SKILL.md':
            desc = fm.get('description', '')
            detail = 'description %d/1024 characters' % len(desc)
            if len(desc) > 1024:
                problems.append(detail)
            if 'version' in fm:
                problems.append('no version here: .claude-plugin/plugin.json owns it')
        out('FAIL' if problems else 'PASS', path + ' frontmatter', '; '.join(problems) or detail)


def check_one_skill():
    found = []
    for folder, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in ('.git', 'node_modules')]
        found += [os.path.relpath(os.path.join(folder, f), ROOT).replace(os.sep, '/')
                  for f in files if f.lower() == 'skill.md']
    out('PASS' if found == ['SKILL.md'] else 'FAIL', 'exactly one SKILL.md', ', '.join(sorted(found)) or 'none')


def check_manifests():
    plugin = json.loads(read('.claude-plugin/plugin.json'))
    market = json.loads(read('.claude-plugin/marketplace.json'))
    problems = [p + ' listed in plugin.json is missing' for p in plugin.get('agents', [])
                if not os.path.isfile(rel(p[2:] if p.startswith('./') else p))]
    problems += ['marketplace entry %s has a version (plugin.json owns it)' % e.get('name')
                 for e in market.get('plugins', []) if 'version' in e]
    out('FAIL' if problems else 'PASS', 'plugin manifests', '; '.join(problems))

    version = plugin.get('version')
    # Top section: "## X.Y.Z (date)", its body up to the next "## ". No "v": release.yml's awk matches X.Y.Z only.
    m = re.search(r'(?ms)^##[ \t]+(\S+)([^\n]*)\n(.*?)(?=^## |\Z)', read('CHANGELOG.md'))
    top = m.group(1) if m else None
    problems = [] if version == top else ['plugin.json %s, CHANGELOG.md top %s' % (version, top)]
    # release.yml passes DIMEYES_TAG (a workflow_dispatch run has a branch in GITHUB_REF).
    ref = os.environ.get('GITHUB_REF', '')
    tag = os.environ.get('DIMEYES_TAG') or (ref[len('refs/tags/'):] if ref.startswith('refs/tags/') else '')
    if tag:
        if (tag[1:] if tag.startswith('v') else tag) != version:
            problems.append('tag %s, plugin.json %s' % (tag, version))
        if m and ('unreleased' in m.group(2).lower() or not m.group(3).strip()):
            problems.append('CHANGELOG.md %s is marked unreleased or has no notes' % top)
    out('FAIL' if problems else 'PASS', 'versions agree', '; '.join(problems) or str(version))


SECTION_REF = re.compile(r'([\w-]+\.md)`?\s*§\s?(\d+(?:\.\d+)*)(?:\s*[–-]\s*§\s?(\d+(?:\.\d+)*))?')


def check_section_refs():
    numbers, bad, seen = {}, [], 0
    for path in skill_text() + agents() + ['README.md', 'CONTRIBUTING.md']:
        if not os.path.isfile(rel(path)):
            continue
        text = read(path)
        for m in SECTION_REF.finditer(text):
            name = m.group(1)
            target = name if name in ('SKILL.md', 'README.md') else 'references/' + name
            where = '%s:%d %s' % (path, line_of(text, m.start()), m.group(0))
            if not os.path.isfile(rel(target)):
                bad.append(where + ' (no such file)')
                continue
            if target not in numbers:
                numbers[target] = set(re.findall(r'(?m)^#{1,6}[ \t]+(\d+(?:\.\d+)*)\.?\s', read(target)))
            for n in filter(None, (m.group(2), m.group(3))):
                seen += 1
                if n not in numbers[target]:
                    bad.append('%s (no heading %s in %s)' % (where, n, name))
    out('FAIL' if bad else 'PASS', 'file.md §n references', '; '.join(bad) or '%d resolved' % seen)


PATH_REF = re.compile(r'(?<![\w.-])((?:scripts|references|assets)/[\w.\-/]*[\w-])')


def check_paths():
    missing, seen, variables = [], set(), []
    for path in skill_text() + agents() + ['README.md', 'CONTRIBUTING.md']:
        if not os.path.isfile(rel(path)):
            continue
        text = read(path)
        for m in PATH_REF.finditer(text):
            p = m.group(1)
            if p.startswith('assets/calibration'):  # private, never shipped
                continue
            seen.add(p)
            if not os.path.exists(rel(p)):
                missing.append('%s:%d %s' % (path, line_of(text, m.start()), p))
        if path in skill_text():
            variables += ['%s:%d %s' % (path, line_of(text, m.start()), m.group(0))
                          for m in re.finditer(r'\$\{?CLAUDE_\w+', text)]
    out('FAIL' if missing else 'PASS', 'scripts/, references/, assets/ paths exist',
        '; '.join(missing) or '%d paths' % len(seen))
    # Codex and Claude.ai leave ${CLAUDE_PLUGIN_ROOT} literal: only the plugin's agent files may use it.
    out('FAIL' if variables else 'PASS', 'no harness path variables in SKILL.md or references', '; '.join(variables))


def check_anchors():
    anchors = json.loads(read('tools/anchors.json'))
    for path, spec in anchors.items():
        if path.startswith('_'):
            continue
        name = 'anchors ' + path
        if not os.path.isfile(rel(path)):
            out('FAIL', name, 'file missing' + (' (new in 2.0)' if spec.get('new_file') else ''))
            continue
        text = read(path)
        heads = {' '.join(h.split()) for h in re.findall(r'(?m)^#{1,6}[ \t]+(.+?)[ \t#]*$', text)}
        flat = ' '.join(text.split())
        missing = ['heading "%s"' % h for h in spec.get('headings', []) if h not in heads]
        missing += ['"%s"' % p for p in spec.get('phrases', []) if ' '.join(p.split()) not in flat]
        out('FAIL' if missing else 'PASS', name, '; '.join(missing) or '%d headings, %d phrases' % (
            len(spec.get('headings', [])), len(spec.get('phrases', []))))
    last = (re.findall(r'(?m)^##[ \t]+(.+?)\s*$', read('references/interface.md')) or ['none'])[-1]
    ok = last == '6. The gates'
    out('PASS' if ok else 'FAIL', 'interface.md §6 The gates is the last section', '' if ok else 'last is "%s"' % last)


def git(*args):
    return subprocess.run(['git', '-C', ROOT] + list(args), capture_output=True, timeout=120)


def check_archive():
    try:
        r = git('archive', '--format=tar', '--worktree-attributes', 'HEAD')
    except (OSError, subprocess.TimeoutExpired) as e:
        out('SKIP', 'release ZIP contents', 'git did not run: %s' % e)
        return
    if r.returncode:
        out('SKIP', 'release ZIP contents', 'not a git checkout: ' + r.stderr.decode('utf-8', 'replace').strip()[:120])
        return
    names = tarfile.open(fileobj=io.BytesIO(r.stdout)).getnames()
    leaked = sorted({d for n in names for d in DEV_PATHS if n == d or n.startswith(d + '/')})
    problems = ['ships ' + d for d in leaked] + ([] if 'SKILL.md' in names else ['SKILL.md missing'])
    dirty = git('status', '--porcelain').stdout.strip()
    note = ' (archive of HEAD: uncommitted changes are not in it)' if dirty else ''
    out('FAIL' if problems else 'PASS', 'release ZIP contents',
        '; '.join(problems) + note if problems else '%d entries, no dev files%s' % (len(names), note))


def check_selftests():
    for path in listdir('scripts', '.py'):
        name = 'selftest ' + path
        try:
            r = subprocess.run([sys.executable, '-I', rel(path), '--selftest'], cwd=ROOT,
                               capture_output=True, timeout=300)
        except subprocess.TimeoutExpired:
            out('FAIL', name, 'timed out after 300 s')
            continue
        text = (r.stdout + r.stderr).decode('utf-8', 'replace').strip()
        last = text.splitlines()[-1] if text else ''
        no_browser = r.returncode == 2 and text.startswith('skipped:')
        if r.returncode == 0:
            out('PASS', name)
        elif no_browser and not os.environ.get('GITHUB_ACTIONS'):
            out('SKIP', name, last)
        else:
            # GitHub's runners have Chrome, so a "no browser" exit there means the finder missed it.
            out('FAIL', name, 'exit %d: %s' % (r.returncode, last))
            print('\n'.join('      ' + l for l in text.splitlines()[-15:]))


def main():
    for check in (check_frontmatter, check_one_skill, check_manifests, check_section_refs,
                  check_paths, check_anchors, check_archive, check_selftests):
        try:
            check()
        except Exception as e:  # one broken file must not hide the other checks
            out('FAIL', check.__name__[6:].replace('_', ' '), '%s: %s' % (type(e).__name__, e))
    print('\n%(PASS)d passed, %(FAIL)d failed, %(SKIP)d skipped' % counts)
    return 1 if counts['FAIL'] else 0


if __name__ == '__main__':
    sys.exit(main())
