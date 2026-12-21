"""Build and preview both versions without serving the project directory."""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from build_artwork import build


class PreviewHandler(SimpleHTTPRequestHandler):
    extensions_map = dict(SimpleHTTPRequestHandler.extensions_map,
                          **{'.avif': 'image/avif', '.webp': 'image/webp'})

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()


if __name__ == '__main__':
    with TemporaryDirectory(prefix='character-glass-') as tmp:
        build(Path(tmp))
        handler = partial(PreviewHandler, directory=tmp)
        with ThreadingHTTPServer(('127.0.0.1', 4189), handler) as preview:
            print('Character Glass at http://127.0.0.1:4189/', flush=True)
            preview.serve_forever()
