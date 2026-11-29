#!/usr/bin/env python3
"""
Lightweight static HTTP server with HTTP Range (206 Partial Content) support
so HTML5 <audio> scrubbing and click-to-seek work seamlessly in all browsers.
"""
import mimetypes
import os
import re
import socket
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else Path.cwd()
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8765


class DualStackThreadingHTTPServer(ThreadingHTTPServer):
    address_family = socket.AF_INET6
    allow_reuse_address = True

    def server_bind(self):
        self.socket.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 0)
        super().server_bind()


class RangeHTTPRequestHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def send_head(self):
        path = self.translate_path(self.path)
        if os.path.isdir(path):
            for index in ("index.html", "index.htm"):
                idx_path = os.path.join(path, index)
                if os.path.exists(idx_path):
                    path = idx_path
                    break
            else:
                return super().send_head()

        if not os.path.exists(path):
            self.send_error(404, "File not found")
            return None

        ctype = self.guess_type(path)
        if path.endswith(".mp3"):
            ctype = "audio/mpeg"
        elif path.endswith(".json"):
            ctype = "application/json; charset=utf-8"
        elif path.endswith(".html") or path.endswith(".htm"):
            ctype = "text/html; charset=utf-8"
        elif path.endswith(".js"):
            ctype = "application/javascript; charset=utf-8"
        elif path.endswith(".css"):
            ctype = "text/css; charset=utf-8"
        elif path.endswith(".svg"):
            ctype = "image/svg+xml"

        f = open(path, "rb")
        fs = os.fstat(f.fileno())
        file_len = fs.st_size
        range_header = self.headers.get("Range")

        if range_header:
            m = re.match(r"bytes=(\d*)-(\d*)", range_header)
            if m:
                start = int(m.group(1)) if m.group(1) else 0
                end = int(m.group(2)) if m.group(2) else file_len - 1
                end = min(end, file_len - 1)
                if start <= end < file_len:
                    self.send_response(206)
                    self.send_header("Content-type", ctype)
                    self.send_header("Accept-Ranges", "bytes")
                    self.send_header("Content-Range", f"bytes {start}-{end}/{file_len}")
                    self.send_header("Content-Length", str(end - start + 1))
                    self.send_header("Cache-Control", "no-cache")
                    self.end_headers()
                    f.seek(start)
                    self._range_remaining = end - start + 1
                    return f

        self._range_remaining = None
        self.send_response(200)
        self.send_header("Content-type", ctype)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(file_len))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        return f

    def copyfile(self, source, outputfile):
        rem = getattr(self, "_range_remaining", None)
        if rem is None:
            super().copyfile(source, outputfile)
            return
        bufsize = 64 * 1024
        while rem > 0:
            chunk = source.read(min(bufsize, rem))
            if not chunk:
                break
            outputfile.write(chunk)
            rem -= len(chunk)

    def log_message(self, format, *args):
        print(f"[HTTP] {self.address_string()} - {format % args}", flush=True)


if __name__ == "__main__":
    try:
        server = DualStackThreadingHTTPServer(("::", PORT), RangeHTTPRequestHandler)
    except OSError:
        server = ThreadingHTTPServer(("0.0.0.0", PORT), RangeHTTPRequestHandler)
    print(f"InsightCast server listening on http://localhost:{PORT} (IPv4+IPv6) serving {ROOT}", flush=True)
    server.serve_forever()
