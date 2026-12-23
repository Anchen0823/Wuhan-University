"""Xinghu. Nine-bend bridge, hexagonal pavilion, water, revetment and boats."""
from math import atan2,hypot,cos,sin,pi
from random import Random
from geom import (material,group,frame,placement,box,beam,face,cyl,prism,poly,
                  ring,ccw)
from modern import oval
import layout as L
import star_site as site
from star_detail import toward,offset,ribbon,pavilion,railing
from star_site import deck,water
from lake_craft import fascia,medallion,masonry,reeds

rng=Random(1903)
grey='bdb7a8'
amber='ffb745'

def pier(x,y,w,angle=0):
    with frame(x,y,angle):
        with material('Pontoon'):
            if w<.5:
                cyl(0,0,-.931,.209,1.564,'aa9678',18)
                cyl(0,0,-.347,.25,.21,'a99d87',18)
                cyl(0,0,water+.03,.223,.274,'63614e',18)
            else:
                # Recessed cap beam and a pair of round-ended bearing piers.
                for side in [-1,1]:
                    x=w*.346*side
                    cyl(x,0,-.934,.223,1.562,'a49275',18)
                    cyl(x,0,water-.016,.25,.221,'686454',18)
                    cyl(x,0,-.491,.249,.174,'9b8f7f',18)
                box(0,0,-.351,w+.17,.538,.272,'a69b86')
                box(0,0,-.198,w+.337,.661,.121,'b6b19e')
                box(0,0,-.275,w+.275,.571,.044,'867a67')

def crossing():
    group('星湖 · 博望亭与攒尖顶')
    x,y=L.xinghu[:2]
    a=atan2(2.37,.697)-pi/6
    corners=ring(x,y,2.89,6,off=a)
    with material('Granite'):
        prism(corners,deck-.36,deck,'b8b3a6','d8d2c5')
        prism(ring(x,y,2.966,6,off=a),deck-.24,deck-.13,grey,'eee7d5')
        for k in range(6):
            p=corners[k];q=corners[(k+1)%6]
            pier(*toward((x,y),p,.636),.428,a+pi*k/3)
            beam((*p,deck+.006),(*q,deck+.006),.069,'a29b89')
            if k in (0,3):continue
            with material('LampStrip'):beam((*p,deck-.269),(*q,deck-.269),.084,amber)
        # Two entrances, each one facing an arm of the bridge.
        railing([corners[i] for i in (1,2,3)],deck)
        railing([corners[i] for i in (4,5,0)],deck)
        prism(ring(x,y,1.58,6,off=a),deck+.002,deck+.014,'ab9e87')
        poly(ring(x,y,1.47,6,off=a),deck+.021,'c8beae')
        medallion(x,y,deck+.022,a)
        fascia(corners+[corners[0]],deck)
    with placement(x,y,deck+.019):
        pavilion(6,a)

    group('星湖 · 九曲桥与桥下灯带')
    for j,arm in enumerate(site.arms):
        path=list(arm)
        path[0]=toward(corners[j*3],corners[j*3+1],.5)
        path[-1]=toward(path[-2],path[-1],1.16)
        with material('Granite'):
            ribbon(path,2.56,deck-.104,.25,'b4aa98')
            left,right=ribbon(path,2.72,deck,.13,'bfbaaf','dbd4c6')
            for k in range(1,len(path)-1):
                p=path[k];t=toward(path[k-1],path[k+1],.5)
                b=atan2(path[k+1][1]-path[k-1][1],path[k+1][0]-path[k-1][0])
                pier(*p,1.84,b+pi/2)
            for edge in (left,right):
                fascia(edge,deck)
                with material('LampStrip'):
                    for s,t in zip(edge,edge[1:]):beam((*s,deck-.18),(*t,deck-.18),.058,amber)
            for sign in [-1,1]:
                rail=offset(path,1.228*sign)
                railing(rail,deck)
                ribbon(rail,.245,deck+.065,.097,'afa998')
            for u in [-.77,0,.77]:ribbon(offset(path,u),.022,deck+.009,.02,'a19986')
            for k in range(1,len(path)):
                count=round(hypot(path[k][0]-path[k-1][0],path[k][1]-path[k-1][1])/.78)
                for n in range(1,count+1):
                    p=toward(left[k-1],left[k],n/count)
                    q=toward(right[k-1],right[k],n/count)
                    beam((*p,deck+.004),(*q,deck+.004),.015,'b4aa9a')

def shore():
    group('星湖 · 水面')
    # The public mesh has a single horizontal plane. Reflections are resolved
    # with glossy rays in Cycles and a mirrored camera in the browser.
    p=ccw(site.shore)
    with material('Pond'):poly(p,water,'416858')
    group('星湖 · 驳岸与石栏')
    walk=offset(p,-.078,True)
    with material('Granite'):
        ribbon(walk,.81,.116,.26,'afaa9a','d3ccbd',True)
        ribbon(walk,.59,-.104,1.83,'695943',closed=True)
        ribbon(walk,.773,water+.19,.44,'65624e',closed=True)
        with material('LampStrip'):
            ribbon(offset(walk,.35,True),.076,-.108,.082,amber,closed=True)
        # Split revetment masonry into broken courses. Mortar is recessed.
        inner=offset(walk,.307,True)
        for i,a in enumerate(inner):
            b=inner[i-1]
            d=hypot(b[0]-a[0],b[1]-a[1])
            if d<.1:continue
            with frame(*a,atan2(b[1]-a[1],b[0]-a[0])):
                masonry(d,rng)
        reeds(walk,water)
    # Leave the two landings open all the way through the shore railing.
    inlets=[arm[-1] for arm in site.arms]
    order=sorted(min(range(len(p)),key=lambda j:hypot(a[0]-p[j][0],a[1]-p[j][1])) for a in inlets)
    q=offset(p,-.29,True)
    aa,bb=order
    for piece in (q[aa:bb+1],q[bb:]+q[:aa+1]):
        for reverse in [False,True]:
            if reverse:piece.reverse()
            start=piece[0]
            while len(piece)>2 and hypot(piece[1][0]-start[0],piece[1][1]-start[1])<2.18:
                piece.pop(1)
            d=hypot(piece[1][0]-start[0],piece[1][1]-start[1])
            piece[0]=toward(start,piece[1],min(.925,1.736/d))
        railing(piece,.116,spacing=1.776)
    group('星湖 · 靠岸小舟')
    with frame(-579.65,-1132.72,-.115):
        p=[(-1.77,-.47),(.91,-.56),(1.68,-.34),(1.897,0),(1.68,.34),(.91,.56),(-1.77,.47)]
        prism(p,water-.07,water+.144,'304b70','1c344e')
        ribbon(p,.065,water+.172,.175,'416996','476e9c',True)
        for k in range(12):
            u=k*.213-1.212
            box(u,0,water+.147,.19,.861,.017,'385373')
        for s in (-1,1):
            beam((-1.64,s*.399,water+.219),(1.147,s*.469,water+.216),.026,'b4bcc2')
            cyl(-1.596,s*.343,water+.228,.027,.13,'868982',8)
        ribbon(p,.086,water+.251,.109,'5276a0','91a9bf',True)
        for x in [-1.15,.05,1.075]:box(x,0,water+.206,.295,.87,.073,'738ead')
        beam((-1.65,0,water+.251),(-1.65,3.39,-.225),.02,'7a664b')
    with frame(-566.4,-1132.95,.416):
        for i in range(5):box(0,-i*.225,-.09-i*.212,1.14,.254,.195,'9e8c70')

def build():
    with placement(0,0,L.xinghu[2]):
        shore()
        crossing()
