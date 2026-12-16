import sys,json,urllib.request,datetime,time,statistics
from concurrent.futures import ThreadPoolExecutor
def get(s):
    u=f"https://query2.finance.yahoo.com/v8/finance/chart/{s}?range=1y&interval=1d"
    for i in range(3):
        try:
            j=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"}),timeout=20))["chart"]["result"][0]
            q=j["indicators"]["quote"][0]
            d=[(datetime.datetime.utcfromtimestamp(t).date(),c,v) for t,c,v in zip(j["timestamp"],q["close"],q["volume"]) if c]
            m=j["meta"]; rt=m.get("regularMarketTime"); rp=m.get("regularMarketPrice")
            if rt and rp and d and datetime.datetime.utcfromtimestamp(rt).date()>d[-1][0]:
                d.append((datetime.datetime.utcfromtimestamp(rt).date(),rp,m.get("regularMarketVolume") or 0))  # Yahoo daily bar lag fix
            return s,d,m
        except Exception: time.sleep(1.5)
    return s,[],{}
U=open(sys.argv[1]).read().split()
res=[]
with ThreadPoolExecutor(8) as ex:
    for s,d,m in ex.map(get,U):
        if len(d)<30: res.append((s,'NA')); continue
        c=[x[1] for x in d]; r=[c[i]/c[i-1]-1 for i in range(1,len(c))]
        sd=statistics.pstdev(r[-61:-1]) if len(r)>61 else statistics.pstdev(r[:-1])
        d1=r[-1]; d3=c[-1]/c[-4]-1
        ytd=[x for x in d if x[0].year==d[-1][0].year]; y=c[-1]/ytd[0][1]-1 if ytd else None
        adv=statistics.mean([x[2] or 0 for x in d[-21:-1]])*c[-1]
        res.append((s,str(d[-1][0]),round(d1*100,2),round(d3*100,2),round(sd*100,2),round(y*100,1) if y is not None else None,round(adv/1e6,1),m.get('currency')))
json.dump(res,open('d/scan.json','w'))
na=[x for x in res if x[1]=='NA']; print('NA',len(na),[x[0] for x in na][:30])
ok=[x for x in res if x[1]!='NA']
from collections import Counter; print(Counter(x[1] for x in ok))
print("1d<=-5% or 3d<=-9%:")
for x in sorted(ok,key=lambda x:x[2]):
    if x[2]<=-5 or x[3]<=-9: print(x)
