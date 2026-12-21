import json, urllib.request, datetime
tickers=["ORCL","QBTS","SOXX","URA","AMZN","META","MSFT","UBER","QQQM","SPYM"]
prices={}
for t in tickers:
    url=f"https://query1.finance.yahoo.com/v8/finance/chart/{t}?interval=1m&range=1d&includePrePost=true"
    req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"})
    with urllib.request.urlopen(req,timeout=20) as r:
        meta=json.load(r)["chart"]["result"][0]["meta"]
    price=meta.get("fulldayPrice") or meta.get("regularMarketPrice")
    prev=meta.get("regularMarketPrice") if meta.get("fulldayPrice") else meta.get("previousClose")
    if price and prev:
        prices[t]={"price":round(float(price),4),"prev_close":round(float(prev),4)}
out={"updated_at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"source":"Yahoo Finance","prices":prices}
open("prices.json","w").write(json.dumps(out,indent=2))
print(out)
