"""Turn a GPX file downloaded from HMdb.org into hmdb_list.json. Usage: python3 import_hmdb.py file.gpx"""
import sys,re,json,html,os
t=open(sys.argv[1],'rb').read().decode('cp1252',errors='replace');out={};bad=[]
clean=lambda s:' '.join(html.unescape(re.sub(r'<[^>]+>','',s)).split())
for lat,lon,b in re.findall(r'<wpt lat="([^"]*)" lon="([^"]*)">(.*?)</wpt>',t,re.S):
    g=lambda k:clean(re.search(rf'<{k}><!\[CDATA\[(.*?)\]\]></{k}>',b,re.S)[1])
    m=re.search(r'hmdb\.org/m\.asp\?m=(\d+)',b)[1];n=g('name');c=g('cmt')
    c=re.sub(r'\s+,',',',c);c=re.sub(r',\s*Nashville,?\s*',' ',c).strip(' ,')
    try: p=[round(float(lat),5),round(float(lon),5)]
    except ValueError: p=[0,0]
    if not(35.9<p[0]<36.5 and -87.1<p[1]<-86.4) or '\ufffd' in n: bad.append((m,n,p))
    if 35.9<p[0]<36.5 and -87.1<p[1]<-86.4: out[m]=[int(m),n,*p,c]
json.dump(list(out.values()),open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'hmdb_list.json'),'w'),ensure_ascii=False,separators=(',',':'))
print(len(out),'kept; problems:',bad)
