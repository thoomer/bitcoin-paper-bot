#!/usr/bin/env python3
"""One paper prediction per scheduled GitHub Actions run; never places real bets."""
import csv
import json
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE = "https://api.exchange.coinbase.com"
PRODUCT = "BTC-USD"
STAKE_USD = 1.00
ILLUSTRATIVE_PAYOUT = 1.90  # Not an Underdog quote or guaranteed payout.
MAX_SETTLED = 100
CSV_PATH = Path("btc_paper_predictions.csv")
FIELDS = [
    "settled_at_utc", "signal", "entry_price", "exit_price",
    "price_change_pct", "result", "stake_usd", "net_pnl_usd",
    "illustrative_payout_multiplier",
]

def get_json(url):
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "BTC-Paper-Simulator/1.0", "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=20) as response:
        return json.loads(response.read().decode("utf-8"))

def current_price():
    data = get_json(f"{BASE}/products/{PRODUCT}/ticker")
    return float(data["price"])

def completed_candles():
    now = int(time.time())
    start = now - 8 * 300
    url = f"{BASE}/products/{PRODUCT}/candles?granularity=300&start={start}&end={now}"
    rows = sorted(get_json(url), key=lambda row: int(row[0]))
    return [r for r in rows if int(r[0]) + 300 <= now]

def existing_count():
    if not CSV_PATH.exists():
        return 0
    with CSV_PATH.open(newline="", encoding="utf-8") as f:
        return sum(1 for _ in csv.DictReader(f))

def main():
    count = existing_count()
    if count >= MAX_SETTLED:
        print(f"Target reached: {count} settled paper predictions.")
        return

    candles = completed_candles()
    if len(candles) < 4:
        print("Not enough completed candles; no prediction this run.")
        return

    last_close = float(candles[-1][4])
    prior_close = float(candles[-2][4])
    older_close = float(candles[-4][4])
    move_5m = (last_close / prior_close - 1) * 100
    move_15m = (last_close / older_close - 1) * 100

    if move_5m > 0 and move_15m > 0:
        signal = "OVER"
    elif move_5m < 0 and move_15m < 0:
        signal = "UNDER"
    else:
        print(f"No aligned momentum signal: 5m={move_5m:+.4f}%, 15m={move_15m:+.4f}%.")
        return

    entry = current_price()
    print(f"Paper signal {count + 1}/{MAX_SETTLED}: {signal}; entry=${entry:.2f}")
    print(f"Momentum: 5m={move_5m:+.4f}%, 15m={move_15m:+.4f}%")
    print("Waiting approximately five minutes to settle the simulated prediction...")
    time.sleep(300)
    exit_price = current_price()
    change_pct = (exit_price / entry - 1) * 100

    # Simplified directional settlement against entry price, not an Underdog market contract.
    won = exit_price > entry if signal == "OVER" else exit_price < entry
    pnl = STAKE_USD * (ILLUSTRATIVE_PAYOUT - 1) if won else -STAKE_USD
    row = {
        "settled_at_utc": datetime.now(timezone.utc).isoformat(),
        "signal": signal,
        "entry_price": f"{entry:.2f}",
        "exit_price": f"{exit_price:.2f}",
        "price_change_pct": f"{change_pct:.5f}",
        "result": "WIN" if won else "LOSS",
        "stake_usd": f"{STAKE_USD:.2f}",
        "net_pnl_usd": f"{pnl:.2f}",
        "illustrative_payout_multiplier": f"{ILLUSTRATIVE_PAYOUT:.2f}",
    }
    new_file = not CSV_PATH.exists()
    with CSV_PATH.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if new_file:
            writer.writeheader()
        writer.writerow(row)

    settled = count + 1
    print(f"{row['result']} | exit=${exit_price:.2f} | simulated P/L=${pnl:+.2f}")
    print(f"Settled predictions: {settled}/{MAX_SETTLED}")
    print("The workflow saves the CSV back to this GitHub repository.")

if __name__ == "__main__":
    main()
