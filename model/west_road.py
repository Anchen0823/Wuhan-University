"""Raised paving, kerbs and stair flights on the measured west campus network."""
from pathlib import Path
import json
from math import hypot,ceil,atan2,pi
from random import Random
from geom import group,material,box,beam,shape,placement
from modern import streetlight,rail,student,bicycle
from west_site import surface
import numpy as np

def height(x,y):
    if x>=-491:
        return float(np.interp(x,[-491,-486,-477,-470,-464],[16,15.78,14.18,13.11,13]))
    if x>-640:return 16.
    return float(surface(x,y))

def stations(points):
    """Unit tangents on a densified polyline, including the original vertices."""
    path=[]
    for (x,y),(u,v) in zip(points,points[1:]):
        n=ceil(hypot(u-x,v-y)/1.57)
        for i in range(n):
            path.append((x+(u-x)*i/n,y+(v-y)*i/n))
    path.append(points[-1])
    for j,(x,y) in enumerate(path):
        a,b=path[max(0,j-1)]
        c,d=path[min(j+1,len(path)-1)]
        r=hypot(c-a,d-b)
        yield x,y,(b-d)/r,(c-a)/r

def lane(points,width,kind,junctions,layer,mark=False):
    foot=kind=='footway'
    half=width*.5
    def at(p,w,z):
        x,y,dx,dy=p
        u,v=x+dx*w,y+dy*w
        return u,v,height(u,v)+z+layer
    near=lambda p:any((p[0]-u)**2+(p[1]-v)**2<3.33**2 for u,v in junctions)
    path=list(stations(points))
    d=0
    with material('Paving' if foot else 'Bitumen'):
        for a,b in zip(path,path[1:]):
            col='afa99c' if foot else '696d6c' if mark else '737776'
            for l,r in [(-half,0),(0,half)]:
                shape([at(a,l,0),at(b,l,0),at(b,r,0),at(a,r,0)],[(0,1,2),(0,2,3)],col)
            d+=hypot(a[0]-b[0],a[1]-b[1])
            if near(a) or near(b):continue
            if mark and d%6<3:
                beam(at(a,0,.012),at(b,0,.012),.074,'e0b559')
            if foot:beam(at(a,-half,.01),at(a,half,.01),.018,'858376')
            for s in (-1,1):
                beam(at(a,half*s,.033),at(b,half*s,.033),.154 if not foot else .107,'bcbcb1')
                if not foot:
                    beam(at(a,(half-.178)*s,.006),at(b,(half-.178)*s,.006),.046,'525a58')

def stair(p):
    # OSM way 1382928325 descends to Xinghu Sanlu.
    (x,y),(u,v)=p
    length=hypot(u-x,v-y)
    h=height(x,y)+.112
    rise=height(u,v)-height(x,y)
    with placement(x,y,h,atan2(v-y,u-x)):
        with material('Granite'):
            n=16
            for i in range(n):
                t=i*length/n
                hi=rise*(i+1)/n
                box(t+length/n/2,0,hi-.214,length/n,2.974,.428,'bdbbb2')
                box(t+.028,0,hi+.009,.056,2.95,.024,'ece8d9')
            for s in (-1,1):
                beam((0,s*1.55,.103),(length,s*1.55,rise+.103),.234,'a7a69e')
                rail(0,s*1.55,.205,length,s*1.55,rise+.205,.91,'657075',spacing=1.48,bars=4)

def build():
    group('西区步道 · 国软至星湖')
    data=json.loads(Path(__file__).with_name('map.json').read_text('utf8'))
    chosen={103949735,103949719,1441555682,1441555684,1382928326,1382928324,
            1441621549,307265573,1382928323,1382928327,1441555674,1441555676,
            1441555675,1441555679,1480437187,1480437188,1495934706,1480437157,
            1495928537,1495928538,1444077827,1444077822,1036845890,1473497651}
    roads=[(i,k,p) for i,k,n,p in data['roads'] if i in chosen]
    junctions=[q for i,k,p in roads for q in (p[0],p[-1])]
    junctions.extend([(-965,-1158),(-894.65,-1119.07),(-670.3,-1101.26),
                      (-849.2,-1121.89),(-472,-1102),(-895,-1058),(-894,-1154)])
    for j,(i,k,p) in enumerate(roads):
        if i==1382928326:p=[[-894.73,-1039],*p[1:]]
        if i==1036845890:p=[[-739.8,-1154.93],*p[2:]]
        width=3.29 if k=='footway' else 6.66 if k=='residential' else 4.876
        lane(p,width,k,junctions,.067+.005*(j%8),k=='residential')
    for i,k,n,p in data['roads']:
        if i==1382928325:stair(p)
    lane([(-740.15,-1101),(-670.28,-1101.26),(-639.49,-1101.34)],6.81,'residential',junctions,.058,True)
    lane([(-492.5,-1101.52),(-472.5,-1101.6)],6.81,'residential',junctions,.058,True)
    group('西区步道 · 行人和路灯')
    for x,y in [(-891.8,-1115),(-891,-1148),(-883,-1091.9),(-859,-1091.97),(-827,-1091.63),
                (-797,-1091.43),(-779.94,-1126),(-755,-1151.54),(-736,-1136),(-736,-1114),
                (-729,-1097.13),(-708,-1105.07),(-695,-1097.04),(-681,-1105.27),(-654,-1097.16)]:
        streetlight(x,y,height(x,y),5.43,-1.24)
    r=Random(4311)
    for x,y in [(-944,-1121.4),(-918,-1118.31),(-893.54,-1107),(-872,-1090.45),
                (-870,-1090.58),(-845,-1090.26),(-816,-1087.93),(-814,-1088.06),
                (-781.56,-1129),(-759,-1150.32),(-739,-1121),(-705,-1103.15),(-655,-1099.52)]:
        student(x,y,height(x,y)+.078,r.choice([1.48,1.86,-1.37]))
    for x in [-723,-720,-709,-708,-707,-701,-698,-684,-682,-650,-649]:
        bicycle(x,-1103.6,height(x,-1103.6)+.06,r.uniform(-1.98,-.79))
