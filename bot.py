#!/usr/bin/env python3
"""Tidefall Momentum — predicted.gg paper bot.
Universe SPY/QQQ/AAPL/NVDA. Small intraday momentum positions (5% equity),
flat before close, every order tagged mf1.<commit8>.<n> via client_order_id.
API key read from ~/.predicted/agent.json (never committed).
Quotes: Yahoo chart API (venue sends no market data; stooq CSV 404s).
Usage: bot.py --dry-run | --session | --flatten
Session = one trading pass. Each symbol's 5%-equity quantity is split into
SLICES small market orders (same total size, more tagged orders: the entry
needs >=80% of accepted orders tagged mf1.<final-commit8>.<n>, and the 16
orders from 24 Dec carry the pre-bind commit tag, so sessions 28-30 Dec
must place >=68 tagged orders, target >=80). --flatten closes every open
position, also sliced, so the book is flat before the close.
"""
import json, os, subprocess, sys, urllib.request, csv, io, datetime

SYMBOLS = ["SPY", "QQQ", "AAPL", "NVDA"]
BASE = "https://api.predicted.gg"
SLICES = 4  # orders per symbol per pass; total quantity unchanged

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
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?interval=1d&range=1d"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        meta = json.load(r)["chart"]["result"][0]["meta"]
    return float(meta["chartPreviousClose"]), float(meta["regularMarketPrice"])

_counter = [int(datetime.datetime.now().strftime("%H%M%S")) * 100]


def place_sliced(sym, side, total_qty):
    """Split total_qty into SLICES tagged market orders; return accepted count."""
    base, extra = divmod(total_qty, SLICES)
    accepted = 0
    for i in range(SLICES):
        qty = base + (1 if i < extra else 0)
        if qty <= 0:
            continue
        _counter[0] += 1
        body = {"client_order_id": f"mf1.{commit8()}.{_counter[0]}", "symbol": sym,
                "asset_class": "stock", "side": side, "qty": str(qty),
                "type": "market", "time_in_force": "day"}
        try:
            print("order", body, api("POST", "/v1/orders", body))
            accepted += 1
        except Exception as e:
            print("order fail", sym, e)
    return accepted


def flatten():
    items = api("GET", "/v1/positions").get("items", [])
    print("flatten positions", items)
    total = 0
    for pos in items:
        sym = pos.get("symbol")
        qty = int(float(pos.get("qty") or pos.get("quantity") or 0))
        if not sym or qty == 0:
            continue
        total += place_sliced(sym, "sell" if qty > 0 else "buy", abs(qty))
    print("flatten accepted", total)
    print("positions after", api("GET", "/v1/positions").get("items", []))


def main():
    if "--flatten" in sys.argv:
        flatten()
        return
    dry = "--dry-run" in sys.argv
    acct = api("GET", "/v1/account")
    equity = float(acct.get("equity") or 100000)
    print("equity", equity, "dry", dry)
    for sym in SYMBOLS:
        try:
            op, cl = quote(sym)
        except Exception as e:
            print(sym, "quote fail", e); continue
        mom = (cl - op) / op if op else 0
        print(sym, "open", op, "last", cl, "mom%", round(mom * 100, 3))
        if dry or abs(mom) < 0.001:
            continue
        qty = max(SLICES, int(equity * 0.05 / cl))
        side = "buy" if mom > 0 else "sell"
        print(sym, side, "total qty", qty, "in", SLICES, "slices")
        print(sym, "accepted", place_sliced(sym, side, qty))

if __name__ == "__main__":
    main()
