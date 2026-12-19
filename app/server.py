#!/usr/bin/env python3
"""SubnetPulse server — Python stdlib only, zero dependencies, zero cost core.

Live data:
  SN19 blockmachine keyless RPC  https://rpc.blockmachine.io (60 RU/min/IP)
  Taoswap free API               https://api.taoswap.org     (no key/account)
Optional, env-gated, never called without a user-supplied key:
  CHUTES_API_KEY   -> SN64 inference brief
  DESEARCH_API_KEY -> SN22 research context
Mock mode: MOCK=1 (bundled fixtures, fully offline demo).
"""
import json
import os
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs

from scoring import rank_subnets, template_brief

HERE = Path(__file__).parent
MOCK = os.environ.get("MOCK") == "1"
CACHE = {}

FIXTURES = [
    {"netuid": 64, "name": "Chutes", "price_tao": 0.053, "emission_share": 0.041,
     "volume_24h_tao": 820, "liquidity_tao": 42000, "validators": 48,
     "momentum_7d": 0.18, "dereg_rank_distance": 90},
    {"netuid": 19, "name": "blockmachine", "price_tao": 0.021, "emission_share": 0.012,
     "volume_24h_tao": 140, "liquidity_tao": 9000, "validators": 32,
     "momentum_7d": 0.04, "dereg_rank_distance": 70},
    {"netuid": 22, "name": "Desearch", "price_tao": 0.008, "emission_share": 0.006,
     "volume_24h_tao": 35, "liquidity_tao": 2600, "validators": 21,
     "momentum_7d": -0.09, "dereg_rank_distance": 40},
    {"netuid": 999, "name": "ExampleFragile", "price_tao": 0.0004, "emission_share": 0.0002,
     "volume_24h_tao": 0.4, "liquidity_tao": 18, "validators": 3,
     "momentum_7d": -0.42, "dereg_rank_distance": 2},
]


def cached(key, ttl, fn):
    now = time.time()
    if key in CACHE and now - CACHE[key][0] < ttl:
        return CACHE[key][1]
    value = fn()
    CACHE[key] = (now, value)
    return value


def http_json(url, payload=None, headers=None, timeout=12):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, headers={
        "Content-Type": "application/json", "User-Agent": "SubnetPulse/0.1",
        **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def sn19_pulse():
    if MOCK:
        return {"source": "mock", "subnet": "SN19 blockmachine",
                "finalized_head": "0xMOCK", "health": {"peers": 42, "isSyncing": False}}
    head = http_json("https://rpc.blockmachine.io",
                     {"jsonrpc": "2.0", "method": "chain_getFinalizedHead",
                      "params": [], "id": 1})
    health = http_json("https://rpc.blockmachine.io",
                       {"jsonrpc": "2.0", "method": "system_health",
                        "params": [], "id": 2})
    return {"source": "live SN19 blockmachine (keyless)",
            "finalized_head": head.get("result"), "health": health.get("result")}


def fetch_subnets():
    if MOCK:
        return {"source": "mock fixtures", "subnets": rank_subnets(FIXTURES)}
    raw = http_json("https://api.taoswap.org/v2/subnets/")
    rows = raw if isinstance(raw, list) else raw.get("results") or []
    norm = []
    for r in rows:
        if not r.get("id"):  # skip root subnet 0
            continue
        dereg = r.get("dereg") or {}
        mom = r.get("price_evolution_d_7")  # percent, e.g. -5.77
        norm.append({
            "netuid": r.get("id"), "name": r.get("name"),
            "price_tao": r.get("price"),
            "emission_share": (r.get("emission_percent") or 0) / 100,
            "volume_24h_tao": r.get("volume_24h"),
            "liquidity_tao": r.get("root_in_pool"),
            # nakamoto coefficient = decentralization proxy for validator score
            "validators": r.get("nakamoto_coefficient"),
            "momentum_7d": None if mom is None else mom / 100,
            "dereg_rank_distance": dereg.get("prune_rank"),
            "dereg_risk": dereg.get("risk_level"),
        })
    return {"source": "live Taoswap free API (no key)", "subnets": rank_subnets(norm)}


def brief(netuid):
    data = cached("subnets", 120, fetch_subnets)
    match = next((s for s in data["subnets"] if s["netuid"] == netuid), None)
    if not match:
        return {"error": f"netuid {netuid} not found"}
    key = os.environ.get("CHUTES_API_KEY")
    if key and not MOCK:  # SN64 adapter: only with a user-supplied key
        try:
            out = http_json("https://llm.chutes.ai/v1/chat/completions", {
                "model": os.environ.get("CHUTES_MODEL", "deepseek-ai/DeepSeek-V3.2"),
                "messages": [{"role": "user", "content":
                              "One plain-English paragraph, analytics only, no advice: "
                              + template_brief(match)}],
                "max_tokens": 160},
                headers={"Authorization": f"Bearer {key}"})
            return {"source": "SN64 Chutes inference",
                    "brief": out["choices"][0]["message"]["content"]}
        except Exception as e:  # fall back, never break the demo
            return {"source": f"template (SN64 call failed: {e})",
                    "brief": template_brief(match)}
    return {"source": "template (set CHUTES_API_KEY for SN64 brief)",
            "brief": template_brief(match)}


class Handler(BaseHTTPRequestHandler):
    def _send(self, body, ctype="application/json"):
        raw = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        u = urlparse(self.path)
        try:
            if u.path == "/":
                self._send((HERE / "index.html").read_bytes(), "text/html; charset=utf-8")
            elif u.path == "/api/pulse":
                self._send(cached("pulse", 30, sn19_pulse))
            elif u.path == "/api/subnets":
                self._send(cached("subnets", 120, fetch_subnets))
            elif u.path == "/api/brief":
                self._send(brief(int(parse_qs(u.query)["netuid"][0])))
            else:
                self.send_error(404)
        except Exception as e:
            self._send({"error": str(e), "hint": "try MOCK=1 for offline demo"})

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8787"))
    print(f"SubnetPulse on http://localhost:{port}  mock={MOCK}")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
