#!/usr/bin/env python3
"""List the spacing values in code that are off the design's base or off Dimitri's scale.

    python3 check-scale.py page.html css/components.css src/Card.tsx [--base 4 | --his]

Checks padding, margin, gap, inset, top/right/bottom/left and spacing custom properties
(--space-*, --gap-*, --pad-*…), in .css files and in the <style> blocks and style="" of HTML, Vue and Svelte;
in .jsx .tsx .js .ts .vue .svelte also style objects (padding: 14, marginTop: '6px'; a number without a unit is px;
top/right/bottom/left/inset only inside style={{…}}, sx={{…}}, :style="…" or StyleSheet.create, so scroll and
animation offsets are left alone) and CSS-in-JS template literals; and Tailwind arbitrary values in any file (p-[14px], gap-[9px], mt-[1.5rem],
space-y-[..], inset-[..], top-[..]…). Tailwind's numeric classes (p-3.5) are not checked: their px depend on the
project's preset.
--base N (default 4): a value passes when it is a multiple of N or on his scale.
--his: a value passes only on his scale (his own products and designs "like him").
Prints one line per declaration with an off value, then a count; nothing to fix prints 0.
A negative offset that centres something is listed too: centre it with layout instead.
Exit code: 0 nothing off, 1 values listed, 2 a file could not be read.
"""

import argparse
import re
import sys

HIS = {2, 4, 6, 8, 10, 12, 16, 20, 24, 32, 36, 40, 48, 56, 64, 72, 80, 96, 112, 128, 144, 160}
PROP = re.compile(r'^(padding|margin|inset|gap|row-gap|column-gap|top|right|bottom|left)(-[a-z-]+)?$'
                  r'|^--[a-z0-9-]*(space|gap|pad|margin|gutter|inset)[a-z0-9-]*$')
DECL = re.compile(r'(--[\w-]+|[a-zA-Z-]+)\s*:\s*([^;{}"]+)')
NUM = re.compile(r'(-?\d*\.?\d+)(px|rem)\b')
SCRIPT = ('.jsx', '.tsx', '.js', '.ts', '.vue', '.svelte')
# A key in a JS style object and its value: a number (px), or a quoted string.
STYLE_CTX = re.compile(r'(?:style|sx)=\{\{.*?\}\}|:style="[^"]*"|StyleSheet\.create\(.*?\n\}\)', re.S)
POSITION = re.compile(r'(top|right|bottom|left|inset)\b')
JS_DECL = re.compile(r'''(?<![\w$.'"-])(['"]?)(--[\w-]+|[A-Za-z][\w-]*)\1\s*:\s*(-?\d*\.?\d+(?![\w.%])|'[^'\n]*'|"[^"\n]*")''')
TW_SPACE = r'(?:p[xytrblse]?|m[xytrblse]?|gap(?:-[xy])?|space-[xy]|inset(?:-[xy])?|top|right|bottom|left|start|end|scroll-[mp][xytrblse]?)'
TW_ARB = re.compile(r'(?<![\w-])!?-?' + TW_SPACE + r'-\[([^\]\s]+)\]')
TW_NUM = re.compile(r'(?<![\w-])!?-?' + TW_SPACE + r'-(?:\d+(?:\.\d+)?|px)(?![\w.\[-])')
CLASS = re.compile(r'''\bclass(?:Name)?\s*=\s*(?:"([^"]*)"|'([^']*)'|\{\s*[`'"]([^`'"]*)[`'"]\s*\})''')


def on_scale(v, base):
    if v == 0:
        return True
    if v in HIS or (v > 160 and v % 16 == 0):
        return True
    return base is not None and v == int(v) and int(v) % base == 0


def css_spans(text, name):
    """Yield (offset, css) for the parts of a file that hold CSS."""
    if name.endswith('.css'):
        yield 0, text
        return
    for m in re.finditer(r'<style[^>]*>(.*?)</style>', text, re.S | re.I):
        yield m.start(1), m.group(1)
    for m in re.finditer(r'style\s*=\s*"([^"]*)"', text, re.I):
        yield m.start(1), m.group(1)
    if name.endswith(SCRIPT):
        for m in re.finditer(r'`([^`]*)`', text):  # CSS-in-JS: styled.div`…`, css`…`
            yield m.start(1), m.group(1)


def off_values(values, base):
    """values: (number, unit) pairs, px or rem. Returns the off ones as text."""
    return [f'{v:g}' for v in (abs(float(n)) * (16 if unit == 'rem' else 1) for n, unit in values) if not on_scale(v, base)]


