# -*- coding: utf-8 -*-
import pytest

from eip1559_fees_py import (next_base_fee, suggest_fees, effective_gas_price,
                          project_base_fee)

GWEI = 1_000_000_000
TARGET = 15_000_000


def test_base_fee_unchanged_at_target():
    assert next_base_fee(GWEI, TARGET, TARGET) == GWEI


def test_base_fee_max_rise_at_full_block():
    # full block (2x target) -> +12.5%
    assert next_base_fee(GWEI, 2 * TARGET, TARGET) == GWEI + GWEI // 8
    assert next_base_fee(GWEI, 2 * TARGET, TARGET) == 1_125_000_000


def test_base_fee_max_fall_at_empty_block():
    # empty block -> -12.5%
    assert next_base_fee(GWEI, 0, TARGET) == GWEI - GWEI // 8
    assert next_base_fee(GWEI, 0, TARGET) == 875_000_000


def test_base_fee_min_one_wei_rise():
    # when the computed change rounds down to 0, still rise by at least 1 wei
    assert next_base_fee(1, TARGET + 1, TARGET) == 2
    # a normal small overage rises by exactly the computed integer amount
    assert next_base_fee(GWEI, TARGET + 1, TARGET) == GWEI + (GWEI // TARGET // 8)


def test_suggest_fees():
    f = suggest_fees(30 * GWEI, priority_fee=2 * GWEI)
    assert f["maxPriorityFeePerGas"] == 2 * GWEI
    assert f["maxFeePerGas"] == 62 * GWEI          # 2x base + tip
    f2 = suggest_fees(30 * GWEI, 2 * GWEI, base_fee_multiplier=1.5)
    assert f2["maxFeePerGas"] == 47 * GWEI


def test_effective_gas_price_caps_tip():
    # plenty of headroom -> full tip
    assert effective_gas_price(30 * GWEI, 62 * GWEI, 2 * GWEI) == 32 * GWEI
    # tight cap -> tip squeezed
    assert effective_gas_price(30 * GWEI, 31 * GWEI, 2 * GWEI) == 31 * GWEI


def test_effective_gas_price_rejects_underpriced():
    with pytest.raises(ValueError):
        effective_gas_price(30 * GWEI, 29 * GWEI, GWEI)


def test_project_base_fee_full_blocks_grow():
    projected = project_base_fee(GWEI, 3, 2 * TARGET, TARGET)
    # three consecutive +12.5% blocks
    assert projected > GWEI
    manual = GWEI
    for _ in range(3):
        manual = manual + manual // 8
    assert projected == manual


def test_bad_target():
    with pytest.raises(ValueError):
        next_base_fee(GWEI, 1, 0)
