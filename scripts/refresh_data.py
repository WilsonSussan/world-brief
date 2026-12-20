#!/usr/bin/env python3
import json, os, time, urllib.request, urllib.parse, xml.etree.ElementTree as ET
from langdetect import detect, LangDetectException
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
    # Keep the editorial scope international and useful for macro, business and reinsurance study.
    # India coverage is limited to national economy, policy, markets and trade; local/regional political stories are excluded.
    queries=[
        '"global economy" OR "world economy" OR "global trade" OR geopolitics',
        'reinsurance OR "insurance market" OR "reinsurance capacity" OR "catastrophe losses"',
        '"central bank" OR inflation OR "interest rates" OR "monetary policy" Fed ECB BoE RBI',
        '"global markets" OR currencies OR "foreign exchange" OR "bond yields"',
        'energy OR commodities OR "oil market" OR "gold prices"',
        'India economy OR RBI OR "Indian trade" OR "India GDP" OR "India markets"',
        '"United Kingdom economy" OR "UK business" OR "Bank of England" OR "European economy"',
        'technology industry OR "corporate earnings" OR "global business"'
    ]
    out=[]; seen=set()
    excluded_terms=("punjab","chandigarh","ludhiana","amritsar","jalandhar","patiala","bathinda")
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
                if not (link and title) or link in seen: continue
                if any(term in title.lower() for term in excluded_terms): continue
                try:
                    if detect(title) != "en": continue
                except LangDetectException:
                    continue
                seen.add(link)
                out.append({"title":title,"url":link,"seendate":pub,"domain":domain})
        except Exception as e: print("RSS failed:",q,str(e))
    return sorted(out,key=lambda x:x.get("seendate",""),reverse=True)[:40]

