#!/usr/bin/env python3
"""Dimeyes · measure a screenshot or an exported image: background, ink bands and the gaps between them, axes.

    python3 measure-image.py shot.png [--box x,y,w,h] [--scale N] [--json out.json]

Values are ink px, ~±2: where visible pixels start and stop, not CSS boxes (a text line's ink is shorter than its
line box). They are never compared with a spacing scale or a base, and nothing here passes or fails.
--scale N divides every value by N (2 for a 2x export, 3 for most phone screenshots); give it only when you know
the export scale, otherwise values are image px. --box x,y,w,h measures inside that region, in the same units as
the output: the ink box, its distance to each edge of the region, and the gaps inside it.
Reports: size and scale; the background colour; horizontal ink bands (y ranges, with their x extents) and the gaps
between them; left edges shared by several bands (axes); thin lines; and a low-confidence mark on bands over a photo
or gradient. Transparent pixels are read as white. Lines and fills within 16 levels of their ground (24 on JPEG and
WebP) are not seen. Narrow lines that run through most of the height (frames, card borders, panel edges) are set aside so they
don't join every band; a tall band (a card, a panel) is split the same way inside, on its own fill.
Decodes with Pillow if it is installed, else PNG with the standard library (8-bit, non-interlaced), else headless
Chrome (JPEG, WebP and other PNGs). DIMEYES_NO_PILLOW=1 skips Pillow (to test the fallbacks).
Exit code: 0 measured, 2 could not read the image (then measure by eye on crops and mark values ~).
"""
import argparse, json, os, re, struct, sys, zlib
from collections import Counter
from itertools import accumulate, compress
from operator import add, sub

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

