# -*- coding: utf-8 -*-
"""Predict the next base fee and pick type-2 transaction fees."""
from eip1559_fees_py import next_base_fee, suggest_fees, effective_gas_price, project_base_fee

GWEI = 1_000_000_000
TARGET = 15_000_000

base = 30 * GWEI
print("current base fee:", base / GWEI, "gwei")

print("\nnext base fee if the block is...")
print("  at target :", next_base_fee(base, TARGET, TARGET) / GWEI, "gwei")
print("  full      :", next_base_fee(base, 2 * TARGET, TARGET) / GWEI, "gwei (+12.5%)")
print("  empty     :", next_base_fee(base, 0, TARGET) / GWEI, "gwei (-12.5%)")

fees = suggest_fees(base, priority_fee=2 * GWEI)
print("\nsuggested fees for a 2 gwei tip:")
print("  maxFeePerGas         :", fees["maxFeePerGas"] / GWEI, "gwei")
print("  maxPriorityFeePerGas :", fees["maxPriorityFeePerGas"] / GWEI, "gwei")

paid = effective_gas_price(base, fees["maxFeePerGas"], fees["maxPriorityFeePerGas"])
print("  you'd actually pay   :", paid / GWEI, "gwei")

worst = project_base_fee(base, 5, 2 * TARGET, TARGET)
print("\nbase fee after 5 full blocks:", round(worst / GWEI, 2), "gwei")
