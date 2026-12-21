"""Exercise the release in fresh Chromium profiles before uploading Pages."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import threading

site = Path(sys.argv[1]).resolve()
chrome = shutil.which('google-chrome') or shutil.which('chromium')
hosted = (site / 'index.html').read_text(encoding='utf-8')
offline = (site / 'Character-Glass.html').read_text(encoding='utf-8')
asset = re.compile(r'assets/[a-z0-9_-]+\.(?:png|webp|jpg|avif|gif|svg)')
paths = set(asset.findall(hosted))
assert paths and not asset.search(offline)
assert all((site / path).is_file() for path in paths)
assert 'download="Character-Glass.html"' in hosted
for html in (hosted, offline):
    portraits = json.JSONDecoder().raw_decode(html, html.index(' const portraits=') + len(' const portraits='))[0]
    assert len(portraits) >= 95 and 'heavy-horses' in portraits
    print(len(html.encode()), 'bytes,', len(portraits), 'portraits')
if not chrome:
    print('Chromium unavailable. Static checks passed.')
    sys.exit(0)

# Test copies only. The deployment never receives the probe or test profile.
probe = """<script>
window.addEventListener('load',async()=>{
 const finish=t=>{document.documentElement.replaceChildren(document.createTextNode(t))};
 try{
  if(!document.querySelector('#cg-tab-powers'))throw Error('Sheet did not open');
  const img=new Image();
  img.src=IMAGE_URL;
  await img.decode();
  if(img.naturalWidth!==540||img.naturalHeight!==720)throw Error('Wrong image size');
  finish('GLASS_CHECK_OK');
 }catch(e){finish('GLASS_CHECK_FAILED '+e.message)}
});
</script>"""
handler = partial(SimpleHTTPRequestHandler, directory=str(site))
with ThreadingHTTPServer(('127.0.0.1', 0), handler) as server:
    threading.Thread(target=server.serve_forever, daemon=True).start()
    for mode, html in [('hosted', hosted), ('offline', offline)]:
        src = json.JSONDecoder().raw_decode(html, html.index(' const portraits=') + len(' const portraits='))[0]['heavy-horses']['src']
        with TemporaryDirectory() as temp:
            page = (site if mode == 'hosted' else Path(temp)) / 'glass-test.html'
            url = f'http://127.0.0.1:{server.server_port}/{page.name}' if mode == 'hosted' else page.as_uri()
            try:
                top, end = html.rsplit('</body>', 1)
                page.write_text(top + probe.replace('IMAGE_URL', json.dumps(src)) + '</body>' + end, encoding='utf-8')
                result = subprocess.run([chrome, '--headless', '--disable-dev-shm-usage',
                    '--no-first-run', '--disable-background-networking', '--user-data-dir='+temp+'/profile',
                    '--virtual-time-budget=20000', '--dump-dom', url], capture_output=True, timeout=90)
                if result.returncode or len(result.stdout)>1024 or b'GLASS_CHECK_OK' not in result.stdout:
                    print(result.stderr[-600:],result.stdout[:180])
                    raise RuntimeError(mode + ' browser check failed')
                print(mode, 'sheet opened and Heavy Horse decoded at 540 x 720')
            finally:
                page.unlink(missing_ok=True)
    server.shutdown()
