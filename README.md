# HLP Vault Analysis

Analysis of Hyperliquid's HLP (Hyperliquidity Provider) vault and its sub-vaults (Strategy A/B/X, Liquidators 1–4), built from on-chain node fill data covering 2026-10-15 → 2026-11-15.

## Research questions

1. **Q1 — Trade-level analysis of HLP sub-vaults.** Fill counts, realized PnL, maker/taker mix, coin exposure, and counterparty behavior for each sub-vault.
2. **Q2 — Vault performance ranking.** How HLP ranks against 9,478 peer vaults on return and risk-adjusted metrics.
3. **Q3 — Factor regression.** Regress HLP returns on BTC and HYPE returns to measure market beta versus idiosyncratic alpha.

## Data

Daily fill files (`data/YYYYMMDD.jsonl.gz`, gzip-compressed JSONL; one row per side of each fill involving an HLP address) are **not committed** to this repo. They live in the S3 bucket **`samruddhi-hlp-backup`**. Download them into `data/` before running the notebooks.

They were produced by `scripts/pull_hlp_fills.py` from `s3://hl-mainnet-node-data/node_fills_by_block/` (requester-pays).

> Note: the files for 2026-10-15 → 2026-10-23 are currently empty, so the usable window is 2026-10-24 → 2026-11-15 (23 days).

## Layout

```
data/        raw daily fills (git-ignored)
scripts/     data-pull and inspection scripts
notebooks/   analysis notebooks (start with q1_trade_level.ipynb)
outputs/     figures and tables (git-ignored)
```

## How to run

```bash
cd ~/hlp-vault-analysis
python3 -m venv .venv            # first time only
source .venv/bin/activate
pip install -r requirements.txt  # first time only
jupyter notebook notebooks/      # or open the folder in VS Code and select the .venv kernel
```

Loading the full dataset takes about 2–3 minutes and needs about 5 GB of free RAM at peak. The resulting DataFrame uses about 1.1 GB.
