"""Prepare public domain pictures from the Library of Congress and Wikimedia Commons, and list which places use them.
Usage: python3 free_pictures.py folder-of-downloads commons.json"""
import sys,json,os
from PIL import Image
D,C=sys.argv[1],json.load(open(sys.argv[2]));H=os.path.dirname(os.path.abspath(__file__));O=H+'/../photos/'
# key: (places, caption, crop as left, top, right, bottom fractions; crops remove borders and handwriting)
M={
'loc2016808691':(['Early State Capitol View'],'The State Capitol, about 1901.',(.03,.02,.93,.94)),
'loc2025675577':(['Early State Capitol View'],'The State Capitol, 1905 postcard.',(.02,.03,.98,.97)),
'loc2018667002':(['Memorial Square view from Capitol'],'From the Capitol steps, 1864, with covered guns.',(.02,.02,.96,.97)),
'loc2025675582':(['View of Court House square 1850’s'],'The courthouse in 1905. It was built in the 1850s and later replaced.',(.02,.03,.98,.97)),
'loc2004672456':(['Public Square'],'The present courthouse, 1939.',(.08,.05,.93,.95)),
'loc2006686174':(['City Market'],'The city market, 1939.',(.03,.05,.96,.95)),
'loc2006686175':(['City Market'],'Inside the city market, 1939.',(.05,.06,.95,.93)),
'loc2018667004':(['James K Polk Tomb'],'The tomb in 1864.',(.02,.02,.98,.98)),
'loc2018670876':(['Panoramic View of Nashville 1800’s?','View of Downtown from this point'],'A view of the city, 1864.',(.03,.03,.96,.97)),
'loc2018670872':(['View towards river 1942'],'The view from the Capitol, 1864.',(.03,.03,.96,.97)),
'loc2018667001':(['Round House in the Gulch'],'The railroad yard and depot in 1864, with the Capitol in the distance.',(.03,.03,.97,.97)),
'loc2007662805':(['Round House in the Gulch'],'Union Station and the railroad yards, 1905.',(0,.02,1,.97)),
'loc2018666998':(['Fort Casino on McCampbells Hill'],'The Union outer line at Nashville, 1864.',(.03,.03,.88,.95)),
'loc2007662878':(['Fort Negley Park on St. Cloud Hill'],'Looking northeast from Fort Negley, 1864.',(.1,.17,.9,.94)),
'74040':(['Public Square'],'The courthouse and city hall, postcard from about 1930 to 1945.',(.01,.02,.99,.98)),
'74042':(['Meharry Medical College'],'Postcard from about 1930 to 1945.',(.01,.105,.99,.98)),
'74048':(['Fort Nashborough - 1700’s'],'The replica fort, postcard from about 1930 to 1945.',(.01,.02,.99,.98)),
'79837':(['James Robertson Hotel'],'Old postcard of the hotel.',(.04,.02,.94,.98)),
'Memorial-Square-looking':(['Memorial Square view from Capitol','War Memorial and Legislative Plaza 1930’s','Andrew Jackson Hotel'],'Memorial Square from the Capitol grounds, postcard from about 1930 to 1945. The Andrew Jackson Hotel is at left.',(.01,.02,.99,.98)),
'NBY-429445':(['1953 View of the State Capitol'],'The State Capitol on an old postcard.',(0,0,1,.87)),
'NBY-429591':(['View of Court House square 1850’s','Looking down Market Street from Public Square'],'Court Square on an old postcard.',(0,0,1,.88)),
'NBY-429643':(['Jackson Monument'],'The Andrew Jackson statue on an old postcard.',(0,0,1,.85)),
'NBY-429681':(['James K Polk Tomb'],'The tomb on an old postcard.',(0,0,1,.84)),
'NBY-429719':(['Customs House'],'The post office and customs house on an old postcard.',(0,0,1,.97)),
'NBY-429723':(['View looking North 1912 postcard','Cumberland Wharf 1921 PC','Wharf View'],'Steamboats on the Cumberland on an old postcard.',(0,.18,1,.87)),
}
P=json.load(open(H+'/mine.json'));R={};n=0
for k,(pl,cap,c) in M.items():
    f=D+'/'+k+'.jpg'
    if not os.path.exists(f): print('missing',k);continue
    im=Image.open(f).convert('RGB');w,h=im.size;im=im.crop((int(c[0]*w),int(c[1]*h),int(c[2]*w),int(c[3]*h)));im.thumbnail((2000,900) if w>1500 else (1000,1000))
    out='free-'+k.lower()+'.jpg';im.save(O+out,quality=76,optimize=True,progressive=True);n+=1
    if k.startswith('loc'): src,url='Library of Congress','https://www.loc.gov/item/'+k[3:]+'/'
    else: src,url='Wikimedia Commons',next(v['page'] for t,v in C.items() if ''.join(x if x.isalnum() else '-' for x in t).find(k)>=0)
    for x in pl:
        e=[p for p in P if p['n']==x];assert e,x
        R.setdefault(e[0]['id'],[]).append(['photos/'+out,cap,src,url])
json.dump(R,open(H+'/free_photos.json','w'),ensure_ascii=False,indent=0);print(n,'pictures',len(R),'places')
