#!/usr/bin/env python3
"""Dimeyes · measure the spacing of a graphic piece built in HTML (post, story, poster).

Renders the page in headless Chrome at the canvas size, runs measure-graphic.js once the fonts
and images have loaded, and prints the report: text margins, the gaps between line bodies, text styles,
alignment axes, the safe area and the logo, with FAIL / WARN / INFO flags from references/graphic.md §12.

usage: python3 measure-graphic.py corrected.html --size 1080x1350 [--safe 96,80,120,80] [--json report.json] [--root DIR]

--safe is top,right,bottom,left in px; leave it out to use the platform's safe area for the canvas
shape (feed square, feed portrait, story). Pass the product's own safe area when it has one.
The page is served on 127.0.0.1 for the measure, never opened as file://: from the top of its git work tree, so ../
paths to fonts and photos resolve, else from its own folder, or from --root. Files that did not load are listed first.
Needs Google Chrome, Chromium or Edge; set CHROME to its path if it isn't found. Standard library only.
Exit code: 0 when there is no FAIL, 1 when there is at least one, 2 when the page couldn't be measured.
Self-test: python3 measure-graphic.py --selftest
"""
import argparse, json, os, re, shutil, sys, tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _chrome  # noqa: E402

HERE = Path(__file__).resolve().parent
TIMEOUT = 90


def die(msg):
    print('measure-graphic: ' + msg, file=sys.stderr)
    sys.exit(2)  # 1 means the piece has a FAIL


def measure(path, opts, root=None):
    """Load the page at the canvas size, wait for its fonts and images; returns measure-graphic.js's report and the
    notes on what did not load."""
    js = (HERE / 'measure-graphic.js').read_text(encoding='utf-8').rstrip().rstrip(';')
    run = ('new Promise(function(r){setTimeout(r,400);}).then(function(){window.DIMEYES_OPTS=' + json.dumps(opts) + ';'
           'try{return JSON.stringify((\n' + js + '\n));}catch(e){return JSON.stringify({error:String(e&&e.stack||e)});}})')
    srv, url = _chrome.serve_file(path, root)
    try:
        with _chrome.Browser(TIMEOUT) as b:
            b.open(url, opts['width'], opts['height'])
            rep = json.loads(b.eval(run))
            return rep, b.notes(srv)
    finally:
        _chrome.stop(srv)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('html', nargs='?')
    ap.add_argument('--size', help='canvas WxH in px, e.g. 1080x1350')
    ap.add_argument('--safe', help='top,right,bottom,left in px (default: the platform safe area for the shape)')
    ap.add_argument('--json', help='also write the full report here')
    ap.add_argument('--root', help='the folder to serve the page from (default: the top of its git work tree, else its folder)')
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()  # exits 2 on bad arguments
    if a.selftest:
        sys.exit(selftest())
    if not a.html or not a.size:
        die('pass the HTML file and --size, e.g. measure-graphic.py post.html --size 1080x1350')

    m = re.fullmatch(r'(\d+)[x×](\d+)', a.size)
    if not m:
        die('--size must look like 1080x1350')
    w, h = int(m.group(1)), int(m.group(2))
    if not (w and h):
        die('--size needs a width and a height above 0')
    opts = {'width': w, 'height': h}
    if a.safe:
        try:
            opts['safe'] = [int(v) for v in a.safe.split(',')]
        except ValueError:
            opts['safe'] = []
        if len(opts['safe']) != 4:
            die('--safe needs four whole numbers: top,right,bottom,left')
    if not os.path.isfile(a.html):
        die(f'cannot read {a.html}: no such file.')

    try:
        rep, notes = measure(a.html, opts, a.root)
    except _chrome.NoChrome as e:
        die(f'{e}; without a browser, measure on the render by eye and mark values ~.')
    except _chrome.ChromeError as e:
        die(f'{e}; no report.')
    except ValueError:
        die('the measure returned no readable report.')
    except OSError as e:
        die(f'{e}; no report.')
    if 'error' in rep:
        die('the measure failed in the page: ' + rep['error'].strip().split('\n')[0])
    for n in notes:
        print(n)
    print(rep['summary'])
    if a.json:
        try:
            Path(a.json).write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding='utf-8')
        except OSError as e:
            die(f'cannot write {a.json}: {e}')
    sys.exit(1 if rep['counts']['FAIL'] else 0)


def selftest():
    try:
        _chrome.find()
    except _chrome.NoChrome as e:
        print('skipped: ' + str(e))
        return 2
    tmp = tempfile.mkdtemp(prefix='dimeyes-graphic-test-')
    try:
        # The logo file has transparent margins: its ink can only be found by reading its pixels, which needs the page
        # and the logo on the same origin (served over 127.0.0.1, no file-access flag).
        Path(tmp, 'logo.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" width="200" height="100">'
                                         '<rect x="50" y="25" width="100" height="50" fill="#111"/></svg>', encoding='utf-8')
        Path(tmp, 'post.html').write_text(
            '<!doctype html><meta charset="utf-8"><style>body{margin:0;width:1080px;height:1350px;position:relative;'
            'font-family:Georgia,serif;background:#f4efe6}h1{position:absolute;left:120px;top:20px;margin:0;font-size:96px;'
            'line-height:1}p{position:absolute;left:120px;top:400px;margin:0;font-size:40px}'
            'img{position:absolute;left:440px;top:1100px}</style><h1>Adviento ❦</h1><p>Misa a las 19:00 · ñ</p>'
            '<img class="logo" src="logo.svg" width="200" height="100" alt="">', encoding='utf-8')
        rep, notes = measure(os.path.join(tmp, 'post.html'), {'width': 1080, 'height': 1350})
        assert 'error' not in rep and notes == [], (rep.get('error'), notes)
        assert rep['summary'].startswith('Canvas 1080×1350'), rep['summary']
        assert any(f['level'] == 'FAIL' and f['code'] == 'safe-area' for f in rep['flags']), rep['flags']
        assert rep['logos'] == [{'x0': 490, 'y0': 1125, 'x1': 590, 'y1': 1175}], rep['logos']
        assert len(rep['lines']) == 2, rep['lines']
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('selftest ok')
    return 0


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    main()
