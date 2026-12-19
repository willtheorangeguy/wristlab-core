"""Run behind local test HTTPS proxy with the synthetic fixture token."""
from http.server import BaseHTTPRequestHandler, HTTPServer
import time,json
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.headers.get("Authorization")!="Bearer synthetic-fixture-only":
            return self.send_error(401)
        row=dict(name="Example",value="42%",info="Test fixture",bad=False,id="test",points=[10,40,30,90])
        self.send_response(200)
        self.send_header("Content-Type","application/json")
        self.end_headers()
        self.wfile.write(json.dumps(dict(time=int(time.time()),offset=0,total=1,rows=[row],title="Demo")).encode())
HTTPServer(("127.0.0.1",9090),Handler).serve_forever()
