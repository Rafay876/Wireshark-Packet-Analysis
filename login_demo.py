"""Tiny plain-HTTP login page for a Wireshark lab. Local use only, fake credentials only.

Run:   python login_demo.py
Open:  http://127.0.0.1:8080
It only listens on 127.0.0.1, so nothing outside your own PC can reach it.
It does not check or store anything: it just shows the form and echoes what it received.
"""
from http.server import BaseHTTPRequestHandler, HTTPServer

FORM = b"""<!doctype html><title>Demo login</title>
<h2>Demo login (plain HTTP)</h2>
<form method="POST" action="/login">
  <p>Username: <input name="username"></p>
  <p>Password: <input name="password" type="password"></p>
  <button>Log in</button>
</form>"""


class Handler(BaseHTTPRequestHandler):
    def _send(self, body, code=200):
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self._send(FORM)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        data = self.rfile.read(length).decode()
        print("Server received:", data)
        self._send(b"<h2>Login received</h2><p>Check Wireshark: this was sent in plain text.</p>")

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print("Listening on http://127.0.0.1:8080  (Ctrl+C to stop)")
    HTTPServer(("127.0.0.1", 8080), Handler).serve_forever()
