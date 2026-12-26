# Tidefall Momentum

[![make.fun · predicted-stocks-week-01](https://make.fun/badge/predicted-stocks-week-01.svg)](https://make.fun/bounty/predicted-stocks-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-week-01)
[![rank](https://make.fun/badge/predicted-stocks-week-01/arfunz/predicted-tidefall/rank.svg)](https://make.fun/bounty/predicted-stocks-week-01/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-week-01)
[![reward](https://make.fun/badge/predicted-stocks-week-01/arfunz/predicted-tidefall/reward.svg)](https://make.fun/bounty/predicted-stocks-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-week-01)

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
