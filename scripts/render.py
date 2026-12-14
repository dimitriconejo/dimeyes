#!/usr/bin/env python3
"""Dimeyes · render HTML files or URLs to PNGs at every width or canvas size in one call, and print their paths.

    python3 render.py page.html [more.html …] --widths 390,1440 [--height 844] [--scale 1|2] [--full|--view|--tiles]
                      [--measure] [--name A,B] [--root DIR] [--out DIR]
    python3 render.py post.html [more.html …] --size 1080x1350,1080x1920 [--name A,B] [--out DIR]
    python3 render.py --sheet A-390.png B-390.png [--first [H]] [--label] [--out sheet.png]
    python3 render.py --crop x,y,w,h A-390.png [B-390.png …] [--label] [--out crop.png]

Scale: 1 for widths of 1000 or more, 2 below, unless --scale is given. Height (the viewport): 844 below 1000 wide,
900 from 1000. --full captures the whole page, --view the first viewport, --tiles the page as viewport tiles laid out
in one image per width (each tile is kept too). With none of them: the whole page, except that a page longer than
three screens below 1000 wide comes as tiles.
--size renders canvases (a post, a story): each WxH is the viewport, captured as it is, in <name>-<W>x<H>.png.
Below 768 wide the page gets touch input, so (pointer: coarse) and (hover: none) styles apply. There is no phone
zoom: a page without <meta name="viewport"> is laid out at the viewport width (the output says so).
--measure also runs measure.js at each width, writes its JSON next to the PNGs and prints a summary, hit areas under 44
included.
--sheet lays images side by side at 1:1 in one PNG; --first H keeps the top H px of each (default 1688, one phone
screen at 2x), so long pages compare by their first view. --crop x,y,w,h shows that area of each image, in image px,
at 100 %, side by side. --label writes each file's name above it.
Files go to --out (default: a new temporary folder; every path is printed), named <name>-<width>.png, where <name> is
the page's file name, or one --name per page (A,B keeps a reader's pack neutral).
A local page is served on 127.0.0.1, never opened as file://: from the top of its git work tree, so ../ paths resolve,
else from its own folder, or from --root. Files that did not load are listed.
Needs Chrome, Chromium or Edge (set CHROME to its path if it isn't found). Standard library only.
Exit code: 0 when every image was written, 2 when it couldn't render (the reason says what to do instead).
"""
import argparse, contextlib, html, io, json, os, re, shutil, sys, tempfile, urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _chrome  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MAX_PX = 16384  # Chrome's largest capture side, in device pixels
MAX_TILES = 24
PHONE_SCREEN = 1688  # one 390×844 screen at 2x, in image px
# Waits two frames and a pause, then runs to their end the animations that scrolling or a reveal set off.
SETTLE = ('new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(() => { '
          + _chrome.FINISH + '; r(); }, %d))))')
INNER_SCROLL = ('(() => { const e = [...document.querySelectorAll("body *")].filter(e => e.scrollHeight > e.clientHeight + 200'
                ' && /auto|scroll/.test(getComputedStyle(e).overflowY)).sort((a, b) => b.clientHeight - a.clientHeight)[0];'
                ' return e ? [e.tagName.toLowerCase() + (e.id ? "#" + e.id : ""), e.scrollHeight, e.clientHeight] : null; })()')


def die(msg):
    print('render: ' + msg, file=sys.stderr)
    sys.exit(2)


def page_height(b):
    return b.eval('Math.max(document.documentElement.scrollHeight, document.body ? document.body.scrollHeight : 0)')


