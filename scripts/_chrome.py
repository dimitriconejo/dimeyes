#!/usr/bin/env python3
"""Dimeyes · shared headless-Chrome helper for render.py, measure-graphic.py and measure-image.py.

Finds Chrome, Chromium or Edge (set CHROME to its path if it isn't found), starts it headless with a throwaway
profile, drives one page over the DevTools protocol (a small stdlib WebSocket client) and kills the whole process
tree when done. Local files are served by http.server on 127.0.0.1, never opened as file://: from the top of the
page's git work tree, so ../ paths to styles, fonts and photos resolve, else from the page's own folder, or from
the folder the caller names. Nothing outside that folder is served, nor hidden files (.env, .git) or folder listings.
Below 768 px wide the page gets touch input, so (pointer: coarse) and (hover: none) styles apply as on a phone.
Entrance animations are run to their end before anything is read. Files that fail to load are noted.

    python3 _chrome.py --selftest
Standard library only, Python 3.8+. Exit code of the self-test: 0 ok, 1 failed, 2 no browser to test with.
"""
import base64, functools, http.server, json, os, shutil, signal, socket, struct, subprocess, sys
import tempfile, threading, time, urllib.error, urllib.parse, urllib.request

START_TIMEOUT = 90  # seconds for the browser to open its DevTools port

TIMEOUT = 60  # seconds per render or measure
LOAD_WAIT = 15  # seconds for the load event; after that the page is taken as it stands, with a note
TOUCH_BELOW = 768
FINISH = 'document.getAnimations && document.getAnimations().forEach(a => { try { a.finish(); } catch (e) {} })'
TEXT_TYPES = ('text/html', 'text/css', 'text/javascript', 'image/svg+xml', 'application/json')


class ChromeError(Exception):
    """Chrome could not be started or driven, or a page failed; the message says what went wrong."""


class NoChrome(ChromeError):
    """No browser on this machine."""


class Timeout(ChromeError):
    """A wait ran out; the connection is still usable."""


def find():
    env = os.environ.get('CHROME')
    if env:
        path = env if os.path.isfile(env) else shutil.which(env)
        if not path:
            raise NoChrome('CHROME is set to %s, which is not a file; point it at Chrome, Chromium or Edge' % env)
        return path
    cands = []
    if sys.platform == 'darwin':
        for app in ('Google Chrome', 'Chromium', 'Microsoft Edge', 'Google Chrome Canary'):
            for root in ('/Applications', os.path.expanduser('~/Applications')):
                cands.append('%s/%s.app/Contents/MacOS/%s' % (root, app, app))
    elif os.name == 'nt':
        for var in ('PROGRAMFILES', 'PROGRAMFILES(X86)', 'LOCALAPPDATA'):
            root = os.environ.get(var)
            if root:
                cands += [os.path.join(root, 'Google', 'Chrome', 'Application', 'chrome.exe'),
                          os.path.join(root, 'Microsoft', 'Edge', 'Application', 'msedge.exe'),
                          os.path.join(root, 'Chromium', 'Application', 'chrome.exe')]
    for p in cands:
        if os.path.isfile(p):
            return p
    for name in ('google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'chrome',
                 'msedge', 'microsoft-edge', 'microsoft-edge-stable'):
        if shutil.which(name):
            return shutil.which(name)
    raise NoChrome('no Chrome, Chromium or Edge found; install one or set CHROME to its path')


class _Handler(http.server.SimpleHTTPRequestHandler):
    # Windows' registry can map .js to text/plain, which breaks module scripts.
    extensions_map = dict(http.server.SimpleHTTPRequestHandler.extensions_map, **{
        '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml',
        '.json': 'application/json', '.wasm': 'application/wasm', '.woff2': 'font/woff2', '.webp': 'image/webp'})

    def translate_path(self, path):
        p, root = super().translate_path(path), os.path.realpath(self.directory)
        segs = [s for s in urllib.parse.unquote(urllib.parse.urlsplit(path).path).split('/') if s]
        page = self.server.page_dir
        # Hidden files and folders (.env, .git) are never served, except the hidden folders the page itself sits in.
        hidden = any(s.startswith('.') and segs[:i + 1] != page[:i + 1] for i, s in enumerate(segs))
        real = os.path.realpath(p)
        inside = real == root or real.startswith(root.rstrip(os.sep) + os.sep)  # a symlink must not lead outside
        return p if inside and not hidden else os.path.join(root, '.outside-root')

    def list_directory(self, path):
        self.send_error(404)

    def guess_type(self, path):
        t = super().guess_type(path)
        if t in TEXT_TYPES:  # with no charset named, Chrome reads a page without <meta charset> as windows-1252
            try:
                with open(path, 'rb') as f:
                    f.read().decode('utf-8')
                return t + '; charset=utf-8'
            except (OSError, UnicodeDecodeError):
                pass
        return t

    def log_message(self, *args):
        pass


