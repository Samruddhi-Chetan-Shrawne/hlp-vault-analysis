# Q1 Technical Memo — HLP Trade-Level Analysis

**Author:** Samruddhi Shrawne
**Course:** FINTECH 565 Advanced Blockchain, Fall 2026 (Prof. Reid Tymcio)
**Group:** 8 (with Violla Tania)
**Date:** November 23, 2026
**Window:** October 15 – November 15, 2026 (32 calendar days, 30 trading days with data)

## 1. Research question

Reid's Q1 for the final paper: **does HLP take the other side of customer trades?** The public framing of Hyperliquid's protocol-owned vault treats it as a passive liquidity provider that earns by being a counterparty to retail flow. We wanted to test that at the fill level rather than the vault-aggregate level.

## 2. Data

### 2.1 Vault addresses

HLP is not a single pool. Pulled the full set of HLP vault addresses from Hyperliquid's `vaultDetails` info API endpoint on November 15, 2026. The result is one parent address plus seven child sub-vault addresses, for eight addresses total.

| Role | Count | Addresses |
|---|---|---|
| Parent (holds capital, allocates to children) | 1 | HLP |
| Market-making strategies | 3 | Strategy A, B, X |
| Liquidator backstops | 4 | Liquidator 1, 2, 3, 4 |

The labels Strategy A/B/X and Liquidator 1-4 come from Hyperliquid's own dashboard metadata, not our naming.

### 2.2 Fill archive

Hyperliquid publishes every block's fills to a requester-pays S3 bucket at `s3://hl-mainnet-node-data/node_fills_by_block/hourly/`, organized as `{YYYYMMDD}/{HH}.lz4`. Each hour is an LZ4-compressed stream of JSON blocks, one block per line.

Pulled every hour from October 15 00:00 to November 15 23:59 UTC. That's 32 × 24 = 768 hourly files. For each block, we kept the records on both sides of every fill whose trader address matched one of HLP's eight addresses, writing out one gzipped JSONL file per calendar day.

### 2.3 Pipeline

Pull script: `scripts/pull_hlp_fills.py` (CloudShell, then moved to WSL for analysis).
- Streams the LZ4 archive via `lz4.frame.LZ4FrameFile` rather than full-file decompress, which prevented out-of-memory crashes on large hours.
- Writes a per-day tmp file first; renames to final only if at least one HLP fill was found. An earlier bug wrote 40-byte empty gzips when every hour failed; the fix was to `unlink()` the tmp file rather than rename it when `total_fills == 0`.
- Nine days (Oct 15-23) hit that bug on the first pass and were re-pulled on Nov 22. Final dataset has 32 daily files, each 17-28 MB, totaling 21.77M rows.

Data is preserved on S3 at `s3://samruddhi-hlp-backup/hlp_fills/` and mirrored into the repo at `data/` (gitignored).

### 2.4 Row schema

Each row is one trader's side of one match. Key fields:

| Column | Type | Meaning |
|---|---|---|
| `tid` | int | Trade ID. One match = one `tid` appearing on two rows (both sides). |
| `trader` | str (addr) | The address on this side of the fill. |
| `is_hlp` | bool | True if `trader` is one of HLP's eight addresses. |
| `hlp_name` | str | Which sub-vault (null if `is_hlp == False`). |
| `coin` | str | Market. Contains `:` for HIP-3 (builder-deployed) markets. |
| `px`, `sz` | float | Fill price, size (coin units). |
| `side` | `B`/`A` | Buy or sell. |
| `dir` | str | Order intent: "Open Long", "Close Short", "Liquidation", etc. |
| `closedPnl` | float | Realized PnL on this fill (nonzero only when closing). |
| `fee` | float | Fee this trader paid (negative = rebate). |
| `crossed` | bool | True = taker (aggressor), False = maker (passive). |
| `block_time`, `block_number` | ts, int | Block metadata. |

## 3. Methodology

### 3.1 What counts as a "fill"

Since each match produces two rows, we are careful about what "a fill" means in any statistic:

- **HLP fill count** = rows where `is_hlp == True`. This is the number of matches HLP participated in.
- **Universe of matches in window** = `tid.nunique()` across all 21.77M rows. This gives total Hyperliquid match activity in the window across any market HLP touched.
- **Fill count by sub-vault** = `is_hlp == True`, grouped by `hlp_name`. Mutually exclusive since one address belongs to one sub-vault.

### 3.2 PnL attribution

