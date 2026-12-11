#!/usr/bin/env python3
"""Print paper/<lang>/paper.html to paper/<lang>/paper.pdf with Firefox (W3C WebDriver print).

Standalone: Python standard library only, no Selenium and no project helper. Requirements:
Firefox and geckodriver (on PATH, /snap/bin, or set GECKODRIVER=/path/to/geckodriver). The script
  * serves the package directory on a random loopback port for the duration of the run,
  * starts geckodriver on another random loopback port with a temporary, throw-away profile,
  * opens each paper headless, waits for fonts, and prints A4 portrait with backgrounds and no
    page margins (the stylesheet sets its own @page margins),
  * stops both processes and deletes the profile, also on errors.
Usage:  python3 -B print_pdf.py [pl] [en] [--out DIR]
        --out DIR writes DIR/<lang>.pdf instead of paper/<lang>/paper.pdf.
Different Firefox versions and fonts produce different PDF bytes; compare content, not bytes.
"""
import base64, functools, json, os, shutil, signal, socket, subprocess, sys, tempfile, threading, time
import urllib.error, urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PROD = Path(__file__).resolve().parents[2]

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def free_port():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0)); return s.getsockname()[1]

class Driver:
    def __init__(self):
        exe = (os.environ.get('GECKODRIVER') or shutil.which('geckodriver')
               or next((c for c in ('/snap/bin/geckodriver', '/usr/local/bin/geckodriver') if os.access(c, os.X_OK)), None))
        if not exe: raise SystemExit('geckodriver not found (install it or set GECKODRIVER)')
        self.proc = self.sid = self.profile = None
        try: self._start(exe)
        except BaseException:
            self.close(); raise

    def _start(self, exe):
        snap = Path.home() / 'snap/firefox/common'          # snap Firefox can only read profiles here
        self.profile = Path(tempfile.mkdtemp(prefix='kaskada-print-', dir=snap if snap.is_dir() else None))
        self.url = f'http://127.0.0.1:{free_port()}'
        env = {**os.environ, 'MOZ_HEADLESS': '1'}
        self.proc = subprocess.Popen([exe, '--host', '127.0.0.1', '--port', self.url.rsplit(':', 1)[1],
                                      '--profile-root', str(self.profile)], env=env,
                                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            if self.proc.poll() is not None: raise RuntimeError('geckodriver exited')
            try:
                if self.call('GET', '/status', timeout=0.5).get('ready'): break
            except (OSError, ValueError, RuntimeError): time.sleep(0.15)
        else: raise TimeoutError('geckodriver not ready')
        caps = {'capabilities': {'alwaysMatch': {'browserName': 'firefox',
                'moz:firefoxOptions': {'args': ['-headless'], 'prefs': {'toolkit.telemetry.enabled': False}}}}}
        self.sid = self.call('POST', '/session', caps, timeout=60)['sessionId']

    def call(self, method, path, data=None, timeout=30):
        req = urllib.request.Request(self.url + path, method=method, headers={'Content-Type': 'application/json'},
                                     data=json.dumps(data).encode() if data is not None else None)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as f: return json.load(f)['value']
        except urllib.error.HTTPError as e:
            raise RuntimeError(f'WebDriver {e.code}: {e.read(300).decode(errors="replace")}') from e

    def close(self):
        if self.sid:
            try: self.call('DELETE', f'/session/{self.sid}', timeout=10)
            except Exception: pass
        if self.proc and self.proc.poll() is None:
            try: os.killpg(self.proc.pid, signal.SIGTERM); self.proc.wait(5)
            except (ProcessLookupError, subprocess.TimeoutExpired):
                try: os.killpg(self.proc.pid, signal.SIGKILL)
                except ProcessLookupError: pass
                self.proc.wait()
        if self.profile: shutil.rmtree(self.profile, ignore_errors=True)

def main(argv):
    langs = [a for a in argv if a in ('pl', 'en')] or ['pl', 'en']
    out = Path(argv[argv.index('--out') + 1]).resolve() if '--out' in argv else None
    server = ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(PROD)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    drv = None
    try:
        drv = Driver()
        for lang in langs:
            drv.call('POST', f'/session/{drv.sid}/url', {'url': f'http://127.0.0.1:{server.server_port}/paper/{lang}/paper.html'}, timeout=60)
            drv.call('POST', f'/session/{drv.sid}/execute/async',
                     {'script': '''
                         const done = arguments[0];
                         // Relative package paths appear as text. Firefox would embed
                         // the temporary loopback server address in PDF annotations.
                         for (const link of document.querySelectorAll('a[href]')) {
                             const href = link.getAttribute('href');
                             if (link.origin === location.origin && !href.startsWith('#')) {
                                 link.removeAttribute('href');
                             }
                         }
                         document.fonts.ready.then(() => done(true));
                     ''', 'args': []}, timeout=60)
            pdf = base64.b64decode(drv.call('POST', f'/session/{drv.sid}/print', {
                'background': True, 'orientation': 'portrait', 'page': {'width': 21.0, 'height': 29.7},
                'margin': {'top': 0, 'bottom': 0, 'left': 0, 'right': 0}, 'shrinkToFit': False}, timeout=300))
            assert pdf[:5] == b'%PDF-', 'not a PDF'
            target = (out / f'{lang}.pdf') if out else PROD / 'paper' / lang / 'paper.pdf'
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(pdf)
            print('pdf', lang, target, len(pdf))
    finally:
        if drv: drv.close()
        server.shutdown(); server.server_close()

if __name__ == '__main__':
    main(sys.argv[1:])
