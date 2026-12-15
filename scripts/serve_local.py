"""Preview the standalone app on loopback."""

from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit


PROJECT = Path(__file__).resolve().parent.parent


class PreviewHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if urlsplit(self.path).path not in ("/", "/index.html"):
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        with (PROJECT / "index.html").open("rb") as source:
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(source.seek(0, 2)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            source.seek(0)
            while chunk := source.read(1024 * 1024):
                self.wfile.write(chunk)


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 4189), PreviewHandler) as preview:
        print("Character Glass at http://127.0.0.1:4189/", flush=True)
        preview.serve_forever()
