import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import estimate, label
from .catalog import ITEMS

WEB = Path(__file__).resolve().parent.parent / "web"
PAGES = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript")}
HOSTS = ("127.0.0.1", "localhost")


def scope(body, labeller=label.union):
    sents = label.sentences(str(body.get("idea", "")))
    if not 0 < len(sents) <= 40:
        raise ValueError("write between 1 and 40 sentences")
    labels = body.get("labels")
    if labels is None:
        labels = labeller(sents)
    elif len(labels) != len(sents):
        raise ValueError("labels do not match the idea")
    result = estimate.build(sents, labels, body.get("added", []), body.get("removed", []))
    result["labels"] = labels
    result["markdown"] = estimate.markdown(result)
    result["catalog"] = [{"id": i, "name": v["name"]} for i, v in ITEMS.items()]
    return result


class Handler(BaseHTTPRequestHandler):
    def _send(self, status, kind, data):
        self.send_response(status)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'unsafe-inline'")
        self.end_headers()
        self.wfile.write(data)

    def _json(self, status, value):
        self._send(status, "application/json", json.dumps(value).encode())

    def _local(self):
        # Refuses DNS rebinding: another site's name pointed at this machine.
        return self.headers.get("Host", "").rsplit(":", 1)[0] in HOSTS

    def do_GET(self):
        if not self._local() or self.path not in PAGES:
            return self._json(404, {"error": "not found"})
        name, kind = PAGES[self.path]
        self._send(200, kind, (WEB / name).read_bytes())

    def do_POST(self):
        if not self._local() or self.path != "/scope":
            return self._json(404, {"error": "not found"})
        if self.headers.get("Content-Type") != "application/json":
            return self._json(415, {"error": "send JSON"})
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= 20_000:
                raise ValueError("request is empty or too large")
            self._json(200, scope(json.loads(self.rfile.read(size))))
        except (ValueError, TypeError, AttributeError) as e:
            self._json(400, {"error": str(e)})
        except OSError:
            self._json(503, {"error": "Ollama is not reachable"})


if __name__ == "__main__":
    print("http://127.0.0.1:8766")
    ThreadingHTTPServer(("127.0.0.1", 8766), Handler).serve_forever()