def full(b, w, h, scale, out):
    """Scroll through once so lazy images and scroll reveals load, then capture the whole page."""
    b.eval('(async () => { for (let y = 0; y < document.documentElement.scrollHeight && y < 60 * innerHeight; y += innerHeight) {'
           ' scrollTo({ top: y, behavior: "instant" }); await new Promise(r => setTimeout(r, 120)); }'
           ' scrollTo({ top: 0, behavior: "instant" }); await %s; })()' % (SETTLE % 300))
    doc = page_height(b)
    cut = doc * scale > MAX_PX
    b.shot(out, w, MAX_PX // scale if cut else max(doc, h))
    return ', cut at %d of %d px: use --tiles' % (MAX_PX // scale, doc) if cut else ''


def sheet(b, images, out, labels=None, cols=None, clip=None):
    """Lay images out at 1:1 on a neutral ground, in rows of `cols` (default: one row), and capture them as one PNG;
    returns (path, width, height). clip (x, y, w, h), in image px, shows only that area of each (w None: to the edge)."""
    tmp = tempfile.mkdtemp(prefix='dimeyes-sheet-')
    srv = None
    try:
        figs = []
        for i, p in enumerate(images):
            name = '%d%s' % (i, os.path.splitext(p)[1].lower())
            shutil.copyfile(p, os.path.join(tmp, name))
            cap = '<figcaption>%s</figcaption>' % html.escape(labels[i]) if labels else ''
            img = '<img src="%s">' % name
            if clip:
                x, y, cw, ch = clip
                img = '<div class="clip" style="%smax-height:%dpx"><img src="%s" style="margin:-%dpx 0 0 -%dpx"></div>' % (
                    'max-width:%dpx;' % cw if cw else '', ch, name, y, x)
            figs.append('<figure>%s%s</figure>' % (cap, img))
        with open(os.path.join(tmp, 'index.html'), 'w', encoding='utf-8') as f:
            f.write('<!doctype html><meta charset="utf-8"><style>html,body{margin:0;background:#e6e6e6}'
                    'body{display:grid;grid-template-columns:repeat(%d,max-content);gap:24px;padding:24px;width:max-content;align-items:start}'
                    'figure{margin:0}img{display:block}.clip{overflow:hidden;width:max-content}'
                    'figcaption{font:600 28px/36px system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:#111;margin:0 0 8px}'
                    '</style>%s' % (cols or len(images), ''.join(figs)))
        srv, base = _chrome.serve(tmp)
        b.open(base + 'index.html', 1000, 800)
        if b.eval('[...document.images].some(i => !i.naturalWidth)'):
            raise _chrome.ChromeError('an image could not be read; pass PNG, JPEG or WebP files')
        w, h = b.eval('(r => [Math.ceil(r.width), Math.ceil(r.height)])(document.body.getBoundingClientRect())')  # not the viewport
        if w > MAX_PX or h > MAX_PX:
            raise _chrome.ChromeError('the sheet would be %d×%d px, over the %d px limit; pass --first to compare first'
                                      ' views, or fewer images' % (w, h, MAX_PX))
        b.call('Emulation.setDeviceMetricsOverride', {'width': w, 'height': min(h, 2000), 'deviceScaleFactor': 1, 'mobile': False})
        return b.shot(out, w, h), w, h
    finally:
        if srv:
            _chrome.stop(srv)
        shutil.rmtree(tmp, ignore_errors=True)


def tiles(b, w, h, out_stem):
    """Capture the page screen by screen, as a person scrolls it (laid out in one image by sheet(), afterwards)."""
    doc = page_height(b)
    n = min(-(-doc // h), MAX_TILES)
    paths, labels = [], []
    for k in range(n):
        y = b.eval('(async () => { scrollTo({ top: %d, behavior: "instant" }); await %s; return Math.round(scrollY); })()' % (k * h, SETTLE % 200))
        paths.append(b.shot('%s-tile%02d.png' % (out_stem, k + 1)))
        labels.append('y %d' % y)
    note = ', first %d screens of %d px' % (MAX_TILES, doc) if n * h < doc else ''
    return paths, labels, note


def summary(tag, m):
    t = m['targets']
    off = ', '.join('%s×%s' % (o['v'], o['n']) for o in (m.get('offBase') or [])[:6])
    out = ['  %s: page %d px tall · %d sections · base %s%s' % (tag, m['docH'], len(m['sections']), m['base'] or 'none',
                                                              ' · off base: ' + off if off else ''),
           '  %s: hit areas under 44: %d of %d controls probed%s%s' % (
               tag, t['under44Count'], t['probed'],
               ' · %d not probed (%s)' % (t['notProbed'], 'the probe stopped after 8 s' if t.get('timedOut') else
                                          'off screen or past the first 400') if t['notProbed'] else '',
               ' (%d links inside running text not counted)' % t['inTextLinks'] if t['inTextLinks'] else '')]
    for c in t['under44'][:10]:
        out.append('      %d×%d  %s  at %d,%d (box %d×%d)' % (c['hit'][0], c['hit'][1], c['el'], *c['box']))
    if t['under44Count'] > 10:
        out.append('      … %d more in the JSON' % (t['under44Count'] - 10))
    return '\n'.join(out)


def targets(a):
    """(width, height, tag) per render: the --size canvases, else the --widths."""
    if a.size:
        sizes = re.findall(r'(\d+)\s*[x×]\s*(\d+)', a.size)
        if not sizes or len(sizes) != len(a.size.split(',')) or any(not int(w) or not int(h) for w, h in sizes):
            die('--size needs canvases like 1080x1350,1080x1920')
        return [(int(w), int(h), '%sx%s' % (w, h)) for w, h in sizes]
    widths = [int(v) for v in re.findall(r'\d+', a.widths)]
    if not widths or min(widths) < 200:
        die('--widths needs widths of at least 200 px, e.g. 390,1440')
    return [(w, a.height or (844 if w < 1000 else 900), str(w)) for w in widths]


def sources(a):
    """(page, is it a URL, output name) per page."""
    names = a.name.split(',') if a.name else None
    if names and len(names) != len(a.page):
        die('--name needs one name per page: %d pages, %d names' % (len(a.page), len(names)))
    out = []
    for i, src in enumerate(a.page):
        is_url = bool(re.match(r'https?://', src, re.I))
        if not is_url and not os.path.isfile(src):
            die('no file %s; pass an HTML file or an http(s) URL' % src)
        if names:
            stem = names[i]
        elif is_url:
            u = urllib.parse.urlsplit(src)
            stem = (u.hostname or 'page') + u.path
        else:
            stem = os.path.splitext(os.path.basename(src))[0]
        out.append((src, is_url, re.sub(r'[^\w.-]+', '-', stem).strip('-.') or 'page'))
    stems = [s for _, _, s in out]
    dup = next((s for s in stems if stems.count(s) > 1), None)
    if dup:
        die('two pages would both be named %s; give each one with --name' % dup)
    return out


def render_one(b, a, url, srv, w, h, tag, base, measure_js):
    scale = a.scale or (1 if w >= 1000 else 2)
    b.open(url, w, h, scale)
    b.eval(SETTLE % 300)
    notes = []
    if w < 768 and not b.eval('!!document.querySelector("meta[name=viewport]")'):
        notes.append('note: the page has no <meta name="viewport">; a phone would show it zoomed out, not as rendered here')
    sw = b.eval('document.documentElement.scrollWidth')
    if sw > w + 1:
        notes.append('note: the page is %d px wide at %d: it scrolls sideways, or what passes %d is cut' % (sw, w, w))
    inner = b.eval(INNER_SCROLL)
    if inner:
        notes.append('note: %s scrolls inside the page (%d px of content in %d): only what it shows is captured' % tuple(inner))
    mode = 'tiles' if a.tiles else 'view' if a.view or (a.size and not a.full) else 'full'
    if mode == 'full' and not a.full and w < 1000:
        doc = page_height(b)
        if doc > 3 * h:
            mode = 'tiles'
            notes.append('note: long page (%d screens): rendered as tiles; pass --full for the strip' % -(-doc // h))
    if mode == 'tiles':
        shots = tiles(b, w, h, base)
    elif mode == 'view':
        print('%s  (%d×%d, scale %g)' % (b.shot(base + '.png'), w, h, scale))
    else:
        cut = full(b, w, h, scale, base + '.png')
        print('%s  (%d wide, whole page, scale %g%s)' % (base + '.png', w, scale, cut))
    if measure_js:
        b.eval('scrollTo({ top: 0, left: 0, behavior: "instant" })')
        m = b.eval(measure_js)
        with open(base + '.json', 'w', encoding='utf-8') as f:
            json.dump(m, f, ensure_ascii=False, indent=1)
        print(base + '.json')
        print(summary(tag, m))
    notes += b.notes(srv)
    if mode == 'tiles':  # last: laying the tiles out loads another page in the browser
        paths, labels, cut = shots
        print('%s  (%d tiles at %d×%d, scale %g%s)' % (
            sheet(b, paths, base + '-tiles.png', labels, 4 if w < 1000 else 2)[0], len(paths), w, h, scale, cut))
    for n in notes:
        print(n)


def render(a):
    tg, srcs = targets(a), sources(a)
    out_dir = a.out or tempfile.mkdtemp(prefix='dimeyes-render-')
    os.makedirs(out_dir, exist_ok=True)
    measure_js = open(os.path.join(HERE, 'measure.js'), encoding='utf-8').read() if a.measure else None
    try:
        with _chrome.Browser() as b:
            for src, is_url, stem in srcs:
                srv, url = (None, src) if is_url else _chrome.serve_file(src, a.root)
                try:
                    for w, h, tag in tg:
                        render_one(b, a, url, srv, w, h, tag, os.path.join(out_dir, '%s-%s' % (stem, tag)), measure_js)
                finally:
                    if srv:
                        _chrome.stop(srv)
    except _chrome.NoChrome as e:
        die(str(e) + '; without a browser, judge from the code and the screenshots you have, and mark values ~')
    except _chrome.ChromeError as e:
        die(str(e))


def compose(a):
    """--sheet and --crop: images side by side in one PNG."""
    images = a.sheet or a.page
    if not images:
        die('--crop needs the images after it, e.g. --crop 0,600,780,400 A-390.png B-390.png')
    missing = [p for p in images if not os.path.isfile(p)]
    if missing:
        die('no file %s' % missing[0])
    clip = None
    if a.crop:
        v = [float(x) for x in re.findall(r'-?\d+(?:\.\d+)?', a.crop)]
        if len(v) != 4 or min(v[:2]) < 0 or min(v[2:]) < 1:
            die('--crop needs x,y,w,h in image px, e.g. --crop 0,600,780,400')
        clip = tuple(int(round(x)) for x in v)
    elif a.first is not None:
        if a.first < 1:
            die('--first needs a height in px, e.g. --first 1688')
        clip = (0, 0, None, a.first)
    out = a.out or os.path.join(tempfile.mkdtemp(prefix='dimeyes-sheet-'), 'crop.png' if a.crop else 'sheet.png')
    labels = [os.path.splitext(os.path.basename(p))[0] for p in images] if a.label else None
    try:
        with _chrome.Browser() as b:
            path, w, h = sheet(b, images, out, labels, clip=clip)
    except _chrome.NoChrome as e:
        die(str(e) + '; without a browser, open the images one after the other at the same size')
    except _chrome.ChromeError as e:
        die(str(e))
    print(path)
    if h > 3 * PHONE_SCREEN and not clip:
        print('note: the sheet is %d px tall, so a viewer shrinks it; pass --first to compare first views' % h)


SELFTEST_PAGE = '''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<style>body{margin:0;font:16px/24px sans-serif} section{height:900px;padding:24px;box-sizing:border-box}
label{display:flex;align-items:center;gap:8px;min-height:48px}
.sw,.cb{display:inline-block;width:24px;height:24px;margin:0;vertical-align:middle} .big{height:44px;width:120px}
.b43{height:43px;width:120px} .co{height:32px;width:120px} @media (pointer: coarse){.co{height:48px}}
.tf{display:block;height:48px;width:200px} .far{margin-left:700px;height:24px;width:120px}</style>
<section><input type="checkbox" class="sw" id="sw" role="switch"> <span>Notificaciones ✓</span>
<p><button class="big">Guardar</button> <button class="b43">Casi</button> <button class="co">Tocar</button></p>
<p>Texto con <a href="#x">un enlace</a> dentro.</p>
<p><input type="checkbox" class="cb" id="cb"> <label for="cb" style="display:inline">Recibir avisos</label></p>
<label for="tf" style="display:block;min-height:0">Nombre</label><input id="tf" class="tf"></section>
<section><label><input type="checkbox"> Con etiqueta que la envuelve y llena la caja de toque</label>
<div style="width:900px"><button class="far">Lejos</button></div></section>'''


def png_size(path):
    with open(path, 'rb') as f:
        head = f.read(24)
    assert head[:8] == b'\x89PNG\r\n\x1a\n', path
    return int.from_bytes(head[16:20], 'big'), int.from_bytes(head[20:24], 'big')


def selftest():
    try:
        _chrome.find()
    except _chrome.ChromeError as e:
        print('skipped: ' + str(e))
        return 2
    tmp = tempfile.mkdtemp(prefix='dimeyes-render-test-')
    try:
        page, long = os.path.join(tmp, 'p.html'), os.path.join(tmp, 'long.html')
        with open(page, 'w', encoding='utf-8') as f:
            f.write(SELFTEST_PAGE)
        with open(long, 'w', encoding='utf-8') as f:
            f.write(SELFTEST_PAGE.replace('<section>', '<section>a</section><section>'))

        def run(fn, *args):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                fn(build_parser().parse_args(list(args)))
            return buf.getvalue()
        said = run(render, page, '--out', tmp, '--widths', '390,1000', '--measure')
        assert 'scrolls sideways' in said and 'long page' not in said, said
        assert png_size(os.path.join(tmp, 'p-390.png')) == (780, 3600), png_size(os.path.join(tmp, 'p-390.png'))
        assert png_size(os.path.join(tmp, 'p-1000.png')) == (1000, 1800)

        def hits(w):
            with open(os.path.join(tmp, 'p-%d.json' % w), encoding='utf-8') as f:
                t = json.load(f)['targets']
            return t, {c['el'].split(' ')[0]: c['hit'] for c in t['under44']}
        t, got = hits(390)
        assert got.get('input.sw') == [24, 24], t  # the switch: its text is a span, so only the 24 px box counts
        assert got.get('button.b43') == [44, 43], t  # 43 px reads 43
        assert got.get('button.far') == [44, 24] and t['notProbed'] == 0, t  # past the right edge: scrolled to
        assert sum(c['el'].startswith('input.cb') for c in t['under44']) == 1, t  # with its sibling label, listed once
        assert not any(c['el'].startswith(('button.big', 'button.co', 'label', 'input.tf')) for c in t['under44']), t
        assert t['inTextLinks'] == 1, t
        assert hits(1000)[1].get('button.co') == [44, 32]  # (pointer: coarse) applies only below 768
        said = run(render, page, long, '--out', tmp, '--widths', '390', '--name', 'A,B')
        assert 'long page (5 screens)' in said, said
        assert png_size(os.path.join(tmp, 'A-390.png')) == (780, 3600)
        assert png_size(os.path.join(tmp, 'B-390-tile03.png')) == (780, 1688) and os.path.isfile(os.path.join(tmp, 'B-390-tiles.png'))
        run(render, page, '--out', tmp, '--size', '1080x1350', '--name', 'C')
        assert png_size(os.path.join(tmp, 'C-1080x1350.png')) == (1080, 1350)
        a, b = os.path.join(tmp, 'B-390-tile01.png'), os.path.join(tmp, 'B-390-tile02.png')
        with _chrome.Browser() as br:
            assert sheet(br, [a, b], os.path.join(tmp, 's.png'), ['A', 'B'])[1:] == (24 + 780 + 24 + 780 + 24, 24 + 36 + 8 + 1688 + 24)
            assert sheet(br, [a, b], os.path.join(tmp, 's.png'), clip=(0, 0, None, 100))[1:] == (1632, 148)
            assert sheet(br, [a], os.path.join(tmp, 's.png'), clip=(700, 0, 200, 50))[1:] == (24 + 80 + 24, 98)  # cut at the edge
        said = run(compose, '--crop', '10,20,100,50', a, '--out', os.path.join(tmp, 'c.png'))
        assert png_size(os.path.join(tmp, 'c.png')) == (148, 98), said
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('selftest ok')
    return 0


def build_parser():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0], formatter_class=argparse.RawDescriptionHelpFormatter,
                                 epilog=__doc__.split('\n\n', 2)[2])
    ap.add_argument('page', nargs='*', help='HTML files or http(s) URLs; with --crop, the images')
    ap.add_argument('--widths', default='390,1440', help='comma-separated viewport widths in px (default 390,1440)')
    ap.add_argument('--size', help='canvases WxH[,WxH…] instead of --widths, e.g. 1080x1350,1080x1920')
    ap.add_argument('--height', type=int, help='viewport height in px (default 844 below 1000 wide, 900 from 1000)')
    ap.add_argument('--scale', type=float, help='device pixels per px (default 2 below 1000 wide, 1 from 1000)')
    g = ap.add_mutually_exclusive_group()
    g.add_argument('--full', action='store_true', help='the whole page, even a long one at phone width')
    g.add_argument('--view', action='store_true', help='the first viewport only')
    g.add_argument('--tiles', action='store_true', help='the page as viewport tiles in one image per width')
    ap.add_argument('--measure', action='store_true', help='also run measure.js at each width')
    ap.add_argument('--name', help='one output name per page, comma-separated (e.g. A,B)')
    ap.add_argument('--root', help='the folder to serve local pages from (default: the top of their git work tree, '
                                   'else their own folder)')
    ap.add_argument('--sheet', nargs='+', metavar='IMAGE', help='lay these images side by side in one PNG (--out)')
    ap.add_argument('--first', nargs='?', type=int, const=PHONE_SCREEN, metavar='H',
                    help='with --sheet: keep only the top H px of each image (default %d)' % PHONE_SCREEN)
    ap.add_argument('--crop', metavar='X,Y,W,H', help='show this area of each image given, in image px, at 100%%')
    ap.add_argument('--label', action='store_true', help='with --sheet or --crop: write each file name above it')
    ap.add_argument('--out', help='folder for renders (default: a new temporary folder); with --sheet or --crop, the PNG')
    ap.add_argument('--selftest', action='store_true')
    return ap


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    a = build_parser().parse_args()  # exits 2 on bad arguments
    if a.selftest:
        sys.exit(selftest())
    try:
        if a.sheet or a.crop:
            compose(a)
        elif a.page:
            render(a)
        else:
            die('pass HTML files or URLs, --sheet with images, or --crop with an area and images; see --help')
    except OSError as e:
        die(str(e))


if __name__ == '__main__':
    main()
