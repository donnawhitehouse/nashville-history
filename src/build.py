import json,re,os,urllib.parse
H=os.path.dirname(os.path.abspath(__file__));R=lambda f:open(os.path.join(H,f)).read()
P=json.loads(R('hmdb.json'))
for l in R('nrhp.txt').splitlines():
    f=l.split('|');lat,lon=map(float,f[1].split(','));assert 35.9<lat<36.5 and -87.1<lon<-86.4,l
    d='District' in f[0]
    P.append(dict(id='nrhp-'+re.sub(r'\W+','-',f[0].lower()).strip('-'),s='nrhp',n=f[0],p=[lat,lon],a=f[2],t=((f[4]+' ') if len(f)>4 else '')+f'Listed on the National Register of Historic Places in {f[3]}.',u='https://en.wikipedia.org/w/index.php?search='+urllib.parse.quote(f[0]+' Nashville'),r=250 if d else 75))
SMALL={'of','the','and','in','at','for','to','on','a','an','de','by','from'}
def word(w,first):
    l=w.lower()
    if re.sub(r'\W','',w) in('YMCA','YWCA','WSM','II','III','IV','CME','AME','TSU','WLAC','RCA','CSX','DAR','USS','TVA','U','S','US','NC','NAACP','BMI','HCA','WDAD'): return w
    if l in SMALL and not first: return l
    w=re.sub(r"(^|[-\u2013/.(\"\u201c])([a-z])",lambda m:m[1]+m[2].upper(),l)
    w=re.sub(r'^Mc([a-z])',lambda m:'Mc'+m[1].upper(),w)
    return re.sub(r"^O(['\u2019])([a-z])",lambda m:'O'+m[1]+m[2].upper(),w)
def title(t):
    t=' '.join(t.split())
    if sum(c.islower() for c in t)>sum(c.isupper() for c in t): return t
    return ' '.join(word(w,i==0) for i,w in enumerate(t.split(' ')))
for x in json.loads(R('metro.json'))['features']:
    a=x['attributes'];ls=[l.strip() for l in a['MarkerName'].strip().splitlines() if l.strip()]
    n=', '.join(title(l) for l in ls).replace('BATTLE OF NASHVILLE Attack','Battle of Nashville, Attack')
    P.append(dict(id='metro-'+a['GlobalID'][:13],s='metro',n=n,p=[round(a['Latitude'],6),round(a['Longitude'],6)],a=(a['Location'] or '').strip(),t=a['MarkerText'].strip(),c=f"City historical marker no. {a['MarkerNumber']}"+(f", put up in {a['YearErected']}" if a['YearErected'] else '')+'. Text from Metro Nashville Open Data.',u='https://www.nashville.gov/departments/historic-preservation/programs/historical-markers'))
for l in R('homes.txt').splitlines():
    f=l.split('|');lat,lon=map(float,f[1].split(','));assert 35.9<lat<36.5,l
    P.append(dict(id='home-'+f[3],s='home',n=f[0],p=[lat,lon],a=f[2],t=f[4],c=(f[5]+' ' if len(f)>5 else '')+'Summarized from History Through Homes. Some of these are private homes, so please look from the street.',u='https://www.historythroughhomes.com/post/'+f[3]))
SB='https://styleblueprint.com/nashville/everyday/'
SU={'A':(SB+'nashville-street-names-history/','StyleBlueprint'),'B':(SB+'street-names-nashville-history/','StyleBlueprint'),'C':('https://www.wkrn.com/news/local-news/draft-how-did-nashvilles-streets-get-their-names/','WKRN News 2'),'D':(SB+'street-names-nashville-history-part-two/','StyleBlueprint')}
G=json.loads(R('streets.json'))
for l in R('streets.txt').splitlines():
    n,_,k,t=l.split('|');g=G[n];big=max(g,key=len);u,w=SU[k]
    P.append(dict(id='street-'+re.sub(r'\W+','-',n.lower()).strip('-'),s='street',n=n,p=big[len(big)//2],g=g,a='Street name story',t=t,c='Summarized from '+w+'. Route from Metro Nashville Open Data.',u=u,w=w))
assert len({p['id'] for p in P})==len(P)
L=os.path.join(H,'leaflet/')
css=re.sub(r'url\([^)]*\)','none',open(L+'leaflet.css').read());js=open(L+'leaflet.js').read().replace('//# sourceMappingURL=leaflet.js.map','')
data=json.dumps(P,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
def page(pv):
    return R('template.html').replace('/*LEAFLET_CSS*/',css).replace('/*LEAFLET_JS*/',js).replace('/*DATA*/[]',data).replace('/*PREVIEW*/false',pv)
# index.html is the live page. preview.html (not committed) is for places that cannot read location.
for f,pv in (('../index.html','false'),('../preview.html','true')):
    open(os.path.join(H,f),'w').write(page(pv))
print(len(P),'places')
