import json, urllib.request, datetime
from zoneinfo import ZoneInfo
tickers=["ORCL","QBTS","SOXX","URA","AMZN","META","MSFT","UBER","QQQM","SPYM"]
prices={}
today=datetime.datetime.now(ZoneInfo("America/New_York")).date()
for t in tickers:
    url=f"https://query1.finance.yahoo.com/v8/finance/chart/{t}?interval=1m&range=1d&includePrePost=true"
    req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"})
    with urllib.request.urlopen(req,timeout=20) as r:
        meta=json.load(r)["chart"]["result"][0]["meta"]
    price=meta.get("fulldayPrice") or meta.get("regularMarketPrice")
    # cierre previo: meta.previousClose del chart 1d es el cierre de ayer.
    # Las velas diarias a veces traen close=None para ayer y caían a anteayer.
    prev=meta.get("previousClose") or meta.get("chartPreviousClose")
    if not prev:
        url2=f"https://query1.finance.yahoo.com/v8/finance/chart/{t}?interval=1d&range=5d"
        req2=urllib.request.Request(url2,headers={"User-Agent":"Mozilla/5.0"})
        with urllib.request.urlopen(req2,timeout=20) as r:
            res=json.load(r)["chart"]["result"][0]
        stamps=res.get("timestamp",[]); closes=res["indicators"]["quote"][0]["close"]
        pairs=[(datetime.datetime.fromtimestamp(s,ZoneInfo("America/New_York")).date(),c) for s,c in zip(stamps,closes) if c]
        for d,c in reversed(pairs):
            if d<today:
                prev=c; break
        if prev is None and pairs: prev=pairs[-1][1]
    if price and prev:
        prices[t]={"price":round(float(price),4),"prev_close":round(float(prev),4)}
out={"updated_at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"source":"Yahoo Finance","prices":prices}
open("prices.json","w").write(json.dumps(out,indent=2))
print(out)
