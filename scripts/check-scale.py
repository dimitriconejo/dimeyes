#!/usr/bin/env python3
"""List the spacing values in CSS or HTML that are off the design's base or off Dimitri's scale.

    python3 check-scale.py page.html css/components.css [--base 4 | --his]

Checks padding, margin, gap, inset, top/right/bottom/left and spacing custom properties
(--space-*, --gap-*, --pad-*…), in .css files and in the <style> blocks and style="" of HTML.
--base N (default 4): a value passes when it is a multiple of N or on his scale.
--his: a value passes only on his scale (his own products and designs "like him").
Prints one line per declaration with an off value, then a count; nothing to fix prints 0.
A negative offset that centres something is listed too: centre it with layout instead.
"""

import argparse
import re
import sys

HIS = {2, 4, 6, 8, 10, 12, 16, 20, 24, 32, 36, 40, 48, 56, 64, 72, 80, 96, 112, 128, 144, 160}
PROP = re.compile(r'^(padding|margin|inset|gap|row-gap|column-gap|top|right|bottom|left)(-[a-z-]+)?$'
                  r'|^--[a-z0-9-]*(space|gap|pad|margin|gutter|inset)[a-z0-9-]*$')
DECL = re.compile(r'([a-zA-Z-]+)\s*:\s*([^;{}"]+)')
NUM = re.compile(r'(-?\d*\.?\d+)(px|rem)\b')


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


def check(text, name, base):
    found = []
    for start, css in css_spans(text, name):
        for d in DECL.finditer(css):
            prop, value = d.group(1).lower(), d.group(2).strip()
            if not PROP.match(prop):
                continue
            off = []
            for n, unit in NUM.findall(value):
                v = abs(float(n)) * (16 if unit == 'rem' else 1)
                if not on_scale(v, base):
                    off.append(f'{v:g}')
            if off:
                at = start + d.start()
                brace = css.rfind('{', 0, d.start())
                sel = css[css.rfind('}', 0, brace) + 1:brace].strip().split('\n')[-1][:40] if brace >= 0 else ''
                found.append((text.count('\n', 0, at) + 1, sel, f'{prop}: {value}', off))
    return found


def selftest():
    css = '.a{padding:0 14px;margin:24px}\n.b{gap:9px;--space-2:8px;font-size:14px;margin-left:-67px;top:1.5rem}'
    got = [(f[1], f[3]) for f in check(css, 'x.css', 4)]
    assert got == [('.a', ['14']), ('.b', ['9']), ('.b', ['67'])], got
    assert check(css, 'x.css', None)[0][3] == ['14']
    assert check('<div style="padding: 52px 20px">', 'x.html', None)[0][3] == ['52']
    assert check('<div style="padding: 52px 20px">', 'x.html', 4) == []
    print('selftest ok')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('files', nargs='*')
    g = ap.add_mutually_exclusive_group()
    g.add_argument('--base', type=int, default=4, help='the design\'s base unit (default 4)')
    g.add_argument('--his', action='store_true', help='only values on his scale pass')
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest:
        selftest()
        sys.exit(0)
    total = 0
    for f in a.files:
        text = open(f, encoding='utf-8').read()
        for line, sel, decl, off in check(text, f, None if a.his else a.base):
            total += 1
            print(f'{f}:{line}  {sel}  {decl}  → off: {", ".join(off)}')
    print(f'{total} off-scale declaration{"s" if total != 1 else ""}')
