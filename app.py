"""Local HTTP service. No dependencies or API keys required."""
import argparse
import json
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError
from commerce import run_tool, ai_prompt

ROOT = Path(__file__).resolve().parent / "static"
OLLAMA = "http://127.0.0.1:11434"
MAX_BODY = 32768

def ollama_json(path, payload=None, timeout=5):
    body = None if payload is None else json.dumps(payload).encode()
    req = Request(OLLAMA + path, data=body, headers={"Content-Type": "application/json"})
    with urlopen(req, timeout=timeout) as response:
        return json.load(response)

def generate(tool, data, model):
    if not isinstance(model, str) or not re.fullmatch(r"[a-zA-Z0-9_./:-]{1,150}", model) or model.lower().endswith(("-cloud", ":cloud")):
        raise ValueError("Choose a valid installed model.")
    result = ollama_json("/api/generate", {
        "model": model, "prompt": ai_prompt(tool, data),
        "stream": False, "options": {"num_predict": 650, "temperature": 0.4}
    }, timeout=180)
    output = result.get("response")
    if not isinstance(output, str) or not output.strip():
        raise ValueError("The local model returned no text.")
    return output

class Handler(BaseHTTPRequestHandler):
    def send(self, status, body, mime):
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self'; script-src 'self'; connect-src 'self'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(body)
    def json(self, status, data):
        self.send(status, json.dumps(data).encode(), "application/json; charset=utf-8")
    def local(self):
        host = self.headers.get("Host", "").split(":")[0]
        if host not in ("127.0.0.1", "localhost"):
            self.json(403, {"error":"Local access only."})
            return False
        return True
    def do_GET(self):
        if not self.local(): return
        if self.path == "/api/status":
            try:
                models = [m["name"] for m in ollama_json("/api/tags").get("models", [])
                          if "name" in m and not m.get("remote_host") and not m["name"].lower().endswith(("-cloud", ":cloud"))]
                self.json(200, {"connected":True, "models": models})
            except (OSError, ValueError, URLError):
                self.json(200, {"connected":False, "models":[]})
            return
        files = {"/":("index.html","text/html"), "/style.css":("style.css","text/css"), "/app.js":("app.js","text/javascript"), "/favicon.svg":("favicon.svg","image/svg+xml")}
        if self.path not in files:
            self.json(404, {"error":"Not found."}); return
        name, mime = files[self.path]
        self.send(200, (ROOT / name).read_bytes(), mime+"; charset=utf-8")
    def do_POST(self):
        if not self.local(): return
        if self.path != "/api/run":
            self.json(404, {"error":"Not found."}); return
        origin = self.headers.get("Origin")
        if origin and origin != "http://" + self.headers.get("Host", ""):
            self.json(403, {"error":"Invalid origin."}); return
        if self.headers.get_content_type() != "application/json":
            self.json(415, {"error":"Use application/json."}); return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= MAX_BODY:
                self.json(413, {"error":"Request size is invalid."}); return
            req = json.loads(self.rfile.read(length))
            if not isinstance(req, dict): raise ValueError("Expected a JSON object.")
            tool, data = req.get("tool"), req.get("data", {})
            if not isinstance(tool, str): raise ValueError("Choose a tool.")
            output = run_tool(tool, data)
            mode = "offline"
            if req.get("ai") is True and tool != "margin":
                output = generate(tool, data, req.get("model", ""))
                mode = "ollama"
            self.json(200, {"output":output, "mode":mode})
        except (ValueError, TypeError) as e:
            self.json(400, {"error":str(e)})
        except (OSError, URLError):
            self.json(503, {"error":"Local Ollama request failed. Check Ollama and your model, or use offline mode."})

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--port", type=int, default=8765)
    args = p.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print(f"OpenCommerce AI: http://127.0.0.1:{args.port}", flush=True)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()
