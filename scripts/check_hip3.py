import gzip, json
from collections import Counter
from pathlib import Path

prefixes = Counter()
hip3 = Counter()
for fp in sorted(Path("/home/cloudshell-user/hlp_fills").glob("*.jsonl.gz")):
    with gzip.open(fp, "rt") as f:
        for line in f:
            r = json.loads(line)
            if not r["is_hlp"]:
                continue
            coin = r["coin"]
            if ":" in coin:
                hip3[coin] += 1
                prefixes[coin.split(":")[0]] += 1
            else:
                prefixes["native"] += 1

print("Native vs HIP-3 HLP fills:")
for k, v in prefixes.most_common():
    print(f"  {k:12s} {v:,}")
if hip3:
    print("\nHIP-3 markets HLP touched:")
    for k, v in hip3.most_common(20):
        print(f"  {k:20s} {v:,}")
else:
    print("\nHLP did zero HIP-3 fills in the window.")
