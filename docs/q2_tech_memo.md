# Q2 Technical Memo — HLP vs Peer Vault Performance

**Author:** Violla Tania
**Course:** FINTECH 565 Advanced Blockchain, Fall 2026 (Prof. Reid Tymcio)
**Group:** 8 (with Samruddhi Shrawne)
**Date:** November 23, 2026
**Data snapshot:** November 8, 2026 (vault histories from inception to that date)

## 1. Research question

Reid's Q2 for the final paper: **how has HLP performed since inception versus other vaults, and which vaults did best and worst?** HLP is often described as the best place to park capital on Hyperliquid. We wanted to test that claim against every other vault on the venue, adjusting for deposits and withdrawals, and without letting the vaults that closed drop out of the comparison.

## 2. Data

All data comes from Hyperliquid's public endpoints and FRED. No API keys are needed.

### 2.1 Vault universe

We pulled the full vault list from Hyperliquid's stats snapshot (`https://stats-data.hyperliquid.xyz/Mainnet/vaults`). It holds 9,478 vaults: 3,058 open and 6,420 closed. For each vault it gives the name, address, current TVL, open or closed status, creation time, and parent-child relationship.

We used this list rather than the platform's vault page because the page shows only vaults that are still open. Ranking only survivors would make the average vault look better than depositors actually experienced.

### 2.2 Vault histories

For each vault in the sample, the info API endpoint `vaultDetails` returns cumulative PnL and account value since inception (the `allTime` series). The series has about 100 points per vault, spaced one to two weeks apart and not evenly. The same response also gives:
- the leader's share of the vault (`leaderFraction`);
- the 100 largest depositors and their current equity (`followers`);
- the vault's sub-vault addresses (`relationship`).

### 2.3 Risk-free rate

Excess returns use the 3-month US Treasury yield from FRED (`DGS3MO`, daily). Since HLP launched in May 2023 it averages 4.63%. Each return period is matched to the yield over its own dates.

### 2.4 HLP sub-vaults

HLP is one parent vault with seven child vaults: Strategy A, B and X, and Liquidators 1 to 4. We pulled each child's history from `vaultDetails` to see where HLP's profit comes from.

### 2.5 Venue size

To put HLP's capital in context, we took one snapshot of open interest and 24-hour volume for every market on November 9, 2026. The source is `metaAndAssetCtxs`, called for the core perps and for each builder-deployed (HIP-3) DEX listed by `perpDexs`.

### 2.6 Sample

| Sample | Rule | Vaults |
|---|---|---:|
| Ranked open vaults | Open, at least 180 days old, TVL of at least $100k | 66 |
| Closed-vault sample | Random sample of closed vaults, for the survivorship check | 40 |
| Closed vaults usable in the comparison | At least 8 return periods after the $10k capital floor | 5 |
| Full-history ranking | At least 1 year of usable returns | 27 |
| Common window | Alive for the whole window Nov 9, 2025 – Nov 8, 2026 | 33 (incl. HLP) |

HLP's seven sub-vaults are excluded from the peer set, since they are part of HLP.

## 3. Methodology

### 3.1 Returns that ignore deposits and withdrawals

Account value moves when depositors add or pull money, not only when the vault trades well. For each pair of consecutive observations we split the change in account value into PnL and net flow (flow = change in account value − change in PnL). We then compute the return as PnL divided by the capital at work, using Modified Dietz, which assumes flows arrive mid-period:

return = ΔPnL / (opening account value + ½ × net flow)

We drop periods with less than $100k of capital at risk ($10k for closed vaults). Very small balances produce extreme percentage returns that say nothing about the strategy.

### 3.2 Uneven time spacing

The API's points are not evenly spaced, so a fixed annualisation factor (such as √52) would be wrong. We model each period's log return as having a mean and variance proportional to its length. Annual mean return is the total log return divided by total years. Annual volatility is estimated from each period's deviation, scaled by the square root of its length.

### 3.3 Two windows

- **Full history:** each vault from its first usable period. This shows the whole track record, but it favours vaults that existed in strong years.
- **Common window:** the last 12 months, using only vaults alive throughout. Everyone faces the same market, so HLP's strong 2023–24 history cannot flatter it.

### 3.4 Sharpe ratio and how sure we are of it

Sharpe ratio = annual excess return over T-bills ÷ annual volatility. With about 100 points per vault, a single Sharpe estimate is noisy. We therefore bootstrap a 95% confidence interval: we resample the return history in blocks of 4 periods, 2,000 times, which keeps short runs of good or bad periods together. A range entirely above zero means the result is unlikely to be luck.

### 3.5 Survivorship check

We compare the median open vault with the median closed vault, using the same metrics. Of the 40 closed vaults sampled, only 5 had enough history (at least 8 return periods with $10k or more at risk) to compute these metrics; most closed vaults were small or short-lived.

### 3.6 Is HLP's parent series consolidated?

We compared the parent's account value and PnL with the sum of its seven children. Account values agree within 5%, so we use the parent series as "HLP".

## 4. Results

### 4.1 HLP vs peers

| Window | Annual return | Volatility | Sharpe (95% CI) | Max drawdown | Rank |
|---|---:|---:|---:|---:|---:|
| Full history (May 2023 – Nov 2026, 3.5 yrs) | 38.7% | 17.5% | 1.61 (1.04 – 2.44) | −5.9% | 2 of 27 |
| Last 12 months | 9.3% | 12.4% | 0.41 | −0.5% | 15 of 33 |