def serve(folder, page_dir=''):
    """Serve a folder on 127.0.0.1 in a thread; returns (server, base URL ending in /). Stop it with stop(server).
    page_dir is the page's folder relative to it, in URL form: hidden folders on that path are served."""
    folder = os.path.abspath(folder)
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(_Handler, directory=folder))
    srv.daemon_threads = True
    srv.page_dir, srv.root = [s for s in page_dir.split('/') if s], folder
    srv.base = 'http://127.0.0.1:%d/' % srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.base


def stop(srv):
    srv.shutdown()
    srv.server_close()


def root_for(path):
    """The folder to serve a page from: the top of its git work tree, else the page's own folder."""
    here = top = os.path.dirname(path)
    while not os.path.exists(os.path.join(top, '.git')):
        if os.path.dirname(top) == top:
            return here
        top = os.path.dirname(top)
    return here if top == os.path.realpath(os.path.expanduser('~')) else top  # a home folder kept in git is too wide


def serve_file(path, root=None):
    """Serve a page from `root` (default: root_for(path)); returns (server, URL of the page)."""
    path = os.path.realpath(path)
    root = os.path.realpath(root) if root else root_for(path)
    try:
        rel = os.path.relpath(path, root)
    except ValueError:  # another drive, on Windows
        rel = os.pardir
    if rel == os.pardir or rel.startswith(os.pardir + os.sep):
        raise ChromeError('%s is not inside %s, the folder to serve; pass a --root that holds it' % (path, root))
    rel = rel.replace(os.sep, '/')
    srv, base = serve(root, rel.rsplit('/', 1)[0] if '/' in rel else '')
    return srv, base + urllib.parse.quote(rel)


def _stop(*_):
    raise SystemExit(2)  # so every finally below still kills Chrome


