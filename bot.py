#!/usr/bin/env python3
"""Dry-run trading bot starter with local market replay."""

from __future__ import annotations

import argparse
import csv
import os
from datetime import datetime, timezone
from pathlib import Path


def load_env(path: Path) -> dict:
    values = {}
    if not path.exists():
        return values
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        values[key.strip()] = value.strip()
    return values


def env_or_default(env_values: dict, key: str, fallback: str) -> str:
    return os.getenv(key, env_values.get(key, fallback))


def load_prices(path: Path) -> list[tuple[str, float]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        return [(row["timestamp"], float(row["price"])) for row in reader]


def average(values: list[float]) -> float:
    return sum(values) / len(values)


def default_output_path() -> Path:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    return Path("output") / f"trade-journal-{stamp}.csv"


def simulate(prices: list[tuple[str, float]], short_window: int, long_window: int, cash: float, order_size: float) -> tuple[list[dict], float, float]:
    asset_balance = 0.0
    journal = []
    price_only = [price for _, price in prices]

    for index in range(long_window, len(prices)):
        timestamp, price = prices[index]
        short_avg = average(price_only[index - short_window:index])
        long_avg = average(price_only[index - long_window:index])
        signal = "hold"

        if short_avg > long_avg and cash >= order_size:
            qty = order_size / price
            cash -= order_size
            asset_balance += qty
            signal = "buy"
        elif short_avg < long_avg and asset_balance > 0:
            cash += asset_balance * price
            qty = asset_balance
            asset_balance = 0.0
            signal = "sell"
        else:
            qty = 0.0

        journal.append(
            {
                "timestamp": timestamp,
                "price": round(price, 2),
                "short_avg": round(short_avg, 2),
                "long_avg": round(long_avg, 2),
                "signal": signal,
                "quantity": round(qty, 8),
                "cash_balance": round(cash, 2),
                "asset_balance": round(asset_balance, 8),
            }
        )

    final_price = prices[-1][1]
    ending_value = cash + asset_balance * final_price
    return journal, round(cash, 2), round(ending_value, 2)


def write_journal(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "timestamp",
                "price",
                "short_avg",
                "long_avg",
                "signal",
                "quantity",
                "cash_balance",
                "asset_balance",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Dry-run trading bot starter.")
    parser.add_argument("--data", default="data/sample_market_data.csv")
    parser.add_argument("--symbol", default="")
    parser.add_argument("--output", default="")
    return parser.parse_args()


def main() -> None:
    env_values = load_env(Path(".env"))
    args = parse_args()

    exchange_name = env_or_default(env_values, "EXCHANGE_NAME", "Demo Exchange")
    symbol = args.symbol or env_or_default(env_values, "SYMBOL", "BTCUSDT")
    starting_cash = float(env_or_default(env_values, "STARTING_CASH", "10000"))
    order_size = float(env_or_default(env_values, "ORDER_SIZE", "1000"))
    short_window = int(env_or_default(env_values, "SHORT_WINDOW", "5"))
    long_window = int(env_or_default(env_values, "LONG_WINDOW", "12"))

    prices = load_prices(Path(args.data))
    journal, ending_cash, ending_value = simulate(
        prices,
        short_window=short_window,
        long_window=long_window,
        cash=starting_cash,
        order_size=order_size,
    )

    output_path = Path(args.output) if args.output else default_output_path()
    write_journal(output_path, journal)

    print("Paper Trading Bot")
    print("-----------------")
    print(f"Exchange: {exchange_name}")
    print(f"Symbol: {symbol}")
    print(f"Starting cash: {starting_cash:.2f}")
    print(f"Ending cash: {ending_cash:.2f}")
    print(f"Ending portfolio value: {ending_value:.2f}")
    print(f"Trade journal: {output_path.resolve()}")


if __name__ == "__main__":
    main()
