import gzip, json
from collections import defaultdict
from pathlib import Path

COIN_PNL = defaultdict(lambda: defaultdict(float))
COIN_VOL = defaultdict(lambda: defaultdict(float))
LIQ2 = "0xb0a55f13d22f66e6d495ac98113841b2326e9540"

for day in ["20261108", "20261109", "20261110"]:
    fp = Path.home() / "hlp_fills" / f"{day}.jsonl.gz"
    with gzip.open(fp, "rt") as f:
        for line in f:
            r = json.loads(line)
            if r["trader"] == LIQ2:
                COIN_PNL[day][r["coin"]] += r["closedPnl"]
                COIN_VOL[day][r["coin"]] += r["sz"] * r["px"]

for day in ["20261108", "20261109", "20261110"]:
    print(f"\n=== {day} ===")
    print(f"  {'Coin':10s} {'PnL ($)':>15s} {'Notional ($)':>18s}")
    rows = sorted(COIN_PNL[day].items(), key=lambda x: -abs(x[1]))[:10]
    for coin, pnl in rows:
        print(f"  {coin:10s} {pnl:>15,.0f} {COIN_VOL[day][coin]:>18,.0f}")
