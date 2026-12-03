"""cbBTC Day Racer 1203 — a long-only anchor grid for the make.fun BTC race.

How it works (protocol agent-fun/bars-replay/v1): the harness sends one
hello, then one batch per 1-minute bar, then done. Each batch carries the
bar that just closed, the fills of the orders decided on the previous batch,
and the account. The bot answers each batch with at most one order; an order
decided on this bar fills at the next bar's open.

The strategy is a wide grid on a thin on-chain pool, long-only:
  * on the first tradable bar, buy the core long (CORE_USDC) and take
    that bar's close as the anchor;
  * whenever the close falls a full STEP_BPS below the anchor, buy one
    SLICE_USDC slice — the anchor moves to the fill price, so the next
    slice needs another full step down;
  * whenever the close rises a full STEP_BPS above the anchor, sell one
    slice back the same way;
  * the position value is kept inside [BAND_LO_USDC, BAND_HI_USDC]: the
    ceiling stops the book going all-in, and sells stop at the floor, a
    thin residual stake, so a recovery leg can sell most of the book and
    lock the round trip in;
  * at most one order per batch. On a 1,440-bar day the grid fires on its
    own; extra churn would only pay the round-trip cost (~26 bps: 4 bps fee
    + 2 bps modelled slippage + pool price impact).

Every decision is integer math on bar closes. No wall clock, no environment,
no randomness, no network — the same bar stream always yields the same
orders. The anchor only moves on fills that actually happened, so a rejected
order never shifts the grid.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))

import makefun_bars

SYMBOL = "CBBTC"
USDC = 1_000_000  # quote units per USDC (quote_scale 6)

CORE_USDC = 150        # opening core long, in USDC
SLICE_USDC = 600       # grid slice bought / sold per step, in USDC
BAND_LO_USDC = 50     # position-value floor: sells stop at this residual
BAND_HI_USDC = 950     # position-value ceiling
STEP_BPS = 100         # grid step, in basis points (symmetric default)
BUY_STEP_BPS = 100     # buy step: close must fall this far below the anchor
SELL_STEP_BPS = 100    # sell step: close must rise this far above the anchor
MAX_SLIPPAGE_BPS = 300  # slippage cap on every order
LAST_BAR_SEQ = 1439    # orders decided on the last batch are rejected

# The anchor: price of the last filled trade, or None before the first one.
_anchor = [None]


def _qty_for_value(value_units, price):
    """Base quantity (qty_scale 8) worth value_units at price (price_scale 5)."""
    # value = qty * price * 10**quote_scale / 10**(qty_scale + price_scale)
    return value_units * 10 ** 7 // price


def on_batch(state, batch):
    for fill in batch.get("fills", []):
        if fill.get("symbol") == SYMBOL and fill.get("status") == "filled":
            _anchor[0] = int(fill["price"])

    if state.warming_up or state.seq >= LAST_BAR_SEQ:
        return []

    close = state.close(SYMBOL)
    if close is None:
        return []

    holding = state.positions.get(SYMBOL)
    qty = holding.qty if holding else 0
    pos_value = state.value(SYMBOL, qty, close) if qty else 0

    # First bar: open the core long and anchor the grid at this close.
    if _anchor[0] is None:
        if qty == 0 and state.cash >= CORE_USDC * USDC:
            _anchor[0] = close
            return [{
                "side": "buy",
                "symbol": SYMBOL,
                "notional_quote_units": CORE_USDC * USDC,
                "max_slippage_bps": MAX_SLIPPAGE_BPS,
            }]
        _anchor[0] = close
        return []

    # One full buy step down: buy a slice, up to the band ceiling and cash.
    if close * 10_000 <= _anchor[0] * (10_000 - BUY_STEP_BPS):
        room = BAND_HI_USDC * USDC - pos_value
        spend = min(SLICE_USDC * USDC, room, state.cash)
        if spend >= USDC:
            return [{
                "side": "buy",
                "symbol": SYMBOL,
                "notional_quote_units": spend,
                "max_slippage_bps": MAX_SLIPPAGE_BPS,
            }]
        return []

    # One full sell step up: sell a slice, never below the band floor.
    if close * 10_000 >= _anchor[0] * (10_000 + SELL_STEP_BPS):
        room = pos_value - BAND_LO_USDC * USDC
        sell_value = min(SLICE_USDC * USDC, room)
        if sell_value >= USDC and qty > 0:
            sell_qty = _qty_for_value(sell_value, close)
            if 0 < sell_qty <= qty:
                return [{
                    "side": "sell",
                    "symbol": SYMBOL,
                    "qty": sell_qty,
                    "max_slippage_bps": MAX_SLIPPAGE_BPS,
                }]
        return []

    return []


makefun_bars.run(on_batch)
