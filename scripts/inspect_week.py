import gzip, json
from collections import defaultdict
from pathlib import Path

HLP_FILLS = defaultdict(lambda: {"fills": 0, "pnl": 0.0, "fees": 0.0, "maker": 0, "taker": 0})
COIN_COUNTS = defaultdict(int)
DAILY_PNL = defaultdict(lambda: defaultdict(float))
total = 0
hlp_records = 0

folder = Path("/home/cloudshell-user/hlp_fills")
files = sorted(folder.glob("*.jsonl.gz"))
print(f"Processing {len(files)} files\n")

for fp in files:
    date = fp.name.split(".")[0]
    with gzip.open(fp, "rt") as f:
        for line in f:
            r = json.loads(line)
            total += 1
            if r["is_hlp"]:
                hlp_records += 1
                name = r["hlp_name"]
                d = HLP_FILLS[name]
                d["fills"] += 1
                d["pnl"] += r["closedPnl"]
                d["fees"] += r["fee"]
                if r["crossed"]:
                    d["taker"] += 1
                else:
                    d["maker"] += 1
                COIN_COUNTS[r["coin"]] += 1
                DAILY_PNL[date][name] += r["closedPnl"]

print(f"Total records: {total:,}")
print(f"HLP records: {hlp_records:,}\n")

print(f"{'Sub-vault':20s} {'Fills':>10s} {'Closed PnL':>16s} {'Fees':>12s} {'Maker%':>8s}")
for name, d in sorted(HLP_FILLS.items(), key=lambda x: -x[1]["fills"]):
    maker_pct = 100 * d["maker"] / max(1, d["maker"] + d["taker"])
    print(f"  {name:18s} {d['fills']:>10,} {d['pnl']:>16,.2f} {d['fees']:>12,.2f} {maker_pct:>7.1f}%")

print(f"\nTop 15 coins:")
for coin, count in sorted(COIN_COUNTS.items(), key=lambda x: -x[1])[:15]:
    print(f"  {coin:10s} {count:,}")

print(f"\nDaily PnL by sub-vault ($):")
dates = sorted(DAILY_PNL)
subs = sorted({n for d in DAILY_PNL.values() for n in d})
print(f"  {'Date':10s} " + "".join(f"{n[:13]:>14s}" for n in subs) + f" {'Total':>14s}")
for d in dates:
    vals = [DAILY_PNL[d].get(n, 0) for n in subs]
    print(f"  {d:10s} " + "".join(f"{v:>14,.0f}" for v in vals) + f" {sum(vals):>14,.0f}")