AND255 = (255).__and__
# OVER[a << 8 | v]: channel value v at alpha a, composited over white
OVER = bytes((v * a + 255 * (255 - a)) // 255 for a in range(256) for v in range(256))


def threshold(head):
    """A channel step above this many levels is an edge: 16 on lossless images, 24 on JPEG and WebP, whose
    compression noise reaches about that near text. Smooth gradients stay well under both."""
    return 24 if head[:2] == b'\xff\xd8' or head[8:12] == b'WEBP' else 16


class CannotRead(Exception):
    pass


# ---------- Decoding: every decoder returns (width, height, rows of RGB bytes) ----------

def decode_pillow(path):
    from PIL import Image
    with Image.open(path) as im:
        rgba = im.convert('RGBA')
        im = Image.new('RGB', im.size, (255, 255, 255))
        im.paste(rgba, mask=rgba.getchannel('A'))  # transparency over white
        w, h, data = im.width, im.height, im.tobytes()
    return w, h, [data[y * 3 * w:(y + 1) * 3 * w] for y in range(h)]


def _unfilter(f, line, prev, bpp):
    if f == 0:
        return line
    if f == 1:
        cur = bytearray(len(line))
        for c in range(bpp):
            cur[c::bpp] = bytes(map(AND255, accumulate(line[c::bpp])))
        return bytes(cur)
    if f == 2:
        return bytes(map(AND255, map(add, line, prev)))
    cur = bytearray(line)
    n = len(cur)
    if f == 3:
        for i in range(bpp):
            cur[i] = (cur[i] + (prev[i] >> 1)) & 255
        for i in range(bpp, n):
            cur[i] = (cur[i] + ((cur[i - bpp] + prev[i]) >> 1)) & 255
        return bytes(cur)
    if f == 4:
        for i in range(bpp):
            cur[i] = (cur[i] + prev[i]) & 255
        for i in range(bpp, n):
            a, b, c = cur[i - bpp], prev[i], prev[i - bpp]
            pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - c - c)
            cur[i] = (cur[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        return bytes(cur)
    raise CannotRead('corrupt PNG (filter %d)' % f)


def decode_png(data):
    """8-bit greyscale, RGB, palette, grey+alpha and RGBA, non-interlaced. Raises ValueError on anything else."""
    if data[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError('not a PNG')
    pos, idat, plte, hdr = 8, [], b'', None
    while pos + 8 <= len(data):
        n, kind = struct.unpack('>I4s', data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + n]
        pos += 12 + n
        if kind == b'IHDR':
            hdr = struct.unpack('>IIBBBBB', body)
        elif kind == b'PLTE':
            plte = body
        elif kind == b'IDAT':
            idat.append(body)
        elif kind == b'IEND':
            break
    if not hdr:
        raise ValueError('no PNG header')
    w, h, depth, ctype, _, _, interlace = hdr
    if depth != 8 or interlace or ctype not in (0, 2, 3, 4, 6):
        raise ValueError('PNG kind not decoded here')
    bpp = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    try:
        raw = zlib.decompress(b''.join(idat))
    except zlib.error:
        raise CannotRead('corrupt PNG data')
    stride = w * bpp
    if len(raw) < h * (stride + 1):
        raise CannotRead('truncated PNG')
    pal = [bytes(plte[c::3]).ljust(256, b'\0') for c in range(3)] if ctype == 3 else None
    rows, prev = [], bytes(stride)
    for y in range(h):
        o = y * (stride + 1)
        cur = _unfilter(raw[o], raw[o + 1:o + 1 + stride], prev, bpp)
        prev = cur
        if ctype == 2:
            rows.append(cur)
            continue
        rgb, src = bytearray(3 * w), cur if ctype in (0, 3) else cur[0::2] if ctype == 4 else None
        alpha = [v << 8 for v in cur[1::2]] if ctype == 4 else [v << 8 for v in cur[3::4]] if ctype == 6 else None
        for c in range(3):
            v = src.translate(pal[c]) if pal else src if src is not None else cur[c::4]
            rgb[c::3] = bytes(map(OVER.__getitem__, map(add, alpha, v))) if alpha else v  # transparency over white
        rows.append(bytes(rgb))
    return w, h, rows


def decode_chrome(path):
    import base64
    import _chrome
    srv, url = _chrome.serve_file(path, os.path.dirname(os.path.abspath(path)))  # same origin, so the canvas can read the pixels
    try:
        with _chrome.Browser() as b:
            b.open(url, 800, 600)
            w, h, data = b.eval(
                '(async () => { const i = document.images[0]; await i.decode();'
                ' const c = document.createElement("canvas"); c.width = i.naturalWidth; c.height = i.naturalHeight;'
                ' const g = c.getContext("2d"); g.fillStyle = "#fff"; g.fillRect(0, 0, c.width, c.height); g.drawImage(i, 0, 0); const d = g.getImageData(0, 0, c.width, c.height).data;'
                ' const rgb = new Uint8Array(c.width * c.height * 3);'
                ' for (let p = 0, q = 0; p < d.length; p += 4, q += 3) { rgb[q] = d[p]; rgb[q + 1] = d[p + 1]; rgb[q + 2] = d[p + 2]; }'
                ' let s = ""; for (let k = 0; k < rgb.length; k += 32768) s += String.fromCharCode.apply(null, rgb.subarray(k, k + 32768));'
                ' return [c.width, c.height, btoa(s)]; })()')
    finally:
        _chrome.stop(srv)
    data = base64.b64decode(data)
    return w, h, [data[y * 3 * w:(y + 1) * 3 * w] for y in range(h)]


def load(path):
    if not os.environ.get('DIMEYES_NO_PILLOW'):
        try:
            return decode_pillow(path), 'Pillow'
        except ImportError:
            pass
        except Exception:
            pass  # a file Pillow can't open may still decode below
    with open(path, 'rb') as f:
        data = f.read()
    try:
        return decode_png(data), 'the standard library'
    except ValueError:
        pass
    import _chrome
    try:
        return decode_chrome(path), 'headless Chrome'
    except _chrome.NoChrome:
        raise CannotRead('no Pillow, not a plain 8-bit PNG, and no Chrome to decode it')
    except _chrome.ChromeError as e:
        raise CannotRead('Chrome could not decode it (%s)' % e)


# ---------- Measuring ----------
# A pixel is ink when it differs from the ground (the dominant colour) and sits on an edge: next to a neighbour, left,
# right, above or below, that differs from it by more than the threshold. Flat fields of another colour (an overlay, a dark bar)
# are not ink inside, only along their edges; text on them is found by its edges.

def edges(rows, x0, x1, y0, y1, t):
    """Per row, ints with one byte per pixel: H marks pixels next to a horizontal step, V[y] the step from row y-1 to y."""
    lut = bytes(1 if abs(i if i < 256 else i - 512) > t else 0 for i in range(512)).__getitem__  # by signed difference
    H, V, prev = [], [0], None
    for y in range(y0, y1):
        seg, h, v = rows[y][3 * x0:3 * x1], 0, 0
        for c in range(3):
            ch = seg[c::3]
            h |= int.from_bytes(bytes(map(lut, map(sub, ch[1:], ch[:-1]))), 'little')
            if prev is not None:
                v |= int.from_bytes(bytes(map(lut, map(sub, ch, prev[c::3]))), 'little')
        H.append(h | (h << 8))  # byte k marks the step between pixels k and k+1: both pixels are on it
        if prev is not None:
            V.append(v)
        prev = seg
    V.append(0)
    return H, V


def content(row, x0, x1, tabs):
    seg = row[3 * x0:3 * x1]
    return (int.from_bytes(seg[0::3].translate(tabs[0]), 'little') | int.from_bytes(seg[1::3].translate(tabs[1]), 'little')
            | int.from_bytes(seg[2::3].translate(tabs[2]), 'little'))


def frame_runs(ink, a, b, W, keep, share, narrow):
    """Narrow runs of columns that are ink in at least `share` of rows a..b: lines through the region, not content."""
    counts = [0] * W
    for y in range(a, b + 1):
        counts = list(map(add, counts, (ink[y] & keep).to_bytes(W, 'little')))
    need, runs = share * (b - a + 1), []
    for x, v in enumerate(counts):
        if v >= need:
            if runs and x - runs[-1][1] <= 3:
                runs[-1][1] = x
            else:
                runs.append([x, x])
    runs = [r for r in runs if r[1] - r[0] < narrow]
    if not runs:
        return keep, []
    kb = bytearray(keep.to_bytes(W, 'little'))
    for r0, r1 in runs:
        kb[r0:r1 + 1] = bytes(r1 - r0 + 1)
    return int.from_bytes(kb, 'little'), runs


def split(ink, keep, a, b, join):
    """Runs of rows a..b that hold ink outside the set-aside columns; runs `join` rows apart or closer are one band
    (the faint rows of a rounded corner or an accent's gap shouldn't cut a field or a word in two)."""
    bands, start = [], None
    for y in range(a, b + 2):
        if y <= b and ink[y] & keep:
            if start is None:
                start = y
        elif start is not None:
            if bands and start - bands[-1][1] - 1 <= join:
                bands[-1] = (bands[-1][0], y - 1)
            else:
                bands.append((start, y - 1))
            start = None
    return bands


def colours(rows, x0, x1, ys, step):
    c = Counter()
    for y in ys:
        seg = rows[y][3 * x0:3 * x1]
        c.update(zip(seg[0::3 * step], seg[1::3 * step], seg[2::3 * step]))
    return c


def dominant(c):
    """The most common colour, binned so JPEG noise counts as one colour: (rgb, its share)."""
    bins = Counter()
    for (r, g, b), k in c.items():
        bins[r >> 4, g >> 4, b >> 4] += k
    top, k = bins.most_common(1)[0]
    exact = max((v, col) for col, v in c.items() if (col[0] >> 4, col[1] >> 4, col[2] >> 4) == top)[1]
    return exact, k / sum(c.values())


def ground_tabs(rgb, t):
    return [bytes(1 if abs(v - rgb[c]) > t else 0 for v in range(256)) for c in range(3)]


def measure(rows, x0, y0, x1, y1, scale=None, t=16):
    """Measure the region [x0, x1) × [y0, y1) of the image. Every value returned is in image px, as edges:
    a band of rows 20 to 29 is y [20, 30], h 10."""
    s = scale or 2
    W, Hn = x1 - x0, y1 - y0
    if W < 3 or Hn < 3:
        raise CannotRead('the region is too small to measure')
    H, V = edges(rows, x0, x1, y0, y1, t)
    bg, share = dominant(colours(rows, x0, x1, range(y0, y1, 3), 3))

    def inks(a, b, ground):
        tabs = ground_tabs(ground, t)
        return {y: content(rows[y0 + y], x0, x1, tabs) & (H[y] | V[y] | V[y + 1]) for y in range(a, b + 1)}
    ink = inks(0, Hn - 1, bg)
    ones = int.from_bytes(b'\x01' * W, 'little')
    keep, frames = frame_runs(ink, 0, Hn - 1, W, ones, 0.6, 12 * s) if Hn >= 60 * s else (ones, [])
    todo = [(a, b, keep, 0, bg, ink) for a, b in split(ink, keep, 0, Hn - 1, 2 * s)]
    bands = []
    while todo:  # a tall band may be a card or panel: set its own edges aside and split it again, on its own fill
        a, b, k, depth, ground, ik = todo.pop(0)
        if b - a + 1 > 150 * s and depth < 3:
            k2, runs = frame_runs(ik, a, b, W, k, 0.8, 12 * s)
            if runs:
                frames += runs
                fill = dominant(colours(rows, x0, x1, range(y0 + a, y0 + b + 1, 3), 3))[0]
                ik2 = inks(a, b, fill)
                todo = [(c, d, k2, depth + 1, fill, ik2) for c, d in split(ik2, k2, a, b, 2 * s)] + todo
                continue
        bands.append((a, b, k, ground, ik))
    bands.sort(key=lambda t: t[0])
    gap_px = 8 * s  # ink closer than this is one segment (word spaces); farther apart, two (icons in a row)
    out = []
    for a, b, k, ground, ik in bands:
        tabs = ground_tabs(ground, t)
        cu = iu = 0
        fill, filled = Counter(), 0  # off the ground but on no edge: flat fills, or a gradient or photo
        for y in range(a, b + 1):
            cy = content(rows[y0 + y], x0, x1, tabs)
            cu |= cy
            iu |= ik[y]
            if (y - a) % 2 == 0:
                mb = (cy & ~ik[y] & k).to_bytes(W, 'little')[0::4]
                filled += mb.count(1)
                seg = rows[y0 + y][3 * x0:3 * x1]
                fill.update(compress(zip(seg[0::12], seg[1::12], seg[2::12]), mb))
        cb, ib = (cu & k).to_bytes(W, 'little'), (iu & k).to_bytes(W, 'little')
        segs = []  # runs off the ground that hold ink: a solid button counts whole; a flat field with no ink here doesn't
        for m in re.finditer(b'\x01+', cb):
            if ib.find(b'\x01', m.start(), m.end()) < 0:
                continue
            if segs and m.start() - segs[-1][1] <= gap_px:
                segs[-1][1] = m.end() - 1
            else:
                segs.append([m.start(), m.end() - 1])
        h = b - a + 1
        bins = Counter()
        for (r, g, bl), v in fill.items():
            bins[r >> 4, g >> 4, bl >> 4] += v
        line = h <= 3 * s and sum(q - p + 1 for p, q in segs) * 2 >= W
        # many colours over a wide area with no edges between them: a gradient or a photo under the ink
        busy = filled * 10 >= ((h + 1) // 2) * len(range(0, W, 4)) and sum(1 for v in bins.values() if v * 50 >= filled) >= 6
        tops = []  # each segment's own top and bottom: two fields side by side may not share them
        for p, q in segs:
            sm = int.from_bytes(bytes(p) + b'\x01' * (q - p + 1) + bytes(W - q - 1), 'little') & k
            ys = [y for y in range(a, b + 1) if ik[y] & sm] or [a, b]
            tops.append([y0 + ys[0], y0 + ys[-1] + 1])
        out.append({'y': [y0 + a, y0 + b + 1], 'h': h, 'x': [[x0 + p, x0 + q + 1] for p, q in segs], 'x_y': tops,
                    'line': line, 'low_confidence': busy and not line})
    for i, band in enumerate(out):
        band['gap_below'] = out[i + 1]['y'][0] - band['y'][1] if i + 1 < len(out) else None
    lefts = sorted(seg[0] for band in out if not band['line'] for seg in band['x'])
    axes = []
    for x in lefts:
        if axes and x - axes[-1][-1] <= 2 and x - axes[-1][0] <= 4:
            axes[-1].append(x)
        else:
            axes.append([x])
    axes = sorted(([Counter(g).most_common(1)[0][0], len(g), g[0], g[-1]] for g in axes if len(g) >= 2), key=lambda g: -g[1])
    res = {'region': [x0, y0, W, Hn], 'background': '#%02x%02x%02x' % bg, 'background_share': round(share, 2),
           'frames_ignored': [[x0 + p, x0 + q + 1] for p, q in sorted({tuple(f) for f in frames})], 'bands': out,
           'axes': [{'x': g[0], 'count': g[1], 'range': [g[2], g[3]]} for g in axes[:8]]}
    xs = [sg for bd in out for sg in bd['x']]
    if xs:
        ink_box = [min(sg[0] for sg in xs), out[0]['y'][0], max(sg[1] for sg in xs), out[-1]['y'][1]]
        res['ink_box'] = ink_box
        res['ink_to_edges'] = {'top': ink_box[1] - y0, 'right': x1 - ink_box[2], 'bottom': y1 - ink_box[3], 'left': ink_box[0] - x0}
    return res


# ---------- Output ----------

def scaled(v, k, key=None):
    """Divide every pixel value by k (positions and sizes alike, so --box and the output share one unit)."""
    if isinstance(v, dict):
        return {kk: scaled(vv, k, kk) for kk, vv in v.items()}
    if isinstance(v, list):
        return [scaled(x, k) for x in v]
    if isinstance(v, bool) or not isinstance(v, (int, float)) or key in ('background_share', 'count'):
        return v
    q = round(v / k, 1)
    return int(q) if q == int(q) else q


def report(path, w, h, how, res, scale, box, t=16):
    unit = 'image px ÷ %g (--scale %g)' % (scale, scale) if scale else 'image px (no --scale given)'
    p = ['%s · %d×%d image px · decoded with %s' % (os.path.basename(path), w, h, how),
         'Values: ink px, ~±2, in %s: where visible pixels start and stop, not CSS boxes; never compare them with a spacing scale.' % unit,
         'Text ink follows its letters (accents, ascenders, descenders): text gaps 2 or less apart may be the same gap.',
         'Lines and fills within %d levels of their ground are not seen: a missing band is not a missing line.' % t]
    if box:
        p.append('Region --box %s,%s,%s,%s.' % tuple(res['region']))
    p.append('Background %s (%d %% of the %s).' % (res['background'], round(res['background_share'] * 100), 'region' if box else 'image'))
    if res['frames_ignored']:
        p.append('Set aside as lines through the region (frames, borders, panel edges): x ' +
                 ', '.join('%s–%s' % tuple(f) for f in res['frames_ignored'][:12]) + '.')
    if 'ink_box' in res:
        e = res['ink_to_edges']
        if box:
            p.append('Ink box x %s–%s, y %s–%s; to the region\'s edges: top %s, right %s, bottom %s, left %s.' % (
                res['ink_box'][0], res['ink_box'][2], res['ink_box'][1], res['ink_box'][3], e['top'], e['right'], e['bottom'], e['left']))
    bands = res['bands']
    if not bands:
        p.append('No ink found.')
        return '\n'.join(p)
    p.append('Ink bands, top to bottom (edges, as in a design tool: y top–bottom · height · x left–right, with its own y when'
             ' it differs · gap to the next band):')
    for bd in bands[:100]:
        xs = ' | '.join('%s–%s' % tuple(x) + (' (y %s–%s)' % tuple(sy) if sy != bd['y'] else '')
                        for x, sy in zip(bd['x'][:4], bd['x_y'])) + (' | …' if len(bd['x']) > 4 else '')
        tag = '  line' if bd['line'] else '  low confidence: photo, gradient or texture' if bd['low_confidence'] else ''
        gap = '  ↓ %s' % bd['gap_below'] if bd['gap_below'] is not None else ''
        p.append('  y %s–%s  h %s  x %s%s%s' % (bd['y'][0], bd['y'][1], bd['h'], xs, gap, tag))
    if len(bands) > 100:
        p.append('  … %d more bands in --json' % (len(bands) - 100))
    if res['axes']:
        p.append('Left edges shared by bands (axes): ' + ' · '.join(
            'x %s ×%d%s' % (a['x'], a['count'], ' (%s–%s)' % tuple(a['range']) if a['range'][0] != a['range'][1] else '') for a in res['axes']))
    if not box:
        p.append('To measure inside a card, panel or control, pass --box x,y,w,h around it.')
    return '\n'.join(p)


# ---------- Self-test ----------

def _png(w, h, px, ctype=2, filters=(0, 1, 2, 3, 4), plte=b''):
    """Encode a PNG with every filter type, so the decoder's unfiltering is tested too."""
    bpp = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    out, prev = b'', bytes(w * bpp)
    for y in range(h):
        cur = b''.join(bytes(px(x, y))[:bpp] for x in range(w))
        f = filters[y % len(filters)]
        line = bytearray(len(cur))
        for i in range(len(cur)):
            a = cur[i - bpp] if i >= bpp else 0
            b, c = prev[i], prev[i - bpp] if i >= bpp else 0
            pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - c - c)
            pred = (0, a, b, (a + b) >> 1, a if pa <= pb and pa <= pc else b if pb <= pc else c)[f]
            line[i] = (cur[i] - pred) & 255
        out += bytes([f]) + bytes(line)
        prev = cur
    chunk = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, ctype, 0, 0, 0))
            + (chunk(b'PLTE', plte) if plte else b'') + chunk(b'IDAT', zlib.compress(out)) + chunk(b'IEND', b''))


