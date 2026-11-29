import json,sys,urllib.request,datetime,time
def get(s,rng="6mo"):
    u=f"https://query2.finance.yahoo.com/v8/finance/chart/{s}?range={rng}&interval=1d"
    for i in range(3):
        try:
            r=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"}),timeout=20)
            j=json.load(r)["chart"]["result"][0]
            ts=[datetime.datetime.utcfromtimestamp(t).date() for t in j["timestamp"]]
            c=j["indicators"]["quote"][0]["close"]; v=j["indicators"]["quote"][0]["volume"]
            return [(d,x,vv) for d,x,vv in zip(ts,c,v) if x]
        except Exception as e: time.sleep(2)
    return []
if __name__=="__main__":
    for s in sys.argv[1:]:
        d=get(s); 
        if not d: print(s,"NA"); continue
        def at(day):
            p=[x for x in d if str(x[0])<=day]; return p[-1][1] if p else None
        print(s, "last",d[-1][0],round(d[-1][1],2), *[f"{k}:{round(at(k),2) if at(k) else None}" for k in ["2026-10-14","2026-10-16","2026-11-04","2026-11-12","2026-11-13","2026-11-16","2026-11-18","2026-11-19","2026-11-20","2026-11-23","2026-11-27"]])
