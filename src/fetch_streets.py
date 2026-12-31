import json,os,math,urllib.request,urllib.parse
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__))
S='https://services2.arcgis.com/HdTo6HJqh92wn4D8/arcgis/rest/services/Street_Centerlines_view/FeatureServer/0/query?'
def q(names,like=False):
    w=' OR '.join(f"FULL_NAME LIKE '%{n}%'" if like else f"FULL_NAME='{n}'" for n in names)
    return json.load(urllib.request.urlopen(S+urllib.parse.urlencode(dict(where=w,outFields='FULL_NAME',outSR=4326,geometryPrecision=5,maxAllowableOffset=0.00005,f='json')),timeout=40)).get('features',[])
def join(ps):
    ps=[[tuple(c) for c in p] for p in ps];ch=True
    while ch:
        ch=False;ends={}
        for i,p in enumerate(ps):
            for e in(p[0],p[-1]):
                j=ends.get(e)
                if j is not None and j!=i:
                    a,b=ps[j],p
                    if a[-1]!=e:a=a[::-1]
                    if b[0]!=e:b=b[::-1]
                    ps=[x for k,x in enumerate(ps) if k not in(i,j)]+[a+b[1:]];ch=True;break
                ends[e]=i
            if ch:break
    return ps
def simp(p,t=.00005):
    if len(p)<3:return p
    a,b=p[0],p[-1];c=.8
    def d(z):
        x,y=(z[0]-a[0])*c,z[1]-a[1];u,v=(b[0]-a[0])*c,b[1]-a[1];L=u*u+v*v
        k=max(0,min(1,(x*u+y*v)/L)) if L else 0
        return math.hypot(x-k*u,y-k*v)
    i=max(range(1,len(p)-1),key=lambda i:d(p[i]))
    return simp(p[:i+1],t)[:-1]+simp(p[i:],t) if d(p[i])>t else [a,b]
def one(l):
    n,o,*_=l.split('|');f=q(o.split(','))
    if not f: return n,None,sorted({x['attributes']['FULL_NAME'] for x in q([o.split(',')[0].split()[0]],True)})[:12]
    P=[simp(p) for p in join([p for x in f for p in x['geometry']['paths']])]
    return n,[[[y,x] for x,y in p] for p in P],len(f)
R=list(ThreadPoolExecutor(6).map(one,open(H+'/streets.txt').read().splitlines()))
json.dump({n:g for n,g,_ in R if g},open(H+'/streets.json','w'),separators=(',',':'))
for n,g,i in R: print(n,'segs',i,'lines',g and len(g),'pts',g and sum(map(len,g)))