def selftest():
    def px(x, y):
        if x in (5, 194):
            return (60, 60, 60)  # frame lines through the whole height
        if 20 <= y <= 29 and 30 <= x <= 89:
            return (17, 17, 17)
        if 50 <= y <= 51:
            return (190, 190, 190)  # a thin full-width line
        if 70 <= y <= 89 and (30 <= x <= 59 or 120 <= x <= 169):
            return (37, 99, 235)
        return (255, 255, 255)
    w, h, rows = decode_png(_png(200, 160, px))
    assert (w, h) == (200, 160) and rows[25][3 * 40:3 * 41] == b'\x11\x11\x11' and rows[80][3 * 130:3 * 131] == bytes([37, 99, 235])
    for ctype, px2, want in ((0, (210,), 210), (4, (210, 128), 232), (6, (210, 210, 210, 128), 232), (6, (0, 0, 0, 0), 255)):
        g = decode_png(_png(8, 4, lambda x, y: px2, ctype))[2]  # alpha is composited over white
        assert g[3][3 * 7:3 * 8] == bytes([want] * 3), (ctype, px2, g[3])
    g = decode_png(_png(4, 2, lambda x, y: (x % 2,), 3, plte=bytes([255, 255, 255, 37, 99, 235])))[2]
    assert g[1] == bytes([255, 255, 255, 37, 99, 235] * 2), g
    logo = decode_png(_png(60, 40, lambda x, y: (0, 0, 0, 255 if 10 <= x < 50 and 10 <= y < 30 else 0), 6))[2]
    r = measure(logo, 0, 0, 60, 40)
    assert r['background'] == '#ffffff' and [b['y'] for b in r['bands']] == [[10, 30]], r  # a black mark on transparency
    r = measure(rows, 0, 0, w, h)
    assert [b['y'] for b in r['bands']] == [[20, 30], [50, 52], [70, 90]], r['bands']
    assert [b['gap_below'] for b in r['bands']] == [20, 18, None]
    assert r['bands'][0]['x'] == [[30, 90]] and r['bands'][2]['x'] == [[30, 60], [120, 170]], r['bands']
    assert r['bands'][1]['line'] and r['background'] == '#ffffff'
    assert r['frames_ignored'] == [[5, 6], [194, 195]], r['frames_ignored']
    assert r['axes'][0]['x'] == 30 and r['axes'][0]['count'] == 2, r['axes']
    b = measure(rows, 20, 10, 100, 40)
    assert b['ink_box'] == [30, 20, 90, 30] and b['ink_to_edges'] == {'top': 10, 'right': 10, 'bottom': 10, 'left': 10}, b
    assert scaled(b, 2)['ink_to_edges'] == {'top': 5, 'right': 5, 'bottom': 5, 'left': 5}
    text = report('t.png', w, h, 'the standard library', scaled(r, 2), 2, None)
    assert 'y 10–15  h 5  x 15–45  ↓ 10' in text, text
    print('selftest ok')
    return 0


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0], formatter_class=argparse.RawDescriptionHelpFormatter,
                                 epilog=__doc__.split('\n\n', 2)[2])
    ap.add_argument('image', nargs='?')
    ap.add_argument('--box', help='x,y,w,h of a region, in the output\'s units')
    ap.add_argument('--scale', type=float, help='the export scale: divides every value (2 for a 2x export)')
    ap.add_argument('--json', help='also write the full measurement here')
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()  # exits 2 on bad arguments
    if a.selftest:
        sys.exit(selftest())

    def fail(msg, by_eye=True):
        print('measure-image: ' + msg + ('; measure by eye on crops and mark values ~' if by_eye else ''), file=sys.stderr)
        sys.exit(2)
    if not a.image or not os.path.isfile(a.image):
        fail('no image %s' % (a.image or 'given'), False)
    if a.scale is not None and a.scale <= 0:
        fail('--scale must be above 0', False)
    try:
        (w, h, rows), how = load(a.image)
    except (CannotRead, OSError) as e:
        fail('cannot read %s: %s' % (a.image, e))
    k = a.scale or 1
    x0, y0, x1, y1 = 0, 0, w, h
    if a.box:
        try:
            bx, by, bw, bh = [float(v) * k for v in a.box.split(',')]
        except ValueError:
            fail('--box needs four numbers: x,y,w,h', False)
        x0, y0 = max(0, int(round(bx))), max(0, int(round(by)))
        x1, y1 = min(w, int(round(bx + bw))), min(h, int(round(by + bh)))
    with open(a.image, 'rb') as f:
        t = threshold(f.read(16))
    try:
        res = scaled(measure(rows, x0, y0, x1, y1, a.scale, t), k)
    except CannotRead as e:
        fail(str(e))
    res.update(image=os.path.basename(a.image), size=[w, h], decoder=how, scale=a.scale, edge_threshold=t, units='ink px ~±2, image px' + (' ÷ %g' % k if a.scale else ''))
    print(report(a.image, w, h, how, res, a.scale, a.box, t))
    if a.json:
        try:
            with open(a.json, 'w', encoding='utf-8') as f:
                json.dump(res, f, ensure_ascii=False, indent=1)
        except OSError as e:
            fail('cannot write %s: %s' % (a.json, e), False)


if __name__ == '__main__':
    main()
