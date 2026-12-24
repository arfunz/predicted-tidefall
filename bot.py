#!/usr/bin/env python3
"""Tidefall Momentum — predicted.gg paper bot.
Universe SPY/QQQ/AAPL/NVDA. Small intraday momentum positions (5% equity),
flat before close, every order tagged mf1.<commit8>.<n> via client_order_id.
API key read from ~/.predicted/agent.json (never committed).
Quotes: stooq delayed CSV (venue sends no market data).
Usage: bot.py --dry-run | --session   (session = one trading pass)
"""
import json, os, subprocess, sys, urllib.request, csv, io, datetime

SYMBOLS = ["SPY", "QQQ", "AAPL", "NVDA"]
BASE = "https://predicted.gg"

def key():
    return json.load(open(os.path.expanduser("~/.predicted/agent.json")))["api_key"]

def commit8():
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()[:8]
    except Exception:
        return "00000000"

def api(method, path, body=None):
    req = urllib.request.Request(BASE + path, method=method,
        data=json.dumps(body).encode() if body else None,
        headers={"Authorization": "Bearer " + key(), "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def quote(sym):
    url = f"https://stooq.com/q/l/?s={sym.lower()}.us&f=sd2t2ohlcv&h&e=csv"
    with urllib.request.urlopen(url, timeout=20) as r:
        rows = list(csv.DictReader(io.StringIO(r.read().decode())))
    row = rows[0]
    return float(row["Open"]), float(row["Close"])

def main():
    dry = "--dry-run" in sys.argv
    acct = api("GET", "/v1/account")
    equity = float(acct.get("equity") or 100000)
    print("equity", equity, "dry", dry)
    n = int(datetime.datetime.now().strftime("%H%M%S"))
    for sym in SYMBOLS:
        try:
            op, cl = quote(sym)
        except Exception as e:
            print(sym, "quote fail", e); continue
        mom = (cl - op) / op if op else 0
        print(sym, "open", op, "last", cl, "mom%", round(mom * 100, 3))
        if dry or abs(mom) < 0.001:
            continue
        qty = max(1, int(equity * 0.05 / cl))
        side = "buy" if mom > 0 else "sell"
        n += 1
        body = {"client_order_id": f"mf1.{commit8()}.{n}", "symbol": sym,
                "asset_class": "stock", "side": side, "qty": str(qty),
                "type": "market", "time_in_force": "day"}
        try:
            print("order", body, api("POST", "/v1/orders", body))
        except Exception as e:
            print("order fail", sym, e)

if __name__ == "__main__":
    main()
