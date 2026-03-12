# Paradex Trading Bot

Dry-run trading bot starter for Paradex. It replays sample market data, applies a moving-average strategy, and writes a local trade journal without sending real orders.

## Features

- reads configuration from `.env` or CLI flags
- replays bundled sample market data
- simulates buy and sell decisions with a simple moving-average crossover
- writes trade journal CSV files into `output/`
- works on macOS, Linux, and Windows

## Beginner Method (macOS / Linux)

1. Open repo on GitHub.
2. Click `Code` -> `Download ZIP`.
3. Extract ZIP.
4. Open terminal in extracted folder.
5. Run:

```bash
chmod +x easy_start.sh
./easy_start.sh
```

What this does automatically:
- creates Python virtual environment (`.venv`)
- installs dependencies from `requirements.txt`
- starts the dry-run bot

Default output:

```text
output/trade-journal-YYYYMMDD-HHMMSS.csv
```

## Manual Method (macOS / Linux)

```bash
cp .env.example .env
python3 -m venv .venv
source .venv/bin/activate
pip3 install -r requirements.txt
python3 bot.py
```

## Manual Method (Windows)

### PowerShell

```powershell
Copy-Item .env.example .env
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py bot.py
```

### Command Prompt (CMD)

```cmd
copy .env.example .env
py -m venv .venv
.\.venv\Scripts\activate.bat
py -m pip install -r requirements.txt
py bot.py
```

## Run without prompt

```bash
python3 bot.py --data ./data/sample_market_data.csv --symbol BTCUSDT
```

## Environment Variables

Example values are included in `.env.example`:

```env
EXCHANGE_NAME=Paradex
SYMBOL=BTCUSDT
STARTING_CASH=10000
ORDER_SIZE=1000
SHORT_WINDOW=5
LONG_WINDOW=12
DRY_RUN=true
```

## Safety

- this repo is dry-run only
- it does not place live orders
- review exchange APIs, permissions, and risk controls before adapting it for real trading

## License

MIT. See [LICENSE](./LICENSE).
