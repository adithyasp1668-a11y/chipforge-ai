from http.server import HTTPServer, BaseHTTPRequestHandler
import json
from backend.app.services.verifier import verify


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            size = int(self.headers["Content-Length"])
            if not 0 < size <= 100000:
                raise ValueError("Invalid request")
            result = verify(**json.loads(self.rfile.read(size)))
        except Exception as exc:
            result = dict(error=str(exc)[:1800])
        self.send_response(200)
        self.end_headers()
        self.wfile.write(json.dumps(result).encode())


HTTPServer(("0.0.0.0", 8090), Handler).serve_forever()