def check(text, name, base):
    found, seen = [], set()

    def line(at):
        return text.count('\n', 0, at) + 1
    for start, css in css_spans(text, name):
        for d in DECL.finditer(css):
            prop, value = d.group(1).lower(), d.group(2).strip()
            at = start + d.start()
            if not PROP.match(prop) or at in seen:
                continue
            seen.add(at)
            off = off_values(NUM.findall(value), base)
            if off:
                brace = css.rfind('{', 0, d.start())
                sel = css[css.rfind('}', 0, brace) + 1:brace].strip().split('\n')[-1][:40] if brace >= 0 else ''
                found.append((at, line(at), sel, f'{prop}: {value}', off))
    if name.endswith(SCRIPT):
        styles = [m.span() for m in STYLE_CTX.finditer(text)]
        for d in JS_DECL.finditer(text):
            prop = re.sub(r'[A-Z]', lambda m: '-' + m.group(0).lower(), d.group(2))
            at, value = d.start(2), d.group(3)
            if not PROP.match(prop) or at in seen:
                continue
            if POSITION.match(prop) and not any(a <= at < b for a, b in styles):
                continue  # { top: 437 } in scrollTo or an animation is not spacing
            seen.add(at)
            off = off_values(NUM.findall(value) if value[0] in '\'"' else [(value, 'px')], base)
            if off:
                tag = re.findall(r'<([A-Za-z][\w.]*)', text[max(0, at - 300):at])
                found.append((at, line(at), f'<{tag[-1]}>' if tag else 'style object', f'{d.group(2)}: {value}', off))
    for m in TW_ARB.finditer(text):
        off = off_values(NUM.findall(m.group(1).replace('_', ' ')), base)
        if off:
            found.append((m.start(), line(m.start()), 'class', m.group(0), off))
    return [f[1:] for f in sorted(found, key=lambda f: f[0])]  # in file order


def tailwind_numeric(text):
    """Whether a class or className attribute uses Tailwind's numeric spacing classes (p-3.5, mt-2…)."""
    return any(TW_NUM.search(next((g for g in m.groups() if g is not None), '')) for m in CLASS.finditer(text))


def selftest():
    css = '.a{padding:0 14px;margin:24px}\n.b{gap:9px;--space-2:8px;--space-3:13px;font-size:14px;margin-left:-67px;top:1.5rem}'
    got = [(f[1], f[3]) for f in check(css, 'x.css', 4)]
    assert got == [('.a', ['14']), ('.b', ['9']), ('.b', ['13']), ('.b', ['67'])], got
    assert check(css, 'x.css', None)[0][3] == ['14']
    assert check('<div style="padding: 52px 20px">', 'x.html', None)[0][3] == ['52']
    assert check('<div style="padding: 52px 20px">', 'x.html', 4) == []
    tsx = ('<div style={{padding: 14, marginTop: \'6px\', gap: 8, left: 0}}\n'
           '  className="p-[14px] gap-[9px] p-3.5 md:-mt-[1.5rem] px-[10px_18px]">')
    got = [(f[1], f[2], f[3]) for f in check(tsx, 'x.tsx', 4)]
    assert got == [('<div>', 'padding: 14', ['14']), ('class', 'p-[14px]', ['14']), ('class', 'gap-[9px]', ['9']),
                   ('class', 'px-[10px_18px]', ['18'])], got
    assert tailwind_numeric(tsx) and not tailwind_numeric('<div class="card p-[14px]">') and not tailwind_numeric(css)
    vue = '<div :style="{ paddingTop: \'10px\', marginBottom: \'13px\' }"></div><style scoped>.a{margin:13px}</style>'
    got = [(f[1], f[3]) for f in check(vue, 'x.vue', None)]
    assert got == [('<div>', ['13']), ('.a', ['13'])], got
    assert check('const s = styled.div`\n  padding: 6px 15px;\n`', 'x.ts', 4)[0][:2] == (2, '')
    js = ('window.scrollTo({ top: 437, behavior: "smooth" }); const tip = { top: 7, left: 3, padding: 13 };\n'
          '<motion.div animate={{ left: 3 }} style={{ top: 13 }} />')
    got = [f[2] for f in check(js, 'x.jsx', 4)]
    assert got == ['padding: 13', 'top: 13'], got  # positions count only inside a style
    print('selftest ok')


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('files', nargs='*')
    g = ap.add_mutually_exclusive_group()
    g.add_argument('--base', type=int, default=4, help='the design\'s base unit (default 4)')
    g.add_argument('--his', action='store_true', help='only values on his scale pass')
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if not a.his and a.base < 1:
        ap.error('--base must be 1 or more')
    if a.selftest:
        selftest()
        sys.exit(0)
    total, numeric = 0, False
    for f in a.files:
        try:
            with open(f, encoding='utf-8') as fh:
                text = fh.read()
        except (OSError, UnicodeDecodeError) as e:
            print(f'check-scale: cannot read {f} ({e}); check that file by hand', file=sys.stderr)
            sys.exit(2)
        numeric = numeric or tailwind_numeric(text)
        for line, sel, decl, off in check(text, f, None if a.his else a.base):
            total += 1
            print(f'{f}:{line}  {sel}  {decl}  → off: {", ".join(off)}')
    if numeric:
        print('Tailwind spacing classes such as p-3.5 are not checked: their px depend on the project\'s preset.')
    print(f'{total} off-scale declaration{"s" if total != 1 else ""}')
    sys.exit(1 if total else 0)
