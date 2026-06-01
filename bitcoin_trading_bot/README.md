# Bitcoin Trading Bot

A Python CLI application for placing orders on **Binance Futures Testnet (USDT-M)**.

## Features

- **Market Orders** - Instant execution at current market price ✅
- **Limit Orders** - Execute at specified price or better ✅
- **Stop-Limit Orders** (Bonus) - Trigger limit order when stop price is reached ✅
- **Dual CLI Mode** - Run with arguments for scripting OR interactive prompts
- **Structured Logging** - All API requests/responses logged to `logs/trading_bot.log`
- **Input Validation** - Comprehensive validation with clear error messages
- **Error Handling** - Graceful handling of API errors, network failures, and invalid input

## Test Results

All order types have been tested and verified working on Binance Futures Testnet:

| Order Type | Status | Example |
|------------|--------|---------|
| MARKET | ✅ Working | `python -m cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001` |
| LIMIT | ✅ Working | `python -m cli --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 50000` |
| STOP_LIMIT | ✅ Working | `python -m cli --symbol BTCUSDT --side SELL --type STOP_LIMIT --quantity 0.001 --price 70000 --stop-price 70500` |

### Sample Output - STOP_LIMIT Order

```
=== Order Response ===
Algo ID: 1000000092862835
Client Algo ID: qbZp2fLLbZiLNIpFYSBtp2
Algo Type: CONDITIONAL
Order Type: STOP
Status: NEW
Symbol: BTCUSDT
Side: SELL
Quantity: 0.0010
Price: 70000.00
Trigger Price: 70500.00
Working Type: CONTRACT_PRICE
Time in Force: GTC

Success: Order placed successfully
```

## Project Structure

```
bitcoin_trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST client (signing, HTTP requests)
│   ├── orders.py          # Order placement logic
│   ├── validators.py      # Input validation functions
│   └── logging_config.py  # Logging setup (file + console)
├── cli.py                 # CLI entry point
├── pyproject.toml         # Dependencies
├── .env.example           # API key template
├── .env                   # Your API keys (create from .env.example)
└── logs/
    └── trading_bot.log    # Auto-generated log file
```

## Setup

### 1. Prerequisites

- Python 3.9 or higher
- pip or uv for package management

### 2. Get API Keys

1. Visit [Binance Futures Testnet](https://testnet.binancefuture.com)
2. Register/login with your account
3. Go to **API Management** and generate new API keys
4. Enable **Futures Trading** permission for your API key

### 3. Install Dependencies

```bash
cd bitcoin_trading_bot

# Using pip
pip install -e .

# Or using uv
uv pip install -e .
```

### 4. Configure API Keys

```bash
# Copy the example file
cp .env.example .env

# Edit .env and paste your credentials
nano .env
```

Your `.env` file should look like:

```
BINANCE_TESTNET_API_KEY=your_actual_api_key
BINANCE_TESTNET_API_SECRET=your_actual_secret
```

## Usage

### Interactive Mode (no arguments)

```bash
python -m cli
```

You'll be prompted for:
- Order type (Market/Limit/Stop-Limit)
- Symbol (e.g., BTCUSDT)
- Side (BUY/SELL)
- Quantity
- Price (for Limit/Stop-Limit)
- Stop Price (for Stop-Limit)

### Command-Line Arguments

#### Market Order

```bash
python -m cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

#### Limit Order

```bash
python -m cli --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 65000
```

#### Stop-Limit Order

```bash
python -m cli --symbol BTCUSDT --side SELL --type STOP_LIMIT --quantity 0.001 --price 70000 --stop-price 70500
```

### Help

```bash
python -m cli -h
```

## Example Output

```
=== Order Request Summary ===
Type: MARKET
Symbol: BTCUSDT
Side: BUY
Quantity: 0.001

=== Order Response ===
Order ID: 12345678
Status: FILLED
Symbol: BTCUSDT
Side: BUY
Type: MARKET
Quantity: 0.001
Executed Qty: 0.001
Avg Price: 65432.10

Success: Order placed successfully
```

## Log Files

Logs are written to `logs/trading_bot.log`:

```
2026-06-01 12:00:00 - bot.client - INFO - BinanceClient initialized
2026-06-01 12:00:01 - bot.client - INFO - Placing order: {'symbol': 'BTCUSDT', 'side': 'BUY', ...}
2026-06-01 12:00:02 - bot.client - INFO - Order placed successfully: orderId=12345678
```

## Assumptions

1. **Testnet Account**: You have an active Binance Futures Testnet account with API keys generated
2. **Futures Wallet**: Your testnet futures wallet has sufficient USDT balance
3. **Symbol Format**: Symbols follow Binance convention (e.g., BTCUSDT, ETHUSDT)
4. **Quantity**: Quantity is in the base asset (e.g., 0.001 BTC for BTCUSDT)
5. **API Permissions**: API key has Futures Trading permission enabled
6. **Network**: Stable internet connection for API calls

## Error Handling

The bot handles these error cases:

| Error Type | Behavior |
|------------|----------|
| Missing API keys | Clear message to set `.env` file |
| Invalid symbol format | Validation error with expected format |
| Invalid side/order type | Validation error with valid options |
| Negative quantity/price | Validation error requiring positive values |
| API errors (4xx/5xx) | Displays Binance error message |
| Network timeout | User-friendly timeout message |

## Testing

To verify the setup without placing real orders:

```bash
# Check help
python -m cli -h

# Test validation (will fail at API but validates input)
python -m cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

## Troubleshooting

### "API key not found"
- Ensure `.env` file exists in the project directory
- Check that `BINANCE_TESTNET_API_KEY` and `BINANCE_TESTNET_API_SECRET` are set correctly

### "Invalid API-key"
- Verify your API key is created on **Testnet** (not mainnet)
- Ensure Futures Trading permission is enabled

### "Insufficient balance"
- Check your testnet futures wallet has USDT balance
- Visit https://testnet.binancefuture.com to fund your wallet

### "Invalid symbol"
- Use standard Binance Futures symbols (BTCUSDT, ETHUSDT, etc.)
- Symbol must be uppercase

## License

MIT License - Educational/Testing purposes only. Do not use for real trading without modifications.