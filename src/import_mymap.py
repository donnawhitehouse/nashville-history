"""Turn a Google My Maps export (doc.kml from inside the KMZ) into mine.json. Usage: python3 import_mymap.py doc.kml
Prints picture addresses to pictures.tsv in the current folder, for fetching."""
import sys,re,json,html,os
import xml.etree.ElementTree as E
N='{http://www.opengis.net/kml/2.2}';H=os.path.dirname(os.path.abspath(__file__))
# Text to use in place of the map's note: long passages from other sites are summarized, family details are left out.
TEXT=json.load(open(H+'/mine_text.json'))
SKIP={'441 Humphreys St the Merritt mansion'}
SITES={'nashvillehistory.blogspot.com':'Nashville History blog','nashvillehistoricalnewsletter.com':'Nashville Historical Newsletter','www.historythroughhomes.com':'History Through Homes','www.hmdb.org':'HMdb.org','en.m.wikipedia.org':'Wikipedia','historicnashville.wordpress.com':'Historic Nashville','battleofnashville.com':'Battle of Nashville','teva.contentdm.oclc.org':'Tennessee Virtual Archive','dp.la':'Digital Public Library of America','www.nfocusmagazine.com':'Nfocus','www.battleofnashvilletrust.org':'Battle of Nashville Trust','tslablog.blogspot.com':'Tennessee State Library blog','www.historynet.com':'HistoryNet','digital.mtsu.edu':'MTSU digital collections'}
out=[];pics=[];ids={}
r=E.parse(sys.argv[1]).getroot()
for f in r.iter(N+'Folder'):
    layer=f.findtext(N+'name').replace('Ariel','Aerial')
    for m in f.findall(N+'Placemark'):
        n=' '.join(m.findtext(N+'name').split());d=m.findtext(N+'description') or ''
        if n in SKIP: continue
        cs=[[round(float(c.split(',')[1]),6),round(float(c.split(',')[0]),6)] for c in ' '.join(x.text for x in m.iter(N+'coordinates')).split()]
        assert all(35.8<a<36.6 and -87.3<b<-86.3 for a,b in cs),n
        s='mine-'+re.sub(r'[^a-z0-9]+','-',n.lower()).strip('-');ids[s]=ids.get(s,0)+1
        if ids[s]>1: s+=f'-{ids[s]}'
        img=[html.unescape(u) for u in re.findall(r'src="([^"]+)"',d)]
        t=html.unescape(re.sub(r'<[^>]+>','',re.sub(r'<br ?/?>','\n',re.sub(r'<img[^>]*>','',d))))
        L=[]
        for u in re.findall(r'https?://\S+',t):
            v=re.sub(r'#:~:text=.*$','',u).rstrip('.').replace('http://','https://');h=v.split('/')[2]
            if not any(x[1]==v for x in L): L.append([SITES.get(h,h.removeprefix('www.')),v])
        t=re.sub(r'https?://\S+','',t);t=re.sub(r'[ \t\xa0]+',' ',t);t=re.sub(r'\s*\n\s*','\n',t).strip()
        t=re.sub(r'\s+And$','',t);t=TEXT.get(n,t)
        if t in('A.','.'): t=''
        e=dict(id=s,s='mine',n=n,p=cs[0],a=layer,t=t or f'Marked on my map under "{layer}."')
        if L:e['l']=L
        if len(cs)>1: e['g']=[cs];e['area']=1;e['p']=[round(sum(c[i] for c in cs[:-1])/len(cs[:-1]),6) for i in(0,1)]
        out.append(e)
        pics+=[(f'{s}_{i+1}',n,u) for i,u in enumerate(img)]
json.dump(out,open(H+'/mine.json','w'),ensure_ascii=False,indent=0)
open('pictures.tsv','w').write('\n'.join('\t'.join(x) for x in pics))
print(len(out),'places',len(pics),'pictures',sum(len(e.get('l',[])) for e in out),'links')
for e in out:
    if not e['t'].startswith('Marked on'): print('-',e['n'],'|',e['t'][:230].replace('\n',' / '),'|',e.get('l',''))