class Browser:
    """One headless Chrome with one page. Use as a context manager; every wait is bounded by `timeout` seconds."""

    def __init__(self, timeout=TIMEOUT):
        self.timeout, self.proc, self.sock, self.err, self.seq = timeout, None, None, None, 0
        self.events, self.buf, self.urls, self.failed, self.load_note = [], bytearray(), {}, {}, None
        exe = find()
        self.profile = tempfile.mkdtemp(prefix='dimeyes-chrome-')
        args = [exe, '--headless=new', '--remote-debugging-port=0', '--user-data-dir=' + self.profile,
                '--no-first-run', '--no-default-browser-check', '--disable-gpu', '--hide-scrollbars', '--mute-audio',
                '--disable-extensions', '--disable-sync', '--disable-background-networking',
                '--force-color-profile=srgb', 'about:blank']
        if hasattr(os, 'geteuid') and os.geteuid() == 0:
            args.insert(1, '--no-sandbox')  # Chrome refuses to start as root otherwise (containers, cloud sandboxes)
        if threading.current_thread() is threading.main_thread():
            signal.signal(signal.SIGTERM, _stop)
        try:
            kw = {'creationflags': subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == 'nt' else {'start_new_session': True}
            self.err = open(os.path.join(self.profile, 'stderr.log'), 'wb')
            self.proc = subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=self.err, **kw)
            self._connect()
        except OSError as e:
            self.close()
            raise ChromeError('could not start the browser (%s)' % e)
        except BaseException:
            self.close()
            raise

    def _stderr_tail(self):
        """The browser's last line on stderr, which names why it stopped (e.g. no usable sandbox)."""
        try:
            with open(os.path.join(self.profile, 'stderr.log'), 'rb') as f:
                f.seek(0, 2)
                f.seek(max(0, f.tell() - 4000))
                lines = [l.strip() for l in f.read().decode('utf-8', 'replace').splitlines() if l.strip()]
        except OSError:
            return ''
        return ': ' + lines[-1][:300] if lines else ''

    def _connect(self):
        # A first launch on a cold Windows machine can take well over 30 s (seen on CI runners).
        port_file, end = os.path.join(self.profile, 'DevToolsActivePort'), time.time() + START_TIMEOUT
        while True:
            if self.proc.poll() is not None:
                raise ChromeError('the browser exited at start (code %s%s); check that it runs on this machine'
                                  % (self.proc.returncode, self._stderr_tail()))
            try:
                with open(port_file, encoding='utf-8') as f:
                    port = int(f.readline())
                break
            except (OSError, ValueError):
                if time.time() > end:
                    raise ChromeError('the browser did not start in %d s' % START_TIMEOUT + self._stderr_tail())
                time.sleep(0.05)
        try:
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # never send 127.0.0.1 through a proxy
            with opener.open('http://127.0.0.1:%d/json/list' % port, timeout=10) as r:
                ws = next(t['webSocketDebuggerUrl'] for t in json.loads(r.read().decode('utf-8')) if t.get('type') == 'page')
            u = urllib.parse.urlsplit(ws)
            self.sock = socket.create_connection((u.hostname, u.port), timeout=10)
        except (OSError, StopIteration, ValueError, KeyError) as e:
            raise ChromeError('could not connect to the browser (%s)' % (str(e) or type(e).__name__))
        key = base64.b64encode(os.urandom(16)).decode()
        self._sendall(('GET %s HTTP/1.1\r\nHost: %s:%d\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n'
                       'Sec-WebSocket-Key: %s\r\nSec-WebSocket-Version: 13\r\n\r\n' % (u.path, u.hostname, u.port, key)).encode())
        deadline = time.time() + 10
        while b'\r\n\r\n' not in self.buf:
            self._fill(len(self.buf) + 1, deadline)
        head, _, rest = bytes(self.buf).partition(b'\r\n\r\n')
        self.buf = bytearray(rest)
        if b' 101 ' not in head.split(b'\r\n')[0]:
            raise ChromeError('the browser refused the DevTools connection')
        self.call('Page.enable')
        self.call('Runtime.enable')
        self.call('Network.enable')  # to name the files that fail to load

    # ---- WebSocket framing (RFC 6455, client side: frames are masked) ----
    # Reads go through our own buffer, so a wait that times out loses nothing and the connection stays usable.
    def _sendall(self, data):
        try:
            self.sock.settimeout(self.timeout)
            self.sock.sendall(data)
        except OSError as e:
            raise ChromeError('the browser connection failed (%s)' % e)

    def _send(self, obj):
        data = json.dumps(obj).encode('utf-8')
        n = len(data)
        head = b'\x81' + (bytes([0x80 | n]) if n < 126 else b'\xfe' + struct.pack('>H', n) if n < 65536 else b'\xff' + struct.pack('>Q', n))
        mask = os.urandom(4)
        body = (int.from_bytes(data, 'big') ^ int.from_bytes((mask * (n // 4 + 1))[:n], 'big')).to_bytes(n, 'big')
        self._sendall(head + mask + body)

    def _fill(self, k, deadline):
        """Read until the buffer holds k bytes."""
        while len(self.buf) < k:
            self.sock.settimeout(max(0.01, deadline - time.time()))
            try:
                chunk = self.sock.recv(max(65536, k - len(self.buf)))
            except socket.timeout:
                raise Timeout('the page did not finish in %d s' % self.timeout)
            except OSError as e:
                raise ChromeError('the browser connection failed (%s)' % e)
            if not chunk:
                raise ChromeError('the browser closed the connection (it may have crashed on this page)')
            self.buf += chunk

    def _recv(self, deadline):
        msg = b''
        while True:
            self._fill(2, deadline)
            n, at = self.buf[1] & 0x7f, 2
            if n >= 126:
                at = 4 if n == 126 else 10
                self._fill(at, deadline)
                n = int.from_bytes(self.buf[2:at], 'big')
            self._fill(at + n, deadline)  # a frame leaves the buffer only once all of it is in
            op, fin, data = self.buf[0] & 0x0f, self.buf[0] & 0x80, bytes(self.buf[at:at + n])
            del self.buf[:at + n]
            if op == 8:
                raise ChromeError('the browser closed the connection')
            if op in (0, 1, 2):
                msg += data
                if fin:
                    return json.loads(msg.decode('utf-8'))

    def _event(self, m):
        """Keep events for wait_event; note the files that did not load."""
        meth, p = m['method'], m.get('params') or {}
        rid = p.get('requestId')
        if meth == 'Network.requestWillBeSent':
            self.urls[rid] = p.get('request', {}).get('url', '?')
        elif meth == 'Network.responseReceived':
            r = p.get('response', {})
            if r.get('status', 0) >= 400:
                self.failed.setdefault(rid, (r.get('url', '?'), str(r['status'])))
        elif meth == 'Network.loadingFailed':
            if not p.get('canceled'):
                self.failed.setdefault(rid, (self.urls.get(rid, '?'), p.get('errorText') or 'failed'))
        elif not meth.startswith('Network.'):
            self.events.append(m)

    def call(self, method, params=None, timeout=None):
        self.seq += 1
        self._send({'id': self.seq, 'method': method, 'params': params or {}})
        deadline = time.time() + (timeout or self.timeout)
        while True:
            m = self._recv(deadline)
            if m.get('id') == self.seq:
                if 'error' in m:
                    raise ChromeError('%s failed: %s' % (method, m['error'].get('message')))
                return m.get('result', {})
            if 'method' in m:
                self._event(m)

    def wait_event(self, method, timeout=None):
        deadline = time.time() + (timeout or self.timeout)
        while True:
            for i, m in enumerate(self.events):
                if m.get('method') == method:
                    return self.events.pop(i)
            m = self._recv(deadline)
            if 'method' in m:
                self._event(m)

    # ---- Page ----
    def open(self, url, width, height, scale=1):
        """Load url in a width×height viewport at `scale` device pixels per px; waits for load (at most LOAD_WAIT s,
        then takes the page as it stands and sets load_note) and web fonts, and runs entrance animations to their end.
        The layout is the viewport's width, as in a resized desktop window: a page without a viewport meta tag is not
        zoomed out the way a phone would show it (render.py says so). Below TOUCH_BELOW wide the input is touch."""
        self.call('Emulation.setDeviceMetricsOverride', {'width': width, 'height': height, 'deviceScaleFactor': scale, 'mobile': False})
        self.call('Emulation.setTouchEmulationEnabled', {'enabled': True, 'maxTouchPoints': 5} if width < TOUCH_BELOW else {'enabled': False})
        self.events, self.urls, self.failed, self.load_note = [], {}, {}, None
        r = self.call('Page.navigate', {'url': url})
        if r.get('errorText'):
            raise ChromeError('could not open %s (%s)' % (url, r['errorText']))
        wait = min(LOAD_WAIT, self.timeout)
        try:
            self.wait_event('Page.loadEventFired', wait)
        except Timeout:  # a file that never answers (a blocked font, a tracker) must not cost the whole render
            self.load_note = 'the load event did not fire in %d s; captured as it stood' % wait
            self.eval('new Promise(r => document.readyState === "loading" ? addEventListener("DOMContentLoaded", r) : r())')
        fonts = ('Promise.all([...document.fonts].filter(f => f.status === "loading").map(f => f.loaded.catch(() => 0)))'
                 if self.load_note else 'document.fonts.ready')  # ready also waits for the load event
        self.eval('document.fonts ? Promise.race([%s, new Promise(r => setTimeout(r, 10000))]).then(() => 0) : 0' % fonts)
        self.eval(FINISH)

    def eval(self, expr):
        """Evaluate a JS expression in the page, awaiting a promise; returns its JSON value."""
        r = self.call('Runtime.evaluate', {'expression': expr, 'awaitPromise': True, 'returnByValue': True})
        if 'exceptionDetails' in r:
            d = r['exceptionDetails']
            raise ChromeError('the page script failed: ' + (d.get('exception', {}).get('description') or d.get('text', '')).split('\n')[0])
        return r.get('result', {}).get('value')

    def notes(self, srv=None):
        """What the capture may lack, one 'note:' line each: a load event that never came, files that did not load."""
        out = ['note: ' + self.load_note] if self.load_note else []
        bad = sorted({(u, why) for u, why in self.failed.values() if not u.split('?')[0].endswith('/favicon.ico')})  # Chrome asks for it itself
        if bad:
            show = [(u[len(srv.base) - 1:] if srv and u.startswith(srv.base) else u[:120], why) for u, why in bad[:6]]
            out.append('note: %d file%s did not load: %s%s' % (len(bad), '' if len(bad) == 1 else 's',
                                                                ', '.join('%s (%s)' % x for x in show), ', …' if len(bad) > 6 else ''))
            if srv and any(u.startswith(srv.base) for u, _ in bad):
                out.append('note: local files are served from %s; pass --root for files outside it' % srv.root)
        return out

    def shot(self, out, width=None, height=None):
        """PNG of the viewport, or of the top width×height of the page when given (content beyond the viewport included)."""
        p = {'format': 'png'}
        if width:
            p.update(captureBeyondViewport=True, clip={'x': 0, 'y': 0, 'width': width, 'height': height, 'scale': 1})
        with open(out, 'wb') as f:
            f.write(base64.b64decode(self.call('Page.captureScreenshot', p)['data']))
        return out

    def close(self):
        try:
            if self.sock:
                self.sock.close()
        except OSError:
            pass
        if self.proc and self.proc.poll() is None:
            try:  # Chrome leaves renderer helpers behind when only its main process dies, so kill the whole tree
                if os.name == 'nt':
                    subprocess.run(['taskkill', '/F', '/T', '/PID', str(self.proc.pid)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                else:
                    os.killpg(self.proc.pid, signal.SIGKILL)
            except OSError:
                pass  # already gone
            self.proc.wait()
        if self.err:
            self.err.close()
        shutil.rmtree(self.profile, ignore_errors=True)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


def dump_dom(url, w, h, timeout=TIMEOUT):
    """The page's DOM after load, at a w×h viewport."""
    with Browser(timeout) as b:
        b.open(url, w, h)
        return b.eval('document.documentElement.outerHTML')


def screenshot(url, w, h, out, scale=1, timeout=TIMEOUT):
    """PNG of the first w×h viewport at `scale`."""
    with Browser(timeout) as b:
        b.open(url, w, h, scale)
        return b.shot(out)


def selftest():
    try:
        find()
    except ChromeError as e:
        print('skipped: ' + str(e))
        return 2
    tmp = tempfile.mkdtemp(prefix='dimeyes-selftest-')
    secret = os.path.join(os.path.dirname(tmp), 'dimeyes-selftest-outside.txt')

    def write(rel, text):
        os.makedirs(os.path.dirname(os.path.join(tmp, rel)), exist_ok=True)
        with open(os.path.join(tmp, rel), 'w', encoding='utf-8') as f:
            f.write(text)

    def status(url):
        try:
            with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(url) as r:
                return r.status
        except urllib.error.HTTPError as e:
            return e.code
    try:
        with open(secret, 'w', encoding='utf-8') as f:
            f.write('outside')
        os.mkdir(os.path.join(tmp, '.git'))  # the top of a work tree: ../ paths from pages/ resolve
        write('.env', 'SECRET=1')
        write('assets/s.css', 'p { color: rgb(1, 2, 3) }')
        write('.work/q.html', '<!doctype html><p>q</p>')
        # No <meta charset>: the server must name UTF-8, or Chrome reads windows-1252.
        write('pages/p.html', '<!doctype html><link rel="stylesheet" href="../assets/s.css"><style>body{margin:0}'
                              '@keyframes up{from{opacity:0}} #t{animation:up 30s}</style><p id=t>Ñandú ✓</p>'
                              '<img src="missing.png" alt="">')
        srv, url = serve_file(os.path.join(tmp, 'pages', 'p.html'))
        try:
            assert 'Ñandú ✓' in dump_dom(url, 400, 300)
            out = screenshot(url, 400, 300, os.path.join(tmp, 'p.png'), scale=2)
            with open(out, 'rb') as f:
                head = f.read(24)
            assert head[:8] == b'\x89PNG\r\n\x1a\n' and struct.unpack('>II', head[16:24]) == (800, 600), head
            with Browser() as b:
                b.open(url, 390, 300)
                got = b.eval('[t.textContent, getComputedStyle(t).color, getComputedStyle(t).opacity,'
                             ' matchMedia("(pointer: coarse)").matches, matchMedia("(hover: none)").matches]')
                assert got == ['Ñandú ✓', 'rgb(1, 2, 3)', '1', True, True], got
                assert b.notes(srv) == ['note: 1 file did not load: /pages/missing.png (404)',
                                        'note: local files are served from %s; pass --root for files outside it' % srv.root], b.notes(srv)
                b.open(url, 1000, 300)
                assert b.eval('matchMedia("(pointer: coarse)").matches') is False
            base = srv.base
            assert status(url) == 200 and status(base + '.work/q.html') == 404  # not on the page's own path
            for bad in ('.env', '.git/', '', 'pages/', '../' + os.path.basename(secret), '%2e%2e/' + os.path.basename(secret)):
                assert status(base + bad) == 404, bad
        finally:
            stop(srv)
        srv, url = serve_file(os.path.join(tmp, '.work', 'q.html'))  # a page inside a hidden folder is served
        try:
            assert status(url) == 200 and status(srv.base + '.env') == 404
        finally:
            stop(srv)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        os.unlink(secret)
    print('selftest ok')
    return 0


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    if sys.argv[1:] == ['--selftest']:
        try:
            sys.exit(selftest())
        except ChromeError as e:
            print('_chrome: ' + str(e), file=sys.stderr)
            sys.exit(2)
    print(__doc__.strip().split('\n\n')[0])
    print('This is a helper module; run it only with --selftest.')
    sys.exit(2)
