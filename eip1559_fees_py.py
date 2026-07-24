# -*- coding: utf-8 -*-
"""eip1559-fees — the EIP-1559 gas-fee math: predict the next block's base fee
and pick sensible ``maxFeePerGas`` / ``maxPriorityFeePerGas`` for a transaction.

Post-London, every block carries a ``baseFeePerGas`` that rises when blocks are
fuller than target and falls when emptier, by at most 12.5% per block. This is
the small integer arithmetic behind that, plus the helpers a wallet uses to turn
"current base fee + a tip" into the two fee fields a type-2 transaction needs.
Pure integers — no network, no float rounding.

    nb = next_base_fee(base_fee=30_000_000_000, gas_used=18_000_000,
                       gas_target=15_000_000)      # fuller than target -> higher
    fees = suggest_fees(base_fee=30_000_000_000, priority_fee=1_500_000_000)
    # -> {"maxFeePerGas": ..., "maxPriorityFeePerGas": 1_500_000_000}
"""
from __future__ import annotations

__all__ = [
    "BASE_FEE_MAX_CHANGE_DENOMINATOR",
    "next_base_fee", "suggest_fees", "effective_gas_price", "project_base_fee",
]

# base fee moves by at most 1/8 = 12.5% per block
BASE_FEE_MAX_CHANGE_DENOMINATOR = 8


def next_base_fee(base_fee: int, gas_used: int, gas_target: int) -> int:
    """The next block's base fee given this block's ``gas_used`` vs
    ``gas_target`` (usually half the gas limit). Integer math, matching the
    consensus rule."""
    if gas_target <= 0:
        raise ValueError("gas_target must be > 0")
    if gas_used == gas_target:
        return base_fee
    if gas_used > gas_target:
        delta = gas_used - gas_target
        change = base_fee * delta // gas_target // BASE_FEE_MAX_CHANGE_DENOMINATOR
        return base_fee + max(change, 1)             # always rise by >= 1 wei
    delta = gas_target - gas_used
    change = base_fee * delta // gas_target // BASE_FEE_MAX_CHANGE_DENOMINATOR
    return base_fee - change


def suggest_fees(base_fee: int, priority_fee: int, *,
                 base_fee_multiplier: float = 2.0) -> dict:
    """Turn the current base fee + a chosen tip into the two type-2 fields.
    ``maxFeePerGas`` leaves headroom (``base_fee_multiplier``×) so the tx stays
    valid across a few blocks of rising base fee."""
    if base_fee < 0 or priority_fee < 0:
        raise ValueError("fees must be non-negative")
    max_fee = int(base_fee * base_fee_multiplier) + priority_fee
    return {"maxFeePerGas": max_fee, "maxPriorityFeePerGas": priority_fee}


def effective_gas_price(base_fee: int, max_fee: int, max_priority: int) -> int:
    """What the sender actually pays per gas: ``base_fee`` plus the tip, where
    the tip is capped so the total never exceeds ``max_fee``. Raises if the tx
    isn't includable at this base fee."""
    if max_fee < base_fee:
        raise ValueError("maxFeePerGas is below the base fee; tx not includable")
    tip = min(max_priority, max_fee - base_fee)
    return base_fee + tip


def project_base_fee(base_fee: int, blocks: int, gas_used: int,
                     gas_target: int) -> int:
    """Roll :func:`next_base_fee` forward ``blocks`` times assuming each block
    uses ``gas_used`` — e.g. project the worst case at full blocks."""
    fee = base_fee
    for _ in range(blocks):
        fee = next_base_fee(fee, gas_used, gas_target)
    return fee
