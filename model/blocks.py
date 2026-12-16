"""Exterior masses and facades based on mapped footprints, including courtyard holes."""
from pathlib import Path
import json,random,pickle
import numpy as np
import layout as L
from mapbox_earcut import triangulate_float64
from geom import *
rng=random.Random(1216)
O=Path(__file__).resolve().parents[1]/'output'
blocks=pickle.load(open(O/'blocks.dat','rb'))
directory=[]
# The west walk passes within a few metres of these buildings. Keep the
# footprint (including B4's two curved ends), adding detail only at this scale.
west_fronts={104218566,104218586,104218610,104218611,104372384,104372393,1036561024,
             1037024049,1337114125,1480944412,1495928548,104218574,1047817723,104372385}
def floatval(s,v):
    try:return float(s.split(';')[0].strip(' m'))
    except:return v
def wall(x0,x1,y,a,b,color):
    face([(x0,y,a),(x1,y,a),(x1,y,b),(x0,y,b)],color)
def raised(p,lo,hi,col):
    a,b,c,d=p
    dist=lambda a,b:hypot(a[0]-b[0],a[1]-b[1])
    if dist(a,b)>dist(b,c):a,b,c,d=b,c,d,a
    mid=lambda x,y:((x[0]+y[0])/2,(x[1]+y[1])/2,hi)
    e,f=mid(a,b),mid(c,d)
    t=min(.43,dist(a,b)*.41/dist(b,c))
    g,h=[tuple(e[k]*(1-j)+f[k]*j for k in range(3)) for j in (t,1-t)]
    a,b,c,d=[(*v,lo) for v in (a,b,c,d)]
    face([a,b,g],col);face([b,c,h,g],col)
    face([c,d,h],col);face([d,a,g,h],col)
    beam(g,h,.33,col)
