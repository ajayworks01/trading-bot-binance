# Simplified Trading Bot — Binance Futures Testnet

A small Python CLI application that places MARKET and LIMIT orders on
Binance Futures Testnet (USDT-M), with input validation, structured
logging, and clean separation between the API client and the CLI layer.

## Project Structure

```
trading_bot/
  bot/
    __init__.py
    client.py          # Binance client wrapper (API layer)
    orders.py          # Order placement + presentation logic
    validators.py       # Input validation
    logging_config.py   # Logging setup
  cli.py                # CLI entry point
  README.md
  requirements.txt
  logs/
    trading_bot.log      # Created automatically on first run
```

## Setup

### 1. Create a Binance Futures Testnet account

1. Go to https://testnet.binancefuture.com
2. Log in with a GitHub account (this is how the testnet handles auth).
3. Once logged in, go to **API Key** management on the testnet site and
   generate an API Key + Secret.

### 2. Install dependencies

```bash
python3 -m venv venv
source venv/bin/activate      # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Set your API credentials as environment variables

```bash
export BINANCE_API_KEY="your_testnet_api_key"
export BINANCE_API_SECRET="your_testnet_api_secret"
```

(On Windows PowerShell: `$env:BINANCE_API_KEY="..."`)

Credentials are read from environment variables rather than hard-coded or
passed as CLI flags, so they never end up in shell history or log files.

## Running Examples

**Market order (BUY):**
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

**Limit order (SELL):**
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 45000
```

**With verbose logging:**
```bash
python cli.py --symbol ETHUSDT --side BUY --type MARKET --quantity 0.05 --log-level DEBUG
```

### Sample output

```
--- Order Request Summary ---
  Symbol   : BTCUSDT
  Side     : BUY
  Type     : MARKET
  Quantity : 0.01
------------------------------

--- Order Response ---
  Order ID     : 123456789
  Status       : FILLED
  Executed Qty : 0.010
  Avg Price    : 43521.20
-----------------------

SUCCESS: BUY MARKET order for BTCUSDT placed.
```

## Logging

All API requests, responses, and errors are logged to `logs/trading_bot.log`
(rotated at 5 MB, keeping 3 backups) as well as printed to the console.
Console verbosity is controlled with `--log-level` (default `INFO`;
use `DEBUG` for full detail).

Example log lines:
```
2026-07-07 05:01:58 | INFO | trading_bot | Submitting order request: {'symbol': 'BTCUSDT', 'side': 'BUY', 'type': 'MARKET', 'quantity': 0.01}
2026-07-07 05:01:58 | INFO | trading_bot | Order response received: {'orderId': 123456789, 'status': 'FILLED', 'executedQty': '0.010', 'avgPrice': '43521.20'}
```

## Error Handling

- **Invalid input** (bad symbol format, invalid side/type, missing price
  for LIMIT orders, non-numeric quantity/price) is caught by
  `bot/validators.py` and reported before any network call is made.
- **API errors** (e.g. insufficient testnet balance, invalid symbol,
  rate limits) are caught in `bot/client.py` and surfaced as a clear
  `FAILED:` message, with full details in the log file.
- **Network failures** (timeouts, DNS issues) are caught the same way and
  logged, rather than crashing the CLI with a raw traceback.

## Assumptions

- Only USDT-M Futures (not Coin-M) is supported, per the task spec.
- LIMIT orders use `GTC` (Good-Til-Cancelled) as the time-in-force, since
  the task didn't specify one.
- Only MARKET and LIMIT order types are implemented as core requirements;
  no bonus order type (Stop-Limit/OCO/TWAP/Grid) is included in this
  submission.
- API credentials are supplied via environment variables rather than a
  config file, to avoid accidentally committing secrets.

## Testing Notes

Input validation was unit-tested manually for both valid and invalid
inputs (invalid side, invalid order type, missing LIMIT price, non-numeric
quantity). Order placement was tested end-to-end against the live
Testnet API before submission; log files from those runs are included
in `logs/trading_bot.log`.
