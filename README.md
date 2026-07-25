# eip1559-fees-py

The **EIP-1559 gas-fee math**: predict the next block's base fee and pick
sensible `maxFeePerGas` / `maxPriorityFeePerGas` for a type-2 transaction.

Every block since London carries a `baseFeePerGas` that rises when blocks run
fuller than target and falls when emptier, by at most 12.5% per block. This is
the small integer arithmetic behind that rule, plus the helpers a wallet uses to
turn "current base fee + a tip" into the two fee fields a transaction needs.

Pure integers — no network, no float rounding.

## Usage

```python
from eip1559_fees_py import next_base_fee, suggest_fees, effective_gas_price

# where will the base fee be next block?
next_base_fee(base_fee=30_000_000_000, gas_used=18_000_000, gas_target=15_000_000)

# fees for a 2 gwei tip, with 2x headroom on the base fee
fees = suggest_fees(base_fee=30_000_000_000, priority_fee=2_000_000_000)
# {"maxFeePerGas": 62_000_000_000, "maxPriorityFeePerGas": 2_000_000_000}

# what you actually pay per gas
effective_gas_price(30_000_000_000, fees["maxFeePerGas"], fees["maxPriorityFeePerGas"])
```

## API

| Function | Description |
|----------|-------------|
| `next_base_fee(base_fee, gas_used, gas_target)` | base fee for the next block |
| `suggest_fees(base_fee, priority_fee, *, base_fee_multiplier=2.0)` | `maxFeePerGas` + `maxPriorityFeePerGas` |
| `effective_gas_price(base_fee, max_fee, max_priority)` | price actually paid (tip capped) |
| `project_base_fee(base_fee, blocks, gas_used, gas_target)` | roll the base fee forward N blocks |

The base fee can move at most `1 / BASE_FEE_MAX_CHANGE_DENOMINATOR` (= 1/8 = 12.5%) per block.

## Tests

```bash
pip install pytest
pytest -q
```

## License

MIT
