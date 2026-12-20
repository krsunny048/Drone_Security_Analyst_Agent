from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import json

notes=Path("PRESENTATION.md").read_text(encoding="utf-8-sig").split("## ")[1:-1]
html=Path("recorder.html").read_text(encoding="utf-8-sig").replace("NOTES_DATA",json.dumps(notes))

class Recorder(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/":
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type","text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html.encode())

if __name__=="__main__":
    print("Open http://127.0.0.1:8091 in Chrome. Press Ctrl+C to stop.",flush=True)
    HTTPServer(("127.0.0.1",8091),Recorder).serve_forever()