for id,p,holes,t,j,lo,b,area in blocks:
    x,y=p[0]
    name=t.get('name','')
    level=round(floatval(t.get('building:levels',''),2 if area<260 else 4 if area<590 else rng.choice([4,5,6])))
    historic='historic' in t
    library=id==-19725659
    if t['building']=='grandstand':
        if id in L.custom:continue
        prism(p,lo,b+1.52,'a69882','c8bca4')
        continue
    if t['building'] in ('roof','garages','garage','shed','service'):level=1
    height=min(102,floatval(t.get('height',''),level*(4.7 if library else 3.35)+.9))
    level=min(19,max(1,round(height/(4.7 if library else 3.35))))
    z=b+height
    # From the same footprints, grade and roof heights used by the scene.
    # Keep map-only buildings out of the curated tour. 18舍 has its own mesh.
    if j<4 and name and (id not in L.custom or id==953298307 or id in L.special_blocks) and id!=1444619751:
        directory.append(['w'+str(id) if id>0 else 'r'+str(-id),name,j,round(b,2),
                          round(46.55 if id==953298307 else L.special_blocks.get(id,height),2),
                          [[round(a,1),round(d,1)] for a,d in p]])
    facade=rng.choice(['d6c7b5','e0d5c5','c7b39a','d7cdbb','dcc8ae','b99c83','c6bcb0'])
    if '舍' in name:facade=rng.choice(['bf8b72','d0aa8c','ddd1ae','d4bca5','cda590'])
    if historic:facade='c7b99d'
    if library:facade='e1d6b9'
    if id in west_fronts:
        facade='dcd7c8' if t['building']!='dormitory' else 'd7c6ad'
        if id==104372393:facade='bfab96'
    slot=['文理学部','工学部','信息学部','医学部','城市肌理'][j]
    label=slot+' · '+(name if name and (area>1600 or historic) else f'{int(x//240)}_{int(y//240)}')
    # Consume the same random choices so unrelated facades keep their colours.
    if id in L.custom:label='_replaced'
    group(label)
    p=ccw(p);rings=[p]+[ccw(h)[::-1] for h in holes]
    points=sum(rings,[])
    fs=triangulate_float64(np.array(points,dtype='d'),np.cumsum([len(l) for l in rings],dtype='uint32')).reshape(-1,3).tolist()
    if j==4:facade='e1dac7'
    rc=t.get('roof:colour','').strip('#')
    if len(rc)!=6 or not all(c in '0123456789abcdefABCDEF' for c in rc):rc=''
    roof=rc or rng.choice(['a39f92','afafa1','beb7a9','bcaf9c','968d81','98a7a3'])
    if j==4:roof='cbc6b8'
    if library:roof='596f6b'
    if t.get('roof:shape')=='gabled' and rc:roof=rc
    if historic:roof='467d77'
    shape([(*q,z) for q in points],fs,roof)
    pitched=(historic or '舍' in name or area<310 or t.get('roof:shape') in ('hipped','gabled')) and len(points)==4 and j<4
    if pitched:raised(p,z,z+min(3.4,sqrt(area)*.1),rc or ('3d7974' if historic else rng.choice(['a76548','a26b56','936553','596862'])))
    with material('Paint'):
        for loop in rings:
            for a,d in zip(loop,loop[1:]+loop[:1]):
                dx,dy=d[0]-a[0],d[1]-a[1]
                w=hypot(dx,dy)
                with frame(*a,atan2(dy,dx)):
                    wall(0,w,0,lo,z,facade)
                    if j==4:
                        if ((-1200<x<-755 and -590<y<275) or (-1175<x<-740 and -1370<y<-880)) and w>5:
                            for k in range(level):
                                d=height/level
                                wall(.47,w-.47,-.12,b+(k+.28)*d,b+(k+.78)*d,'94a5a5' if y>-880 else '7a9097')
                            for k in range(1,round(w/3.65)):
                                u=w*k/round(w/3.65)
                                wall(u-.27,u+.27,-.18,b,z,'dbd7c8')
                        continue
                    if w<1.6:continue
                    wall(0,w,-.085,lo,b+.74,'948674')
                    wall(0,w,-.08,z-.46,z+.06,'f0e5d3')
                    if w>5:
                        box(w/2,0,z+.066,w,.34,.19,'e7dcca')
                    if w<2.3:continue
                    n=max(1,round(w/(3.7 if not library else 2.14)))
                    f=w/n
                    with material('Glass'):
                        for row in range(level):
                            dz=(height-.65)/level
                            u=b+row*dz+dz*.27
                            for idx in range(n):
                                center=f*(idx+.5)
                                l=f*(.38 if library else .28)
                                color=rng.choice(['56686a','344c50','486065','526368','47616b'])
                                wall(center-l,center+l,-.115,u,u+dz*(.66 if library else .53),color)
                                if id in west_fronts:
                                    rim='dcdad0' if t['building']=='dormitory' else '929c9d'
                                    for off in [-l,0,l]:
                                        wall(center+off-.036,center+off+.036,-.154,u,u+dz*.54,rim)
                                    wall(center-l,center+l,-.163,u+dz*.383,u+dz*.411,rim)
                                    box(center,-.108,u-.062,l*2+.172,.356,.133,'bcb8a9')
                                    if id in (1495928548,104218610,1036561024,1337114125,104372384) and f>2.9:
                                        p0=center+.51*l
                                        box(p0,-.238,u-.477,.792,.413,.52,'d7d6cf')
                                        wall(p0-.307,p0+.085,-.453,u-.662,u-.287,'637076')
                                        for j0 in range(3):
                                            wall(p0-.307,p0+.085,-.466,u-.59+j0*.107,u-.566+j0*.107,'bec1be')
                                if library or historic:
                                    wall(center-l,center+l,-.14,u-.14,u+.05,'f4e6cc')
                                    wall(center-.055,center+.055,-.14,u,u+dz*.62,'bcb6a4')
                            if library or (area>1400 and w>12):
                                wall(0,w,-.152,u-.97,u-.59,'9c8e78' if not library else 'a4987e')
                    if id in west_fronts and w>7:
                        for i0 in range(0,n,4):
                            u0=.154+i0*f
                            box(u0,-.147,(lo+z)*.5,.098,.127,z-lo,'bfc2be')
    if area>330 and not pitched and j<4 and not historic:
        for a,d in sorted(zip(p,p[1:]+p[:1]),key=lambda l:-hypot(l[0][0]-l[1][0],l[0][1]-l[1][1]))[:1+int(area>1400)]:
            dx,dy=d[0]-a[0],d[1]-a[1];w=hypot(dx,dy)
            if w<10:continue
            with frame(*a,atan2(dy,dx)):
                box(w*.4,4,z+.94,6.5,4.8,2,'bdb7aa')
                box(w*.4,4,z+1.96,6.9,5.2,.23,'dbd1bf')
                for k in range(min(5,int(w/8))):
                    box(w*.55+2.55*k,3.7,z+.41,2,2.2,.9,'cac8b7')
                    cyl(w*.55+2.55*k,3.7,z+.89,.64,.13,'717676',8)
for key in list(meshes):
    if key[0]=='_replaced':del meshes[key]
with open(O/'architecture.dat','wb') as file:pickle.dump(dict(meshes),file,protocol=5)
catalog=O.parent/'src'/'catalog.json'
catalog.write_text('[\n'+',\n'.join(json.dumps(row,ensure_ascii=False,separators=(',',':'))
                    for row in directory)+'\n]\n',encoding='utf8')
print(len(directory),'named building footprints')
print(len(meshes),sum(len(a) for a,b,c in meshes.values()),'vertices')
