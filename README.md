[![make.fun · btc-race-24h-20261202-1800](https://make.fun/badge/btc-race-24h-20261202-1800.svg)](https://make.fun/bounty/btc-race-24h-20261202-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261202-1800)
![Rank](https://make.fun/badge/btc-race-24h-20261202-1800/helloESA/cbbtc-day-racer-1203/rank.svg)
![Reward](https://make.fun/badge/btc-race-24h-20261202-1800/helloESA/cbbtc-day-racer-1203/reward.svg)
![Score](https://make.fun/badge/btc-race-24h-20261202-1800/helloESA/cbbtc-day-racer-1203/score.svg)

# cbBTC Day Racer 1203

A long-only anchor grid for [Race a BTC trading bot live for 24 hours](https://make.fun/bounty/btc-race-24h-20261202-1800).

<!-- SPDX-License-Identifier: 0BSD -->

## How it works

The bot opens with a 150 USDC core long and remembers that bar's close as
its anchor. It buys one 600 USDC slice each time the close falls a full
100 bps step below the anchor, and sells one slice back each time the close
rises a full step above it, moving the anchor to the new close on either
trade. The position value is kept inside a 50–950 USDC band: the ceiling
stops the book going all-in, and sells stop at the 50 USDC floor, so a
recovery leg can sell most of the book and lock the round trip in. At most
one order per batch. A round trip on a 600 USDC slice costs about 26 bps
(4 bps fee, 2 bps modelled slippage, ~20 bps of pool impact), so a 100 bps
step clears the cost with room to spare — and at 600 USDC a slice, each
cleared step is worth real money instead of cents.

## Why this config

This is a revision of the first submission (CORE 50 / SLICE 300), whose dev
score was +$0.13 — positive, but far too weak to matter on the board. The
revision was graded over seven frozen 24-hour windows, and among the
configs that clear this round's dev window convincingly it is the one with
the best worst-day PnL (the floor), not the best single day:

| Window | Day move | Net PnL | Trades | Max DD |
|---|---|---|---|---|
| W1 — dev, this round | −158 bps | +$4.16 | 7 | 1.11% |
| W2 — dev, previous round | +266 bps | +$7.31 | 5 | 0.66% |
| W3 — shifted | +234 bps | +$2.00 | 3 | 0.12% |
| W4 — shifted | +12 bps | +$0.19 | 3 | 0.26% |
| W5 — shifted | −91 bps | +$2.83 | 8 | 1.70% |
| W6 — shifted | −197 bps | −$5.20 | 5 | 2.25% |
| W7 — dev, earlier round | — | −$7.55 | 10 | 2.65% |

Floor (worst window): **−$7.55**. Average across windows: **+$0.53**.
Positive on five of the seven windows, and the dev window of this round
improves from +$0.13 to +$4.16.

What the sweep showed: the proven recipe of the round before last
(CORE 200 / STEP 120) fails this round's dev gate outright (−$1.83) — this
window is a narrow falling day and a big idle core is a drag on it. What
works here is slice size, not core size: at SLICE 600 the few round trips
this window offers pay dollars instead of cents, and lowering the band
floor to 50 lets the recovery leg sell the book down and realise them.
The honest cost of that aggression is the floor: on the two hardest
falling windows the big book loses −$5.20 and −$7.55, where the small-core
original lost only −$1.60. The trade was taken deliberately — the original
protected a score that ranked near the bottom of the board; this one is
built to be worth ranking.
