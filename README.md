# BTC paper simulator for GitHub Actions

This is a no-money paper simulator. It reads public BTC-USD market data from Coinbase,
makes a simple momentum signal, waits about five minutes, and records a simulated result.

## Important
- It never logs into Underdog and never places real bets.
- The 1.90x multiplier is illustrative only, not an Underdog payout.
- Settlement is a simplified comparison against the entry price, not Underdog's exact
  market rules, strike, fees, or settlement source.
- GitHub scheduled workflows are best-effort, not guaranteed real-time or uninterrupted.
  This workflow is scheduled every 10 minutes and spends about five minutes per run.
- To use GitHub-hosted standard runners without the private-repository included-minutes
  allowance, make the repository public. Anyone can view the code and CSV results.
- GitHub may delay scheduled runs; inactive public repositories can have schedules disabled.
- It stops recording once 100 settled predictions have been reached.

## Setup
1. Create a **public** GitHub repository (no secrets or personal data in this project).
2. Upload `main.py`, `README.md`, and `.github/workflows/btc-paper-simulator.yml`, preserving
   the `.github/workflows` folder path.
3. In the repository, open **Actions** and enable workflows if prompted.
4. Open **BTC paper simulator** and choose **Run workflow** for the first run.
5. Open the workflow run to inspect logs. Results are committed to
   `btc_paper_predictions.csv` whenever a signal is generated and settled.

The workflow also runs on a 10-minute schedule. If you need truly continuous, dependable
5-minute monitoring, use a paid always-on server and account for its cost.
