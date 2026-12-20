#!/usr/bin/env python3
import json, os, time, urllib.request, urllib.parse, xml.etree.ElementTree as ET
from datetime import datetime, timezone

HEADERS={"User-Agent":"Mozilla/5.0 (compatible; WorldBrief/1.0)"}
def get_json(url):
    req=urllib.request.Request(url,headers=HEADERS)
    with urllib.request.urlopen(req,timeout=20) as r: return json.loads(r.read().decode("utf-8"))
def quote(name,ticker):
    try:
        url="https://query1.finance.yahoo.com/v8/finance/chart/"+urllib.parse.quote(ticker,safe="")+"?range=5d&interval=1d"
        d=get_json(url)["chart"]["result"][0]
        q=d["indicators"]["quote"][0]
        closes=[x for x in q.get("close",[]) if isinstance(x,(int,float))]
        if not closes: raise ValueError("No closing prices")
        price=closes[-1]; previous=closes[-2] if len(closes)>1 else None
        change=((price-previous)/previous*100) if previous else None
        return {"name":name,"ticker":ticker,"price":round(price,4),"change_pct":round(change,2) if change is not None else None,"currency":d.get("meta",{}).get("currency","")}
    except Exception as e:
        print("Quote failed:",ticker,str(e))
        return {"name":name,"ticker":ticker,"price":None,"change_pct":None,"currency":""}
def rss_articles():
    queries=["world economy geopolitics global business","reinsurance insurance market MGA catastrophe losses","central banks inflation interest rates currencies","global companies technology energy markets"]
    out=[]; seen=set()
    for q in queries:
        try:
            url="https://news.google.com/rss/search?q="+urllib.parse.quote(q)+"&hl=en-GB&gl=GB&ceid=GB:en"
            req=urllib.request.Request(url,headers=HEADERS)
            with urllib.request.urlopen(req,timeout=20) as r: root=ET.fromstring(r.read())
            for item in root.findall(".//item"):
                title=(item.findtext("title") or "").strip()
                link=(item.findtext("link") or "").strip()
                pub=(item.findtext("pubDate") or "").strip()
                source=item.find("source")
                domain=(source.text if source is not None else "Google News")
                if link and title and link not in seen:
                    seen.add(link); out.append({"title":title,"url":link,"seendate":pub,"domain":domain})
        except Exception as e: print("RSS failed:",q,str(e))
    return sorted(out,key=lambda x:x.get("seendate",""),reverse=True)[:40]
def main():
    indices=[("S&P 500","^GSPC"),("Dow Jones","^DJI"),("Nasdaq Composite","^IXIC"),("FTSE 100","^FTSE"),("DAX","^GDAXI"),("CAC 40","^FCHI"),("Nikkei 225","^N225"),("Hang Seng","^HSI"),("Sensex","^BSESN"),("Nifty 50","^NSEI")]
    fx=[("GBP/USD","GBPUSD=X"),("EUR/USD","EURUSD=X"),("USD/INR","INR=X"),("GBP/INR","GBPINR=X")]
    commodities=[("Gold (futures)","GC=F"),("Silver (futures)","SI=F"),("WTI crude (futures)","CL=F")]
    data={"updated_at":datetime.now(timezone.utc).isoformat(),"provider":"Yahoo Finance chart data; Google News RSS","indices":[quote(*x) for x in indices],"fx":[quote(*x) for x in fx],"commodities":[quote(*x) for x in commodities]}
    os.makedirs("data",exist_ok=True)
    with open("data/market-data.json","w") as f: json.dump(data,f,indent=2)
    with open("data/news.json","w") as f: json.dump({"updated_at":data["updated_at"],"articles":rss_articles()},f,indent=2)
if __name__=="__main__": main()
