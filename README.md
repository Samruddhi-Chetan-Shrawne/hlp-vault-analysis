# HLP Vault Analysis

Analysis of Hyperliquid's HLP (Hyperliquidity Provider) vault and its sub-vaults (Strategy A/B/X, Liquidators 1–4), built from on-chain node fill data covering 2026-10-15 → 2026-11-15.

## Research questions

1. **Q1 — Trade-level analysis of HLP sub-vaults.** Fill counts, realized PnL, maker/taker mix, coin exposure, and counterparty behavior for each sub-vault.
2. **Q2 — Vault performance ranking.** How HLP ranks against peer vaults on deposit-adjusted return, risk and Sharpe ratio, over full history and the last 12 months, with a survivorship check on closed vaults.
3. **Q3 — Factor regression.** Regress vault returns on BTC and HYPE to separate skill (alpha) from crypto exposure (beta), and profile the top vault, PF1.

## Data

Daily fill files (`data/YYYYMMDD.jsonl.gz`, gzip-compressed JSONL; one row per side of each fill involving an HLP address) are **not committed** to this repo. They live in the S3 bucket **`samruddhi-hlp-backup`**. Download them into `data/` before running the notebooks.

They were produced by `scripts/pull_hlp_fills.py` from `s3://hl-mainnet-node-data/node_fills_by_block/` (requester-pays).

> Note: the files for 2026-10-15 → 2026-10-23 are currently empty, so the usable window is 2026-10-24 → 2026-11-15 (23 days).

Q2/Q3 use Hyperliquid's public info API and FRED (no API keys). The responses behind the paper's numbers are committed in `data/q2q3_api_cache/`:
- vault list, vault histories, BTC/HYPE candles and FRED T-bill yields: snapshot Nov 8, 2026
- open interest by market: snapshot Nov 9, 2026
- PF1 fills, funding and positions: pulled Nov 23, 2026

The notebooks read from this cache and pin their dates (`AS_OF`, `PF1_AS_OF`), so re-running reproduces the paper's numbers. 
To pull fresh data instead, set both to `None`; results will differ because vault histories change daily.

## Layout

```
data/                    Q1 raw daily fills (git-ignored; stored in S3: samruddhi-hlp-backup)
data/q2q3_api_cache/     Q2/Q3 cached API responses (committed; reproduces the paper's numbers)
scripts/                 Q1 data-pull and inspection scripts
notebooks/
  q1_trade_level.ipynb        Q1: HLP sub-vault trade-level analysis
  q2_vault_performance.ipynb  Q2: HLP vs peer vaults (run before Q3)
  q3_skill_regression.ipynb   Q3: skill vs BTC/HYPE exposure, PF1 profile
docs/                    technical memo per question (q1_, q2_, q3_tech_memo.md)
outputs/                 figures and tables the paper references, prefixed q1_/q2_/q3_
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
