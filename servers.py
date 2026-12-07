"""Measurement proxy (port 30003 -> llama.cpp 30002) and mock department endpoints (port 30010).

Every LLM call that passes the proxy is written to logs/calls.jsonl with the current run tag,
token usage and wall time. Every POST to a mock department goes to logs/posts.jsonl.
Set the tag with: POST http://127.0.0.1:30003/_tag  {"tag": "A-07"}
"""
import http.client
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

UPSTREAM = ("127.0.0.1", 30002)
LOGS = Path(__file__).parent / "logs"
LOGS.mkdir(exist_ok=True)
STATE = {"tag": "untagged"}
LOCK = threading.Lock()


def append(name, rec):
    with LOCK, open(LOGS / name, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def usage_from(body: bytes):
    """Collect usage and timings from a JSON body or an SSE stream."""
    out = {"input_tokens": 0, "output_tokens": 0, "cache_read_input_tokens": 0, "prompt_n": 0, "cache_n": 0, "predicted_n": 0}

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in out and isinstance(v, (int, float)):
                    out[k] = max(out[k], int(v))
                else:
                    walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    text = body.decode("utf-8", "replace")
    chunks = [l[5:].strip() for l in text.splitlines() if l.startswith("data:")] or [text]
    for c in chunks:
        try:
            walk(json.loads(c))
        except Exception:
            pass
    return out


class Proxy(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def _forward(self):
        n = int(self.headers.get("content-length") or 0)
        body = self.rfile.read(n) if n else b""
        if self.path == "/_tag":
            STATE["tag"] = json.loads(body)["tag"]
            return self._reply(200, b"{}", "application/json")
        req = {}
        try:
            req = json.loads(body) if body else {}
        except Exception:
            pass
        # The server runs with reasoning off; Claude Code asks for thinking, which the chat template rejects.
        # Same reasoning mode for A, B and C: drop Claude Code's thinking/effort fields.
        if isinstance(req, dict) and any(k in req for k in ("thinking", "output_config", "context_management")):
            for k in ("thinking", "output_config", "context_management"):
                req.pop(k, None)
            body = json.dumps(req).encode()
        t0 = time.perf_counter()
        conn = http.client.HTTPConnection(*UPSTREAM, timeout=600)
        headers = {k: v for k, v in self.headers.items() if k.lower() not in ("host", "content-length", "accept-encoding")}
        conn.request(self.command, self.path, body=body, headers=headers)
        resp = conn.getresponse()
        data = resp.read()
        ms = (time.perf_counter() - t0) * 1000
        ctype = resp.getheader("content-type", "application/json")
        if resp.status >= 400:
            (LOGS / "last_error_request.json").write_bytes(body)
            (LOGS / "last_error_response.txt").write_bytes(data)
        if ("messages" in self.path or "chat/completions" in self.path) and self.command == "POST" and "count_tokens" not in self.path:
            u = usage_from(data)
            append("calls.jsonl", {
                "tag": STATE["tag"], "path": self.path, "status": resp.status, "ms": round(ms),
                "stream": bool(req.get("stream")), "n_tools": len(req.get("tools") or []),
                "n_messages": len(req.get("messages") or []),
                "system_chars": len(json.dumps(req.get("system", ""), ensure_ascii=False)),
                **u,
            })
        self._reply(resp.status, data, ctype)

    def _reply(self, status, data, ctype):
        self.send_response(status)
        self.send_header("content-type", ctype)
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    do_POST = do_GET = _forward


class Mock(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def do_POST(self):
        n = int(self.headers.get("content-length") or 0)
        body = self.rfile.read(n).decode("utf-8", "replace")
        append("posts.jsonl", {"tag": STATE["tag"], "path": self.path, "body": body[:500]})
        known = self.path.rstrip("/") in {f"/birim/{k}" for k in ("fatura", "kargo", "teknik", "iade", "hesap")}
        data = json.dumps({"ok": known, "ticket": int(time.time() * 1000) % 100000}).encode()
        self.send_response(200 if known else 404)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    threading.Thread(target=ThreadingHTTPServer(("127.0.0.1", 30010), Mock).serve_forever, daemon=True).start()
    print("proxy :30003 -> :30002, mock departments :30010", flush=True)
    ThreadingHTTPServer(("127.0.0.1", 30003), Proxy).serve_forever()