`closedPnl` is populated only on the row that closes a position, so summing it over `is_hlp == True` rows gives HLP's realized PnL for the window. We report `closedPnl - fee` as net PnL. We do not estimate mark-to-market on open positions at window boundaries because we do not have the sub-vault inventory snapshots at every tick; the paper's Q2/Q3 analysis uses the vault's own reported account value series for that.

### 3.3 Maker ratio

Maker share for a sub-vault is `(crossed == False) / total_fills` within that sub-vault. For the market-making strategies this ranges 33-36%, which is in-line with mid-tier dealer activity (a true pure maker is near 100%; a liquidator is near 0%).

### 3.4 Capture rate (Nov 8 event)

Capture rate = PnL realized / notional absorbed. For Nov 8, notional is computed as the dollar sum of `sz * px` across Liquidator 2's ETH fills over that day. PnL is the sum of `closedPnl` on those fills. This is the discount at which Liquidator 2 took the position onto its book, averaged across the hours it took to work out of the position.

## 4. Results

### 4.1 Sub-vault breakdown (30-day window)

| Sub-vault | Fills | Net PnL | Maker share | Role |
|---|---:|---:|---:|---|
| Strategy A | 5,299,232 | +$32K | 32.9% | Market making (hedged pair with B) |
| Strategy B | 5,553,768 | −$159K | 35.6% | Market making (hedged pair with A) |
| Strategy X | 0 | — | — | Dormant; $101M allocated, likely USDC lending |
| Liquidator 1 | 0 | — | — | Idle in window |
| Liquidator 2 | 13,244 | +$2,033K | 0.0% | Backstop (took Nov 8 ETH liquidation) |
| Liquidator 3 | 17,224 | −$550K | 0.1% | Backstop |
| Liquidator 4 | 0 | — | — | Idle in window |

**Combined Strategy A + B:** 10.85M fills, net −$128K. On any reasonable basis, this is break-even. The market-making arm of HLP earned essentially zero in the window.

**Combined liquidators:** 30.5K fills, net +$1.48M. All the money.

### 4.2 Nov 8 event

Single-day Liquidator 2 ETH activity:
- 41,044 ETH absorbed
- $87M notional
- $1.79M realized PnL
- **2.06% capture rate**

This one day's PnL alone exceeds HLP's entire 30-day net profit ($1.35M). Without Nov 8, HLP netted −$436K across all other days of the window.

### 4.3 Market scope

Zero HLP fills in any HIP-3 (builder-deployed) market. Every one of HLP's 10.88M fills occurred in Hyperliquid's native perp markets. This confirms Hyperliquid's stated policy that HLP does not provide liquidity to third-party HIP-3 markets.

## 5. Answer to Q1

**HLP does not take the other side of customer trades in the way the term is usually meant.** Its market-making arm — Strategies A and B — ran essentially flat on 10.85M fills, which is what a hedged dealer looks like, not a directional counterparty. The money came from the liquidator sub-vaults, which take distressed positions onto their book when the orderbook can't clear them at a reasonable price. HLP's edge is being the backstop of last resort for forced liquidations, not quoting both sides of retail flow.

This also explains why the March 2025 inverse event (HLP *lost* ~$4M on a similar whale ETH liquidation) looks like the same mechanism firing the wrong way. The backstop premium is tail-risk compensation, not a stable earnings stream.

## 6. Limitations

- **30-day window.** One liquidation event drives the finding. A longer window would let us characterize the distribution of capture rates and the frequency of inverse (loss-generating) events.
- **Strategy X assumption.** We infer USDC lending from zero perp fills on $101M of allocated capital, but we cannot directly observe the lending position from the fill archive. A future pass against Hyperliquid's native lending protocol state would confirm.
- **Market making classification.** We classify A and B as market-making from the maker ratio (33-36%) and the near-mirror PnL pattern. We do not have order-level data to confirm they are a formally hedged pair.
- **PnL attribution.** We rely on Hyperliquid's own `closedPnl` field. If there are accounting quirks around liquidation-vs-regular closing fills, our sub-vault totals would inherit them. Cross-check against vaultDetails equity series is consistent.

## 7. Reproducibility

Every result in this memo can be rebuilt from the scripts and the public S3 archive, no API keys needed. Steps:

1. `scripts/get_hlp_addresses.py` — pulls the current HLP parent and children from the info API.
2. `scripts/pull_hlp_fills.py` — walks the S3 archive for the chosen date range and writes daily JSONL.
3. `notebooks/q1_trade_level.ipynb` — loads the daily files and produces every table and metric in this memo.

Approximate cost: $0 (covered by AWS Free Tier credit on the requester-pays bucket). Approximate run time: 2 hours for the full pull (single CloudShell instance, no parallelism), 2 minutes to re-run the notebook.
