# Q3 Technical Memo — Skill vs Crypto Exposure Across Hyperliquid Vaults

**Author:** Violla Tania
**Course:** FINTECH 565 Advanced Blockchain, Fall 2026 (Prof. Reid Tymcio)
**Group:** 8 (with Samruddhi Shrawne)
**Date:** November 23, 2026
**Data snapshot:** November 8, 2026 for vault returns; PF1 fills from September 6 to November 22, 2026

## 1. Research question

Reid's Q3 for the final paper: **once risk is accounted for, which vaults show genuine skill rather than exposure to crypto prices?**

"Risk" here means two things:
- **Total risk:** how much a vault's returns swing. A vault earning 40% with wild swings may be worse than one earning 30% steadily. The Sharpe ratio handles this, and Q2 reports it.
- **Market risk:** how much of a vault's return simply follows crypto prices. A vault that doubles when HYPE doubles is holding HYPE, not showing skill; a depositor could get that by buying HYPE and paying no profit share. Separating this out is the core of Q3.

On top of both, we check whether what remains is more than luck.

## 2. Data

### 2.1 Vault returns

We use the deposit-adjusted period returns built in Q2 (see `q2_tech_memo.md` §2–3). The data covers 77 vaults (66 open and 11 closed with usable returns), with up to about 100 return periods each, and each return is already net of the T-bill rate for its own dates. Rankings and the skill verdict focus on the 27 vaults with at least one year of history.

### 2.2 Crypto factors

Daily BTC and HYPE closing prices come from Hyperliquid's info API (`candleSnapshot`, 1-day candles). BTC is the broad crypto market; HYPE is Hyperliquid's own token, which many vaults trade with leverage. HYPE only exists from December 2024.

### 2.3 PF1 fills

To see what the top-ranked vault actually does, we pulled PF1's own trading record from three info API endpoints:

| Endpoint | What it gives |
|---|---|
| `userFillsByTime` | Every fill: coin, side, size, price, fee, realized PnL, maker or taker |
| `userFunding` | Funding paid or received per coin |
| `clearinghouseState` | Open positions and leverage at the time of the pull |

The API returned 20,872 fills from September 6 to November 22, 2026. It does not reach back to PF1's start in June 2025.

## 3. Methodology

### 3.1 Factor regression

For each vault we regress its excess return in each period on the excess return of BTC (and HYPE) over the same dates. The model has two parts:
- **Beta** measures how much of the vault's return moves with each coin. For example, a beta to HYPE of 1 means the vault gains about 1% when HYPE gains 1%.
- **Alpha** is the return left over after removing the BTC and HYPE effect, expressed per year. That is our measure of skill.

Because periods have different lengths, the regression weights each period by 1/length and uses heteroskedasticity-robust (HC1) standard errors.

### 3.2 Two windows

- **Full history, BTC only:** each vault's whole track record. HYPE cannot be used here because it did not exist before December 2024.
- **Since December 2024, BTC and HYPE:** the window where both factors exist.

### 3.3 Reading the output

| Output | What it tells us |
|---|---|
| Alpha (per year) | Return not explained by BTC or HYPE |
| t-stat on alpha | Above 2: alpha is unlikely to be zero |
| Beta to BTC / HYPE | How much the vault rides each coin |
| R² | Share of the vault's return swings explained by BTC and HYPE. Above 0.5: mostly a market bet |
| Appraisal ratio | Alpha divided by the volatility BTC and HYPE do not explain, i.e. skill per unit of non-market risk |

### 3.4 Luck check

We also use Q2's bootstrapped 95% confidence interval on each vault's Sharpe ratio. A vault "shows skill" only if its interval sits entirely above zero.

### 3.5 PF1 profile

From PF1's fills we measure:
- which coins it trades;
- its maker share and typical trade size;
- whether it goes long, short or both;
- how long it holds a position (from opening to the fill that brings the position back to zero);
- how its profit splits between trading, funding and fees;
- what it held at the end of the window.

## 4. Results

### 4.1 HLP

| Window | Alpha (per year) | t-stat | Beta BTC | Beta HYPE | R² |
|---|---:|---:|---:|---:|---:|
| Full history (BTC only) | 29.5% | 3.27 | −0.05 | n/a | 0.02 |
| Since Dec 2024 (BTC + HYPE) | 6.9% | 1.31 | −0.07 | 0.02 | 0.06 |

