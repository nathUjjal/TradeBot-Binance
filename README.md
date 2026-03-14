# Binance Futures Testnet — Trading Bot

A Python CLI application that places orders on the Binance Futures Testnet (USDT-M).  
Supports **Market**, **Limit**, and **Stop-Limit** orders with structured logging and full error handling.

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance client wrapper (API layer)
│   ├── orders.py          # Order placement logic
│   ├── validators.py      # Input validation
│   └── logging_config.py  # Logging setup
├── cli.py                 # CLI entry point
├── .env                   # Your API credentials (not committed)
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Get Testnet API Credentials

1. Visit [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Log in with your GitHub account
3. Go to **API Key** tab and click **Generate**
4. Copy your **API Key** and **Secret Key**

### 2. Clone / Download the project

```bash
cd trading_bot
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Create a `.env` file

Create a file named `.env` in the project root:

```
BINANCE_API_KEY=your_api_key_here
BINANCE_API_SECRET=your_api_secret_here
```

> ⚠️ Never commit your `.env` file. Add it to `.gitignore`.

---

## How to Run

### Market Order
Buy or sell immediately at the current market price.

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
python cli.py --symbol ETHUSDT --side SELL --type MARKET --quantity 0.1
```

### Limit Order
Buy or sell only when the price reaches your specified value.

```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.01 --price 80000
python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.1 --price 3500
```

### Stop-Limit Order *(bonus)*
Triggered when the price hits `--stop-price`, then placed as a limit order at `--price`.

```bash
# BUY stop-limit: triggers at 85000, limit fill at 85100
python cli.py --symbol BTCUSDT --side BUY --type STOP \
  --quantity 0.01 --price 85100 --stop-price 85000

# SELL stop-limit: triggers at 75000, limit fill at 74900
python cli.py --symbol BTCUSDT --side SELL --type STOP \
  --quantity 0.01 --price 74900 --stop-price 75000
```

---

## CLI Arguments

| Argument       | Required               | Description                                      |
|----------------|------------------------|--------------------------------------------------|
| `--symbol`     | ✅ Always              | Trading pair (e.g. `BTCUSDT`, `ETHUSDT`)        |
| `--side`       | ✅ Always              | `BUY` or `SELL`                                  |
| `--type`       | ✅ Always              | `MARKET`, `LIMIT`, or `STOP`                     |
| `--quantity`   | ✅ Always              | Amount in base asset (e.g. `0.01` for 0.01 BTC) |
| `--price`      | ✅ LIMIT and STOP      | Limit fill price                                 |
| `--stop-price` | ✅ STOP only           | Trigger price for stop-limit orders              |

---

## Sample Output

```
====================================================
           ORDER REQUEST SUMMARY
====================================================
  Symbol      : BTCUSDT
  Side        : BUY
  Type        : MARKET
  Quantity    : 0.01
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
  Orig Qty     : 0.01
  Executed Qty : 0.01
  Avg Price    : 84312.50
====================================================

✅  Order placed successfully!
```

---

## Logs

All API requests, responses, and errors are written to the `logs/` directory.  
Each run creates a new timestamped log file, e.g.:

```
logs/trading_bot_20250314_153022.log
```

Log entries look like:

```
2025-03-14 15:30:22,411 [INFO] trading_bot.orders - MARKET order | BUY 0.01 BTCUSDT
2025-03-14 15:30:22,412 [INFO] trading_bot.client - Sending order request → {...}
2025-03-14 15:30:22,891 [INFO] trading_bot.client - Order response ← {'orderId': 3951409044, ...}
```

---

## Assumptions

- Only **USDT-M Futures** (not Coin-M or Spot) are supported.
- Quantity precision must match Binance's symbol rules (e.g. `0.001` for BTCUSDT). If you get a precision error, adjust your `--quantity`.
- `timeInForce=GTC` (Good Till Cancelled) is used for all LIMIT and STOP orders.
- The testnet resets periodically — if you get authentication errors, regenerate your API keys.

---

## Dependencies

| Package          | Purpose                          |
|------------------|----------------------------------|
| `python-binance` | Binance API client               |
| `python-dotenv`  | Load credentials from `.env`     |
