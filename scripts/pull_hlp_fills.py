import json, gzip, subprocess, tempfile, io, lz4.frame
from datetime import date, timedelta
from pathlib import Path

HLP_ADDRS = {
    "0xdfc24b077bc1425ad1dea75bcb6f8158e10df303": "HLP",
    "0x010461c14e146ac35fe42271bdc1134ee31c703a": "Strategy A",
    "0x31ca8395cf837de08b24da3f660e77761dfb974b": "Strategy B",
    "0x469f690213c467c39a23efacfd2816896009d7d8": "Strategy X",
    "0x2e3d94f0562703b25c83308a05046ddaf9a8dd14": "Liquidator",
    "0xb0a55f13d22f66e6d495ac98113841b2326e9540": "Liquidator 2",
    "0x5e177e5e39c0f4e421f5865a6d8beed8d921cb70": "Liquidator 3",
    "0x2ed5c4484ea3ff8b57d5f2fb152a40d9f2b68308": "Liquidator 4",
}
S3 = "s3://hl-mainnet-node-data/node_fills_by_block/hourly"
REGION = "ap-northeast-1"
OUT = Path.home() / "hlp_fills"
OUT.mkdir(exist_ok=True)

def process_hour_stream(date_str, hour, out_fp):
    count = 0
    with tempfile.TemporaryDirectory() as td:
        local = f"{td}/{hour}.lz4"
        subprocess.run(["aws", "s3", "cp", f"{S3}/{date_str}/{hour}.lz4", local,
                        "--request-payer", "requester", "--region", REGION,
                        "--quiet"], check=True)
        with lz4.frame.LZ4FrameFile(local, "rb") as raw:
            for line in io.TextIOWrapper(raw, encoding="utf-8"):
                blk = json.loads(line)
                events = blk.get("events") or []
                hlp_tids = {fill["tid"] for addr, fill in events if addr.lower() in HLP_ADDRS}
                if not hlp_tids:
                    continue
                for addr, fill in events:
                    if fill["tid"] in hlp_tids:
                        rec = {
                            "block_time": blk["block_time"],
                            "block_number": blk["block_number"],
                            "trader": addr.lower(),
                            "is_hlp": addr.lower() in HLP_ADDRS,
                            "hlp_name": HLP_ADDRS.get(addr.lower()),
                            "coin": fill["coin"],
                            "px": float(fill["px"]),
                            "sz": float(fill["sz"]),
                            "side": fill["side"],
                            "dir": fill["dir"],
                            "closedPnl": float(fill["closedPnl"]),
                            "fee": float(fill["fee"]),
                            "crossed": fill["crossed"],
                            "tid": fill["tid"],
                            "oid": fill["oid"],
                        }
                        out_fp.write(json.dumps(rec) + "\n")
                        count += 1
    return count

def process_day(date_str):
    out = OUT / f"{date_str}.jsonl.gz"
    tmp = OUT / f"{date_str}.jsonl.gz.tmp"
    total = 0
    with gzip.open(tmp, "wt") as fo:
        for hour in range(24):
            try:
                c = process_hour_stream(date_str, hour, fo)
                total += c
                print(f"  {date_str}/{hour:02d}: {c:,} matched fills", flush=True)
            except Exception as e:
                print(f"  {date_str}/{hour:02d}: FAILED {e}", flush=True)
    tmp.rename(out)
    print(f"  WROTE {out} — {total:,} fills, {out.stat().st_size/1e6:.1f} MB", flush=True)

def main(start, end):
    d = start
    while d <= end:
        ds = d.strftime("%Y%m%d")
        if (OUT / f"{ds}.jsonl.gz").exists():
            print(f"{ds}: already done, skipping", flush=True)
        else:
            print(f"{ds}: processing", flush=True)
            process_day(ds)
        d += timedelta(days=1)

if __name__ == "__main__":
    main(date(2026, 10, 15), date(2026, 11, 15))