BTC and HYPE explain almost none of HLP's returns. Its full-history alpha is large and significant. Since December 2024 alpha has fallen to 6.9% a year and is no longer distinguishable from zero.

### 4.2 Across vaults

- **Only 5 of 27 vaults have a Sharpe interval entirely above zero:** PF1, HLP, 69 Jump Street, Growi HF and Citadel. Two are reliably negative (Hyperliquidity Trader and FC Genesis - Quantum). The other 20 cannot be told apart from luck.
- **Only one vault has significant alpha since December 2024:** PF1 (31.6% a year, t = 3.52).
- **Four vaults are mostly market bets** (R² above 0.5):

| Vault | Beta BTC | Beta HYPE | R² |
|---|---:|---:|---:|
| Long HYPE & BTC \| Short Garbage | −0.91 | 0.96 | 0.65 |
| Delta_01 | 0.77 | 0.35 | 0.61 |
| Long LINK Short XRP | 4.80 | 0.08 | 0.55 |
| BULBUL2DAO | 0.09 | 0.59 | 0.53 |

### 4.3 PF1: what the top vault actually does

| Measure | Value |
|---|---|
| Coins traded | 27, mostly altcoins (largest: ENA, ZEC, UNI, ONDO, XMR; none above 10% of notional) |
| Direction | Long only: 100% of notional is opening or closing long positions |
| Execution | 65% maker fills; median trade $379; about 270 fills a day |
| Holding period | Median 2 hours; 90th percentile 21 hours |
| PnL over the window | Realized trading +$22.1k, funding −$1.4k, fees −$3.8k, net +$16.9k |
| Open at the end of the window | 9 long positions, $420k notional, about −$62k unrealized |
| Size | TVL about $0.7M (0.5% of HLP); open to deposits; ~100 depositors with a median balance of about $970 |

PF1 runs a **long-only, short-horizon grid strategy**: it buys small dips with limit orders and sells the bounce a few hours later. In a market that moves sideways this earns small, frequent gains, which produces a high Sharpe ratio and a low measured beta. When prices trend down, the positions it bought are not sold and pile up as losing inventory. At the end of the window, unrealized losses were almost four times its realized profit. This is not funding carry, since PF1 paid funding.

## 5. Answer to Q3

**Very few vaults show genuine skill once risk is accounted for.** HLP did over its full history: a 29.5% annual alpha with no exposure to BTC or HYPE. Since December 2024, however, its alpha is no longer significant. Across the venue, only 5 of 27 vaults have Sharpe ratios clearly above zero, and several highly ranked vaults are leveraged bets on HYPE or BTC. The one vault with significant recent alpha, PF1, turns out to be a long-only grid strategy whose losses only show up when the market trends down. Its strong record more likely reflects the market regime than durable skill.

## 6. Limitations

- **Two factors only.** BTC and HYPE do not capture exposure to altcoins or to volatility. A vault that is long altcoins in general, like PF1, can show "alpha" that is really an altcoin or short-volatility premium.
- **Short HYPE window.** The BTC + HYPE regression uses 30 to 99 periods per vault (53 for HLP), so t-stats are modest.
- **Tail risk not in the sample.** Bootstrapped intervals only resample what has already happened. A strategy that has not yet met a bad market can look safe.
- **PF1 coverage.** The API returned fills only from September 6, 2026. Confirming that PF1 ran the same strategy during its best months (June 2025 – August 2026) needs the S3 fill archive (same pipeline as Q1, with PF1's address added).
- **PF1 snapshot.** Open positions and unrealized PnL come from a single snapshot (November 23, 2026).

## 7. Reproducibility

Every number in this memo can be rebuilt from public data. Steps:

1. Run `notebooks/q2_vault_performance.ipynb` first (see the Q2 memo). It writes `outputs/q2_period_returns.csv`, which this notebook reads.
2. Run `notebooks/q3_skill_regression.ipynb` top to bottom. It writes its tables and figures to `outputs/` (files starting with `q3_`).

BTC and HYPE candles and PF1's fills, funding and positions are read from the shared cache in `data/q2q3_api_cache/`. PF1's pull date is fixed by `PF1_AS_OF` in the notebook; set it to `None` to pull PF1 up to today, in which case the numbers will differ.

Approximate cost: $0. Approximate run time: under 1 minute from the cache.
