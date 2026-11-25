"""Issue #7 test page: ask one question, get an answer from an AI model
through the Fly.io OpenRouter connector. No API key lives on this Sprite.

Run on a Sprite as a service on port 8080 (the port Sprites route web traffic to)."""
import html
import json
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

MODEL = "openai/gpt-4o-mini"


def gateway_url():
    """Find this Sprite's OpenRouter connector address (it differs per account)."""
    with urllib.request.urlopen("https://api.sprites.dev/v1/gateway/list", timeout=30) as r:
        conns = json.load(r)["connections"]
    base = next(c["gateway_base_url"] for c in conns if c["provider"] == "openrouter")
    return base + "/v1/chat/completions"


GATEWAY = gateway_url()

PAGE = """<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Return of the Remote - test</title>
<style>body{{font-family:system-ui;max-width:600px;margin:40px auto;padding:0 16px}}
input{{width:100%;padding:8px;font-size:16px}}button{{margin-top:8px;padding:8px 16px;font-size:16px}}
.a{{background:#f2f2f2;padding:12px;border-radius:8px;margin-top:16px;white-space:pre-wrap}}</style></head>
<body><h1>Return of the Remote</h1><p>Test page: ask one question.</p>
<form method="get"><input name="q" value="{q}" placeholder="Where do remotes usually hide?" autofocus>
<button>Ask</button></form>{answer}</body></html>"""


def ask(question):
    body = json.dumps({"model": MODEL, "max_tokens": 300,
                       "messages": [{"role": "user", "content": question}]}).encode()
    req = urllib.request.Request(GATEWAY, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)["choices"][0]["message"]["content"]


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query).get("q", [""])[0].strip()
        answer = ""
        if q:
            try:
                answer = '<div class="a">' + html.escape(ask(q)) + "</div>"
            except Exception as e:
                answer = '<div class="a">Something went wrong: ' + html.escape(str(e)) + "</div>"
        out = PAGE.format(q=html.escape(q), answer=answer).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(out)


HTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
