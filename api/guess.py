from http.server import BaseHTTPRequestHandler
import json, itertools

PERMS = list(itertools.permutations(range(10), 4))
MASK = {p: sum(1 << d for d in p) for p in PERMS}


def feedback(guess, secret):
    bulls = sum(1 for i in range(4) if guess[i] == secret[i])
    common = bin(MASK[guess] & MASK[secret]).count("1")
    return bulls, common - bulls


def consistent(cands, g, b, c):
    out = []
    for cand in cands:
        bb, cc = feedback(g, cand)
        if bb == b and cc == c:
            out.append(cand)
    return out


def next_guess(history):
    if not history:
        return (0, 1, 2, 3)
    cands = PERMS
    for g, b, c in history:
        cands = consistent(cands, tuple(g), b, c)
        if not cands:
            # inconsistent history (shouldn't happen) -- fall back
            cands = PERMS
    if len(cands) == 1:
        return cands[0]
    best_guess, best_worst = None, None
    for guess in cands:
        buckets = {}
        for cand in cands:
            key = feedback(guess, cand)
            buckets[key] = buckets.get(key, 0) + 1
        worst = max(buckets.values())
        if best_worst is None or worst < best_worst:
            best_worst, best_guess = worst, guess
    return best_guess


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)
        try:
            payload = json.loads(body or b"{}")
        except Exception:
            payload = {}
        history_in = payload.get("history", []) or []
        history = [(h["guess"], h["bulls"], h["cows"]) for h in history_in]
        guess = list(next_guess(history))
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps({"guess": guess}).encode())

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
