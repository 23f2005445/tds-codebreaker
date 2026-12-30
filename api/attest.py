from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import json, hmac, hashlib

# Your personal attest key for Codebreaker (Q8) -- baked in as instructed
ATTEST_KEY = b"4f7343b98a75f22ad2c6af99791a1c11223759cc41c820fc73bed4a312fbd526"


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        qs = parse_qs(urlparse(self.path).query)
        nonce = qs.get("nonce", [""])[0]
        proof = hmac.new(ATTEST_KEY, nonce.encode(), hashlib.sha256).hexdigest()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps({"proof": proof}).encode())
