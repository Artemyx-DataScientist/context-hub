"""Local HTTP JSON-RPC-like server exposing Context Hub methods.

Stdlib only. Requires a shared-secret token via X-Hub-Token header,
read from the CONTEXT_HUB_TOKEN environment variable.
"""
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer

from context_hub import Project, validate_slug

ROOT = os.path.join(os.path.dirname(__file__), "..", "projects")
TOKEN = os.environ.get("CONTEXT_HUB_TOKEN", "")


def get_project(slug):
    validate_slug(slug)
    return Project(ROOT, slug)


class Handler(BaseHTTPRequestHandler):
    def _reply(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, X-Hub-Token")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self._reply({})

    def _check_auth(self):
        if not TOKEN:
            return True
        return self.headers.get("X-Hub-Token") == TOKEN

    def do_POST(self):
        if not self._check_auth():
            return self._reply({"error": "unauthorized"}, 401)
        try:
            length = int(self.headers.get("Content-Length", 0))
            req = json.loads(self.rfile.read(length) or b"{}")
        except Exception as e:
            return self._reply({"error": f"bad request: {e}"}, 400)

        method, p = req.get("method"), req.get("params", {})
        try:
            prj = get_project(p["project"])
            if method == "book.propose_change":
                r = prj.add(p.get("collection", "decisions"), p["title"], p["body"],
                            author=p.get("author", "agent"), sources=p.get("sources"),
                            status="proposed")
            elif method == "book.accept_change":
                r = prj.set_status(p["collection"], p["id"], "accepted")
            elif method == "book.reject_change":
                r = prj.set_status(p["collection"], p["id"], "rejected")
            elif method == "book.add_research":
                r = prj.add("research", p["title"], p["body"],
                            author=p.get("author", "agent"), sources=p.get("sources"))
            elif method == "book.log_session":
                r = prj.add("sessions", p["title"], p["body"],
                            author=p.get("author", "human"), status="accepted")
            elif method == "book.build_context_pack":
                r = {"context_pack": prj.context_pack(p.get("max_chars", 4000))}
            elif method == "book.list_open_questions":
                r = prj.state()["open_questions"]
            elif method == "project.get_state":
                r = prj.state()
            else:
                return self._reply({"error": f"unknown method: {method}"}, 400)
            self._reply({"result": r})
        except Exception as e:
            self._reply({"error": str(e)}, 500)


if __name__ == "__main__":
    print("Context Hub listening on http://127.0.0.1:8787")
    if not TOKEN:
        print("WARNING: CONTEXT_HUB_TOKEN is not set, server is unauthenticated")
    HTTPServer(("127.0.0.1", 8787), Handler).serve_forever()
