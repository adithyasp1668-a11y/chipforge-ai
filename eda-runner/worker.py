from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import os
import secrets

from backend.app.services.verifier import verify

SECRET = os.getenv("WORKER_SECRET", "")
PORT = int(os.getenv("PORT", "8090"))

if not SECRET:
    raise RuntimeError("WORKER_SECRET is required")


class Handler(BaseHTTPRequestHandler):

    def respond(self, status, data):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            self.respond(200, {
                "status": "healthy",
                "service": "ChipForge EDA Runner"
            })
        else:
            self.respond(404, {"error": "Not found"})

    def do_POST(self):
        if self.path != "/verify":
            self.respond(404, {"error": "Not found"})
            return

        provided = self.headers.get("X-Worker-Secret", "")

        if not secrets.compare_digest(
            provided.encode(), SECRET.encode()
        ):
            self.respond(401, {"error": "Unauthorized"})
            return

        try:
            size = int(self.headers.get("Content-Length", 0))

            if not 0 < size <= 100000:
                self.respond(400, {"error": "Invalid request size"})
                return

            data = json.loads(self.rfile.read(size))

            result = verify(
                name=data["name"],
                code=data["code"]
            )

            self.respond(200, result)

        except (ValueError, KeyError, TypeError) as exc:
            self.respond(400, {"error": str(exc)[:1000]})

        except Exception:
            self.respond(500, {
                "error": "Verification failed"
            })


print(f"ChipForge EDA Runner started on port {PORT}", flush=True)

HTTPServer(("0.0.0.0", PORT), Handler).serve_forever()