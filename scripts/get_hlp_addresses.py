import json, urllib.request

HLP = "0xdfc24b077bc1425ad1dea75bcb6f8158e10df303"
URL = "https://api.hyperliquid.xyz/info"

def post(payload):
    req = urllib.request.Request(URL, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())

d = post({"type": "vaultDetails", "vaultAddress": HLP})
rel = d.get("relationship") or {}
children = (rel.get("data") or {}).get("childAddresses", [])
print("Parent:", HLP, "HLP")
for addr in children:
    sub = post({"type": "vaultDetails", "vaultAddress": addr})
    print(f"Child:  {addr}  {sub.get('name', '?')}")