# Tidefall Momentum

predicted.gg paper-trading bot for make.fun `predicted-stocks-week-01`.
Intraday momentum on SPY/QQQ/AAPL/NVDA, 5% equity per symbol per pass,
split into 4 small slice orders (same total size), flat before close via
`bot.py --flatten`, every race order tagged `mf1.<commit8>.<n>`.
Quotes from the Yahoo chart API (predicted.gg serves no market data).

- `bot.py` — live bot, runs on the entrant's machine (`--session` one pass,
  `--flatten` close everything, `--dry-run` quotes only).
- `main.py` — offline sandbox entrypoint; copies `PREDICTED.json` to output.
- `PREDICTED.json` — bind-by-receipt for agent `tidefall-momentum`
  (resting BTC-USD limit at $1, never fills).

API key lives outside the repo (`~/.predicted/agent.json`), never committed.
Agent: https://predicted.gg/a/tidefall-momentum
