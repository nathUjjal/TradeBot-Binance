# Binance Futures Testnet — Trading Bot

A Python CLI application that places orders on the Binance Futures Testnet (USDT-M).  
Supports **Market**, **Limit**, and **Stop-Limit** orders with structured logging, input validation, and full error handling.

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance Futures client wrapper (API layer)
│   ├── orders.py          # Order placement logic with pre-flight validation
│   ├── validators.py      # Input validation (symbol, side, type, qty, price, notional)
│   └── logging_config.py  # Logging setup (UTF-8, daily rotation, split files)
├── cli.py                 # CLI entry point (argparse)
├── .env                   # Your API credentials (not committed)
├── logs/                  # Log files directory (created automatically)
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Get Testnet API Credentials

1. Visit [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Log in with your GitHub account
3. Go to the **API Key** tab and click **Generate**
4. Copy your **API Key** and **Secret Key**

> ⚠️ The testnet resets periodically. If you get authentication errors, regenerate your API keys.

### 2. Clone / Download the project

```bash
cd trading_bot
```

### 3. Create a virtual environment and install dependencies

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### 4. Create a `.env` file

Create a file named `.env` in the project root:

```
BINANCE_API_KEY=your_api_key_here
BINANCE_API_SECRET=your_api_secret_here
```

> ⚠️ Never commit your `.env` file. It is listed in `.gitignore`.

---

## How to Run

### Market Order
Executes immediately at the current market price.

```bash
python cli.py --symbol BTCUSDT --side BUY  --type MARKET --quantity 0.002
python cli.py --symbol ETHUSDT --side SELL --type MARKET --quantity 0.05
python cli.py --symbol SOLUSDT --side BUY  --type MARKET --quantity 1
```

### Limit Order
Executes only when the market price reaches your specified value.

```bash
# BUY limit — price must be BELOW current market price
python cli.py --symbol BTCUSDT --side BUY  --type LIMIT --quantity 0.002 --price 80000
python cli.py --symbol ETHUSDT --side BUY  --type LIMIT --quantity 0.05  --price 1800

# SELL limit — price must be ABOVE current market price
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.002 --price 95000
python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.05  --price 3500
```

### Stop-Limit Order *(bonus)*
Triggered when the price hits `--stop-price`, then placed as a limit order at `--price`.

```bash
# BUY stop-limit — stop price must be ABOVE current market price
python cli.py --symbol BTCUSDT --side BUY  --type STOP --quantity 0.002 --stop-price 85000 --price 85200
python cli.py --symbol ETHUSDT --side BUY  --type STOP --quantity 0.05  --stop-price 2100  --price 2150

# SELL stop-limit — stop price must be BELOW current market price
python cli.py --symbol BTCUSDT --side SELL --type STOP --quantity 0.002 --stop-price 75000 --price 74800
python cli.py --symbol ETHUSDT --side SELL --type STOP --quantity 0.05  --stop-price 1900  --price 1850
```

---

## CLI Arguments

| Argument        | Required              | Description                                       |
|-----------------|-----------------------|---------------------------------------------------|
| `--symbol`      | ✅ Always             | Trading pair (e.g. `BTCUSDT`, `ETHUSDT`)          |
| `--side`        | ✅ Always             | `BUY` or `SELL`                                   |
| `--type`        | ✅ Always             | `MARKET`, `LIMIT`, or `STOP`                      |
| `--quantity`    | ✅ Always             | Amount in base asset (e.g. `0.002` for 0.002 BTC) |
| `--price`       | ✅ LIMIT and STOP     | Limit fill price                                  |
| `--stop-price`  | ✅ STOP only          | Trigger price for stop-limit orders               |

---

## Validation Rules

The bot validates all inputs **locally before hitting the API**, providing clear error messages and suggestions.

| Rule | Details |
|---|---|
| Minimum notional | Order value (qty × price) must be ≥ $100 |
| BUY LIMIT price | Must be **below** current market price |
| SELL LIMIT price | Must be **above** current market price |
| BUY STOP price | `stop-price` must be **above** market; `price` must be above `stop-price` |
| SELL STOP price | `stop-price` must be **below** market; `price` must be below `stop-price` |
| Symbol | Must be non-empty, auto-uppercased |
| Side | Must be `BUY` or `SELL` |
| Quantity | Must be a positive number |

**Example validation error:**
```
❌  Validation Error: BUY stop price (640.0) must be ABOVE current price (650.5).
    Suggested: --stop-price 663.51 --price 670.02
```

---

## Minimum Quantity Reference

To avoid the `Order's notional must be no smaller than 100` error:

| Symbol   | ~Price  | Min Qty | Notional  |
|----------|---------|---------|-----------|
| BTCUSDT  | $84,000 | 0.002   | ~$168 ✅  |
| ETHUSDT  | $2,000  | 0.05    | ~$100 ✅  |
| BNBUSDT  | $650    | 0.17    | ~$110 ✅  |
| SOLUSDT  | $130    | 1       | ~$130 ✅  |
| XRPUSDT  | $2.50   | 40      | ~$100 ✅  |
| DOGEUSDT | $0.10   | 1000    | ~$100 ✅  |

---

## Sample Output

```
====================================================
           ORDER REQUEST SUMMARY
====================================================
  Symbol      : BTCUSDT
  Side        : BUY
  Type        : MARKET
  Quantity    : 0.002
====================================================

====================================================
           ORDER RESPONSE
====================================================
  Order ID     : 3951409044
  Client OID   : abc123xyz
  Status       : FILLED
  Symbol       : BTCUSDT
  Side         : BUY
  Type         : MARKET
  Orig Qty     : 0.002
  Executed Qty : 0.002
  Avg Price    : 84312.50
====================================================

✅  Order placed successfully!
```

---

## Logs

All API activity is written to the `logs/` directory (created automatically).

| File | Contents |
|---|---|
| `logs/trading_bot_2026-03-14.log` | All logs: requests, responses, info — one file per day |


**Log files use UTF-8 encoding** to handle all characters safely on Windows and macOS.

Example log entries:
```
2026-03-14 21:30:22,411 [INFO]  trading_bot.orders - MARKET order | BUY 0.002 BTCUSDT
2026-03-14 21:30:22,412 [INFO]  trading_bot.client - Sending order request: {...}
2026-03-14 21:30:22,891 [INFO]  trading_bot.client - Order response: {'orderId': 3951409044, ...}
2026-03-14 21:30:31,308 [ERROR] trading_bot.client - Binance API error | status=400 | code=-4164 | message=...
```

---

## Assumptions

- Only **USDT-M Futures Testnet** is supported (not Coin-M or Spot).
- The client overrides `FUTURES_URL` to point directly to `https://testnet.binancefuture.com/fapi` since `python-binance`'s `testnet=True` flag targets the Spot testnet, not Futures.
- `timeInForce=GTC` (Good Till Cancelled) is used for all LIMIT and STOP orders.
- Quantity precision must match Binance's symbol rules (e.g. `0.001` for BTCUSDT). If you get a precision error, adjust your `--quantity`.
- Server time is synced on startup to avoid timestamp errors.

---

## Dependencies

| Package          | Purpose                                    |
|------------------|--------------------------------------------|
| `python-binance` | Binance API client                         |
| `python-dotenv`  | Load credentials from `.env`              |