Over its full life HLP is one of the best vaults on the venue, with by far the smallest drawdown. Over the last 12 months it is mid-table, earning a little over twice the T-bill rate.

### 4.2 Best and worst vaults

- **Best on full-history Sharpe:** PF1 (2.46, but only 1.4 years of history), HLP (1.61), 69 Jump Street (1.61).
- **Best in the last 12 months:** PF1 (1.69), +convexity (1.55), Elsewhere (1.50).
- **Worst:** FC Genesis - Quantum (Sharpe −2.54), Long LINK Short XRP (−1.08, about −95% a year), Hyperliquidity Trader (−0.91, a −99.9% drawdown).
- **Rankings do not persist.** Elsewhere moves from −0.06 (full history) to 1.50 (last 12 months), and Delta_01 from 0.97 to −0.12. One good year says little about the next.

### 4.3 Survivorship

| Group (median vault) | Annual return | Sharpe | Max drawdown |
|---|---:|---:|---:|
| Open vaults (62 with enough history) | +8.4% | 0.17 | −28.0% |
| Closed vaults (5 with enough history, from a sample of 40) | −67.6% | −0.38 | −71.3% |

Two-thirds of all vaults have closed, and the closed vaults we could measure lost most of their capital. A list of surviving vaults overstates what depositors earned. The closed-vault figures rest on only 5 vaults, so they show the direction of the bias, not its size.

### 4.4 Where HLP's profit comes from

This is HLP's lifetime PnL by sub-vault, from `vaultDetails`. For what each sub-vault does in the 30-day fill window, see the Q1 memo §4.1.

| Sub-vault | Lifetime PnL | Share of HLP |
|---|---:|---:|
| Liquidators 1–4 | +$76.0M | 54% |
| Strategy A | +$4.3M | 3% |
| Strategy B | −$4.4M | −3% |
| Strategy X | +$0.8M | 1% |
| Booked at parent level | +$63.8M | 45% |
| **HLP total** | **+$140.4M** | **100%** |

Liquidations, not market making, produced over half of HLP's lifetime profit; Strategies A and B net to roughly zero. The 30-day fill data in Q1 shows the same pattern. The $63.8M booked at the parent level cannot be attributed with these data.

HLP's profit is also lumpy. Since January 2025, two two-week periods produced $60.2M of its $90.5M. One of them includes the October 10, 2025 liquidation cascade; in that period the liquidator vaults earned $41.0M of HLP's $41.4M.

### 4.5 Flows and ownership

- **Money is leaving.** Since the September 2025 peak, depositors withdrew a net $518M while HLP earned $64M. HLP now holds about $150M.
- **Ownership is concentrated.** The protocol's leader address holds 0.24% of HLP. The 100 largest depositors hold 60.4% ($90.5M), each with at least $0.3M, and none of them is another vault. A small number of large holders can move HLP's capital quickly.

### 4.6 Venue size

On November 9, 2026, open interest was $14.2B in total, of which $9.6B was in core perps and $4.4B on trade.xyz. HLP's $150M equals about 1.6% of core open interest, the markets it backstops.

## 5. Answer to Q2

**Over its whole life HLP has been one of the best vaults on Hyperliquid, but over the last 12 months it is average.** It ranks second of 27 on full-history Sharpe with a drawdown of only −5.9%, yet 15th of 33 over the last year. Its profit comes mostly from liquidations, arrives in a few large jumps, and has not stopped depositors from withdrawing. Across the venue, most vaults that looked good have closed, and rankings change from year to year.

## 6. Limitations

- **Sparse histories.** About 100 points per vault, one to two weeks apart. We cannot see swings within a period, so volatility and drawdowns are understated for active vaults.
- **Sample filters.** Ranked vaults must be 180+ days old with $100k+ TVL. Closed vaults enter only through a sample of 40, of which only 5 had enough history to measure. A larger closed sample would size the survivorship bias more reliably.
- **Parent-level PnL.** We cannot break down the $63.8M booked at HLP's parent level.
- **Ownership.** The API lists only the 100 largest depositors, and an address is not a person. We measure concentration, not the split between retail and institutional depositors.
- **Snapshots.** Venue open interest is one snapshot. Market-share figures (about one-third of DEX perp volume, 57% of open interest) come from DefiLlama via Shrawne (2026) and still need a direct check.

## 7. Reproducibility

Every number in this memo can be rebuilt from public data. Steps:

1. Download `q2q3_api_cache_2026-11-08.zip` from the shared Drive folder and unzip it so the files sit in `data/q2q3_api_cache/`.
2. `pip install -r requirements.txt`
3. Run `notebooks/q2_vault_performance.ipynb` top to bottom. It writes every table and figure to `outputs/` (files starting with `q2_`), plus `q2_period_returns.csv` for Q3.

The venue snapshot (§2.5) is read from the cache files `ctxs_*_20261109.json` and `perpDexs_20261109.json`, which must be in the shared cache. The notebook reads every API response from the cache and measures dates from the snapshot time (`AS_OF`), so a re-run on the cache gives exactly the numbers above. With `AS_OF = None` and no cache, it pulls fresh data; vault histories change daily, so the numbers will differ.

Approximate cost: $0. Approximate run time: about 1 minute from the cache, or about 5 minutes for a fresh pull (about 110 API calls, paced at 1 per second).
