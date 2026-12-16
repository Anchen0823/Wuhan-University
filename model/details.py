"""Roofs of the old faculties, track infields, Wanlin Museum and planting prototypes."""
from geom import *
import random
import layout as L
import axis
rng=random.Random(1893)
def faculties():
    for a,f in enumerate(L.wings):
        with placement(*f):
            group(['老文学院','老外文楼'][a]+' · 天井与青瓦')
            box(0,0,-.56,33,41,1,'c4b694')
            for j in range(4):
                d,w=[(40,32),(32,40)][j%2]
                with frame(0,0,j*pi/2):
                    box(0,-d/2+5,6,w,10,12,'cebea2')
                    box(0,-d/2+5,11.55,w+.3,10.4,.46,'e0d1ad')
                    box(0,-d/2+5,12.22,w+1,11,.47,'584e41')
                    for i in range(3):
                        box(0,-d/2,4*i+.3,w,.5,.43,'b0a48f')
                        for k in range(w//3):
                            x=w*((k+.5)/(w//3)-.5)
                            axis.panes(x,-d/2-.11,2.38+i*4,1.49,2.27,2,3,'54483a')
                            box(x,-d/2,1.18+i*4,1.88,.64,.18,'e3d9c6')
                    with material('Tile'):
                        for k in range(w+2):
                            for n in range(4):
                                def pt(i,t):
                                    return ((i/(w+2)-.5)*(w+2-t*12),-d/2-1+6*t,12.55+3.3*(.54*t+.46*t*t)+.58*(abs(i/(w+2)-.5)*2)**10*(1-t))
                                face([pt(k,n/4),pt(k+1,n/4),pt(k+1,(n+1)/4),pt(k,(n+1)/4)],rng.choice(['307876','307575','397e79']))
                        face([(-w/2+5,-d/2+5,15.85),(w/2-5,-d/2+5,15.85),(w/2-10,-d/2+10,12.55),(-w/2+10,-d/2+10,12.55)],'296966')
                        beam((-w/2+5,-d/2+5,15.89),(w/2-5,-d/2+5,15.89),.51,'559190')
                        beam((w/2+1,-d/2-1,13.11),(w/2-5,-d/2+5,15.98),.34,'508b88')
            with frame(0,-20):
                box(0,-.8,4.4,8,2,8.8,'d6caaf')
                box(0,-1.87,2.2,4,.18,4.4,'524435')
                axis.roof(9,5,8.9,2,4)
                for x in [-3,3]:cyl(x,-2,4.36,.33,8.8,'eee3c7')
def museum():
    with placement(*L.museum):
        group('万林 · 悬挑展厅')
        p=[(1,49),(-11,41),(-18,35),(-20,-15),(-25,-23),(-27,-37),(10,-50),(23,-35),(28,-15),(3,44)]
        prism([(x*.86,y*.8) for x,y in p],-.6,6.2,'486065')
        prism([(x*.88,y*.85) for x,y in p],5.8,9.7,'36515b')
        for a,d in zip(p,p[1:]+p[:1]):
            x,y=a;w,v=d
            def pt(t,u):
                i=x+t*(w-x);j=y+t*(v-y)
                return i*(.87+.13*u),j*(.84+.16*u),6.5+max(0,j)*.09+u*(16+max(0,j)*.033)
            n=max(3,int(hypot(w-x,v-y)))
            for i in range(n):
                face([pt(i/n,0),pt((i+1)/n,0),pt((i+1)/n,1),pt(i/n,1)],rng.choice(['b5bab9','c4c6be','bbc1ba','c2c2b9']))
                beam(pt(i/n,0),pt(i/n,1),.13,'dee2d7')
        face([(x,y,22.5+.123*max(0,y)) for x,y in p],'d3c9ad')
        prism([(-15,-25),(14,-38),(16,-12),(-6,24),(-14,24)],22.6,25.5,'beb09c','d4ac7f')
        box(0,-18,25.66,9,22,.37,'96aba9',-.18)
        for i in range(8):box(0,37+i*.62,.16*(8-i),19,1,.38,'c3bfb3')
def tracks():
    for idx,f in enumerate(L.fields):
        if idx==2:continue  # Dedicated running track, stands and courts in zhuyuan.py
        group(['桂园','工学部','信息学部','医学部'][idx]+' · 田径场')
        with placement(*f[:4]):
            def track(r):
                return [(s*r*cos(i*pi/36),s*(42+r*sin(i*pi/36))) for s in [1,-1] for i in range(37)]
            prism(track(49),-.6,.14,'aea388','518e86')
            poly(track(46.7),.17,'b46751')
            white='f3e5ce'
            for j in range(9):line(track(36.5+j*1.22),.21,.137,white,True)
            poly(track(36.4),.19,'57945f')
            for k in range(14):
                poly([(-33,(k-7)*7.4),(33,(k-7)*7.4),(33,(k-6)*7.4),(-33,(k-6)*7.4)],.22,['709d53','639555'][k%2])
            line([(-33,-51.8),(33,-51.8),(33,51.8),(-33,51.8)],.25,.22,white,True)
            line([(-33,0),(33,0)],.25,.21,white)
            line(ring(0,0,9.15),.25,.21,white,True)
            for s in [-1,1]:
                for w,u in [(20,16.5),(9,5.5)]:
                    line([(-w,51.8*s),(-w,(51.8-u)*s),(w,(51.8-u)*s),(w,51.8*s)],.25,.21,white)
                for a in [-1,1]:box(3.66*a,51.8*s,1.43,.18,.18,2.51,white)
                box(0,51.8*s,2.66,7.42,.18,.19,white)
def crowd():
    def visitor(x,y,z):
        with frame(x,y,rng.random()*tau):
            h=rng.uniform(1.5,1.84)
            coat=rng.choice(['e8cbb0','f6e5ce','74868f','d48b63','ab5350','517067','e8bd59','ccdbda'])
            for a in (-1,1):
                beam((.09*a,.11*a,z+.04),(.08*a,0,z+h*.46),.122,'39404c')
                beam((.183*a,0,z+h*.77),(.22*a,-.122*a,z+h*.48),.087,coat)
            box(0,0,z+h*.64,.314,.22,h*.375,coat)
            cyl(0,0,z+h*.887,.132,.25,'d7aa81',7)
            cyl(0,.017,z+h*.957,.144,.174,'393332',7)
    group('点景 · 行人')
    with placement(*L.cherry):
        box(0,-99.7,-16.14,218,12.6,.33,'ad9683')
        for y in [-93.4,-106]:
            box(0,y,-15.95,218,.37,.13,'d4bc99')
        for i in range(1700):
            x,y=rng.uniform(-107,107),rng.choice([-94,-105])+rng.gauss(0,1.85)
            poly(ring(x,y,-.02+rng.uniform(.04,.114),5),-15.946,rng.choice(['f9d7d3','e9c6cb','edc7be']))
        for a in (-1,1):
            for i in range(5):
                x=a*(20+i*6)
                box(x,-29,.092,4.48,4.48,.3,'978b7f')
                box(x,-29,.25,4.25,4.25,.15,'7c974c')
            box(a*36,-3,.06,11,32,.27,'8b9e5b')

        for j in range(35):
            x=rng.uniform(-83,83)
            visitor(x,rng.uniform(-101,-94),0-16)
            if j%3==0:visitor(x+.65,-97,-16)
        for j in range(12):visitor(rng.uniform(-9,9),rng.uniform(-47,-29),.11)
        for j in range(7):
            for a in (-1,1):
                x=(j-3)*32
                cyl(x,-92.3,-13.69,.064,4.48,'463b34',8) if a==1 else None
                box(x+.22*a,-92.3,-11.3,.34,.34,.66,'ffe1a5')
                box(x+.22*a,-92.3,-10.91,.48,.48,.12,'4f554e')
    with placement(*L.gate):
        for a in (-1,1):
            for k in range(5):visitor(a*rng.uniform(6.3,9.35),rng.uniform(-12,11),-.055)
def build():
    faculties();museum();tracks();crowd()
    with placement(*L.admin):
        group('行政楼 · 月台与绿化')
        for i in (-1,1):
            box(i*52,-44,-5.25,35,3,10.6,'908478')
            box(i*52,-44,.13,35,3.2,.25,'c6b8a1')
            box(i*51,-38,-.15,34,9.6,.48,'acaa99')
            box(i*41,-32,.064,49,3.32,.44,'74934b')
            box(i*22,-11,.096,10,30,.36,'819954')
            for j in range(14):
                box(i*(19+j*3.5),-31.87,.37,3.46,2.45,.33,'7d953e')
            for j in range(15):box(i*(34.2+j*2.4),-45,.88,.28,.32,1.4,'c6b9a5')
            box(i*51,-45,1.53,34,.31,.22,'d2c7ad')
            box(i*51,-45,.77,34,.21,.16,'c6b9a5')
    with placement(*L.gym):
        group('宋卿体育馆 · 入口')
        box(0,-18.5,-.41,42,8.2,.94,'cfc4ad')

