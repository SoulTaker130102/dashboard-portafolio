import json, urllib.request, urllib.parse, datetime
from zoneinfo import ZoneInfo

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36",
    "Accept": "application/json",
}

def get_json(url, extra=None):
    h = dict(HEADERS)
    if extra:
        h.update(extra)
    req = urllib.request.Request(url, headers=h)
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.load(r)

# CNN Fear & Greed
fg = get_json(
    "https://production.dataviz.cnn.io/index/fearandgreed/graphdata",
    {"Referer": "https://www.cnn.com/markets/fear-and-greed"},
)["fear_and_greed"]

# Yahoo Finance indices
today = datetime.datetime.now(ZoneInfo("America/New_York")).date()
indices = {}
for key, symbol in [("vix", "^VIX"), ("sp500", "^GSPC"), ("nasdaq", "^IXIC")]:
    q = urllib.parse.quote(symbol, safe="")
    meta = get_json(
        f"https://query1.finance.yahoo.com/v8/finance/chart/{q}?interval=1m&range=1d&includePrePost=true"
    )["chart"]["result"][0]["meta"]
    price = meta.get("fulldayPrice") or meta.get("regularMarketPrice")
    res = get_json(
        f"https://query1.finance.yahoo.com/v8/finance/chart/{q}?interval=1d&range=5d"
    )["chart"]["result"][0]
    stamps = res.get("timestamp", [])
    closes = res["indicators"]["quote"][0]["close"]
    pairs = [
        (datetime.datetime.fromtimestamp(s, ZoneInfo("America/New_York")).date(), c)
        for s, c in zip(stamps, closes) if c
    ]
    prev = None
    for d, c in reversed(pairs):
        if d < today:
            prev = c
            break
    if prev is None and pairs:
        prev = pairs[-1][1]
    change_pct = round((price / prev - 1) * 100, 2) if price and prev else None
    indices[key] = {
        "price": round(float(price), 2) if price else None,
        "prev_close": round(float(prev), 2) if prev else None,
        "change_pct": change_pct,
        "market_time": meta.get("regularMarketTime"),
    }

out = {
    "updated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "source": "CNN Fear & Greed + Yahoo Finance",
    "fear_greed": {
        "score": round(float(fg["score"])),
        "rating": fg["rating"],
        "timestamp": fg["timestamp"],
        "previous_close": round(float(fg["previous_close"])),
    },
    **indices,
}
open("market.json", "w").write(json.dumps(out, indent=2))
print(json.dumps(out, indent=2))
