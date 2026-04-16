from http.server import HTTPServer, BaseHTTPRequestHandler
import json
from datetime import datetime


TASKS = [
    {"id": 1, "title": "Aprender Python", "done": True},
    {"id": 2, "title": "Probar integración Claude-GitHub", "done": False},
    {"id": 3, "title": "Construir algo genial", "done": False},
]


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            body = b"Hola desde demo-claude-github!"
            content_type = "text/plain"
        elif self.path == "/tasks":
            body = json.dumps(TASKS, ensure_ascii=False).encode()
            content_type = "application/json"
        elif self.path == "/health":
            body = json.dumps({"status": "ok"}).encode()
            content_type = "application/json"
        elif self.path == "/time":
            current_time = datetime.now().isoformat()
            body = json.dumps({"current_time": current_time}, ensure_ascii=False).encode()
            content_type = "application/json"
        else:
            self.send_response(404)
            self.end_headers()
            return

        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        print(f"[{self.address_string()}] {format % args}")


if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", 8000), Handler)
    print("Servidor corriendo en http://localhost:8000")
    server.serve_forever()
