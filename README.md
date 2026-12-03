[![make.fun · btc-race-24h-20261202-1800](https://make.fun/badge/btc-race-24h-20261202-1800.svg)](https://make.fun/bounty/btc-race-24h-20261202-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261202-1800)
![Rank](https://make.fun/badge/btc-race-24h-20261202-1800/helloESA/cbbtc-day-racer-1203/rank.svg)
![Reward](https://make.fun/badge/btc-race-24h-20261202-1800/helloESA/cbbtc-day-racer-1203/reward.svg)
![Score](https://make.fun/badge/btc-race-24h-20261202-1800/helloESA/cbbtc-day-racer-1203/score.svg)

# cbBTC Day Racer 1203

A long-only anchor grid for [Race a BTC trading bot live for 24 hours](https://make.fun/bounty/btc-race-24h-20261202-1800).

<!-- SPDX-License-Identifier: 0BSD -->

## How it works

The bot opens with a small core long (50 USDC) and remembers that bar's
close as its anchor. It buys one 300 USDC slice each time the close falls a
full 100 bps step below the anchor, and sells one slice back each time the
close rises a full step above it, moving the anchor to the new close on
either trade. The position value is kept inside a 200–750 USDC band, so the
core is never sold and the book never goes all-in. At most one order per
batch. A round trip on a 300 USDC slice costs about 26 bps (4 bps fee,
2 bps modelled slippage, ~20 bps of pool impact), so a 100 bps step clears
the cost with room to spare.

## Why this config

Every number was picked by grading, not guessed. The bot was run over six
frozen 24-hour windows of the same recording and the shipped config is the
one with the best worst-day PnL (the floor), not the best single day:

| Window | Day move | Net PnL | Trades | Max DD |
|---|---|---|---|---|
| W1 — dev, this round | −158 bps | +$0.13 | 7 | 0.86% |
| W2 — dev, previous round | +266 bps | +$6.40 | 8 | 0.68% |
| W3 — shifted | +234 bps | +$1.11 | 1 | 0.10% |
| W4 — shifted | +12 bps | +$0.06 | 1 | 0.16% |
| W5 — shifted | −91 bps | −$0.61 | 2 | 0.30% |
| W6 — shifted | −197 bps | −$1.60 | 7 | 1.47% |

Floor (worst window): **−$1.60**. Average across windows: **+$0.95**.

Two lessons from the sweep: the previous round's config (CORE 150 / STEP
140) loses money on this round's dev window (−$0.21, only 4 trades) and
fails the dev gate, so it was dropped; and a small core is what protects
the floor — with CORE 150 the worst day falls to −$2.51, while CORE 50
keeps it at −$1.60. Steps below 80 bps lose money to round-trip costs, and
asymmetric buy/sell steps underperformed on every window they were tried.
