"""Courtyard wings of the School of Computer Science and the folded Zall roof."""
from math import sqrt,atan2
from modern import *
import layout as L

sand='d6cbbc'
buff='e5dbcc'
plinth='847f77'
panel='928f89'
basalt='777572'
roof='506d73'
louver='46565e'
copper='eeb657'


def low_roof(x,y,w,d,z,rise=1.66,c=roof):
    """A shallow four-sided skirt surrounding a recessed flat roof."""
    with frame(x,y):
        box(0,0,z-.21,w+.52,d+.52,.42,'a6a098')
        box(0,0,z+.055,w+1.21,d+1.21,.23,buff)
        with material('Tile'):
            for a in range(4):
                width,depth=(w,d) if a%2==0 else (d,w)
                with frame(0,0,a*pi/2):
                    def p(t,v):
                        return ((t-.5)*(width+1.47-6.38*v),-(depth+1.47)/2+3.19*v,z+.18+rise*v)
                    face([p(0,0),p(1,0),p(1,1),p(0,1)],c)
                    beam(p(0,0),p(1,0),.15,'71868a')
                    beam(p(1,0),p(1,1),.2,'879c99')
                    n=max(4,int(width/.93))
                    for j in range(n):beam(p(j/n,0),p(j/n,1),.061,'6a8588')
        tile(0,0,z+rise+.18,w-4.9,d-4.9,'b0aea4')
        parapet(0,0,w-4.94,d-4.94,z+rise+.15,'a5aaa6',.27)


def secondary(x,y,w,d,h,rows=5,edges=(0,1,2,3),c=sand):
    envelope(x,y,w,d,h,c,'aba69a')
    for edge in edges:
        width,depth=(w,d) if edge%2==0 else (d,w)
        with frame(x,y,edge*pi/2):
            n=max(2,round(width/4))
            rect(0,-depth/2-.03,0,width,1.11,plinth)
            for j in range(rows):
                z=(h-.45)*j/rows
                for u in positions(width-1,n):
                    window(u,-depth/2,z+1.03,(width-1)/n*.72,(h-.45)/rows*.616,2,
                           lite=True,trim=buff)
                rect(0,-depth/2-.06,z+.34,width,.23,'ada59c')
    parapet(x,y,w,d,h,'b5aca1',.51)


def cs_yards():
    group('计算机学院 · 双院与中廊')
    # Central enclosed quadrangle and the court to the east. The western wing
    # stops short of the front, leaving a third, open garden.
    secondary(-18.21,31.84,13.36,12.18,19.95,5,(1,3))
    secondary(20.03,31.98,8.02,12.16,20.05,5,(1,3))
    secondary(60.22,23.21,8.68,30.09,19.97,5,(1,3))
    secondary(66,26.26,3.32,17.45,18.48,5,(0,1,2),plinth)
    for s in (-1,1):
        a,b=(-72.5,-11.48) if s<0 else (13.07,64.58)
        k=(a+b)/2
        secondary(k,47.38,b-a,18.91,20.11,5)
        low_roof(k,47.38,b-a,18.91,20.15,1.58)
        secondary(18.53*s,71.01,10.72,28.45,19.97,5,(1,3))
        roof_plant(k,46,22.03)
        for y in (43.3,52.92):
            glass(10.14*s,y,.82,6.31,17.82,3,6,deep=True)
        box(s*10.17,48.15,9.58,6.14,8.63,19.68,sand)
    box(-74.1,44.05,10.17,3.15,8.15,20.7,plinth)
    secondary(-24.75,94.4,45.48,18.45,19.96)
    low_roof(-24.75,94.4,45.48,18.45,20,1.32)
    secondary(.49,82.01,25.56,6.34,19.85,5,(0,))
    for x,y,w,d in [(0,51.4,22.9,52.6),(39.8,23.27,30.65,29.86),(-50,23,48.98,30.2)]:
        box(x,y,.012,w,d,.14,'a4b574')
        box(x,y,.091,w,2.7,.089,'d8c7aa')
        box(x,y,.094,2.74,d,.09,'d3c6ab')
        for s in (-1,1):
            hedge(x+s*(w*.5-3),y,.12,1.5,d*.53,.77)
    group('计算机学院 · 北侧圆楼')
    with frame(15.32,103.19):
        cyl(0,0,7.31,19.19,15.4,sand,36)
        for i in range(36):
            with frame(0,0,i*tau/36+pi/36):
                for j in range(4):
                    window(0,-19.14,1.21+j*3.57,2.6,2.17,2,lite=True)
                box(-1.61,-19.11,7.71,.26,.32,14.9,'bcb6a7')
        for i in range(5):cyl(0,0,.96+i*3.51,19.46,.21,buff,36)
        cyl(0,0,15.22,19.85,.41,plinth,36)
        for a,b,z,h,c in [(19.92,16.4,15.41,2.12,roof),(12.5,9.96,17.53,1.16,'739796')]:
            p=ring(0,0,a,36);q=ring(0,0,b,36)
            shape([(*i,z) for i in p]+[(*i,z+h) for i in q],
                  [(i,(i+1)%36,36+(i+1)%36,36+i) for i in range(36)]+[tuple(range(36,72))],c)


def cs_wing(s):
    x=43.83*s
    with frame(x,-1.39):
        envelope(0,0,42.06,19.07,20.38,sand,'b2ada1')
        low_roof(0,0,42.06,19.07,20.39,1.39)
        roof_plant(s*6,1,22.01,4)
        box(0,-9.59,1.86,42.1,.23,4.47,plinth)
        for i,u in enumerate(positions(39.9,12)):
            glass(u,-9.74,.66,3.05,2.74,2,1,rim=ink,colors=('4c7088','456073','4e6976'))
            for j in range(4):
                window(u,-9.55,5.23+3.79*j,2.71,2.25,2 if j<3 else 3,trim='c1bcaf')
            if i%2==0:
                box(u-1.63,-9.78,12.11,.53,.69,15.85,'e6dace')
                box(u+1.64,-9.77,10.8,1.04,.4,12.07,'a2968a')
            box(u,-9.64,16.03,3.22,.31,.34,'ded3c4')
        for u in (-20.51,20.51):
            box(u,-9.62,10.16,.95,.38,20.45,'dbd0be')
        for i in range(5):
            for u in positions(39.92,11):
                with frame(0,9.55,pi):
                    window(u,0,i*3.91+.91,2.49,2.43,2,lite=True)
            for u in positions(17.9,5):
                with frame(-21.05*s,0,-s*pi/2):
                    window(u,0,1.08+3.88*i,2.39,2.33,2,lite=True)
        with frame(s*24.7,1.3):
            secondary(0,0,7.66,16.14,18.68,5,(0,1 if s>0 else 3,2),'c8bead')
            secondary(s*5.31,-4.12,3.68,8.2,18.04,4,(0,2),plinth)

def cs_centre():
    group('计算机学院 · 正楼与院名')
    envelope(.25,12.88,50.16,25.76,28.33,sand,'aca79a')
    for k in (1,2,3):
        with frame(.25,12.88,k*pi/2):
            w,d=(50.16,25.76) if k==2 else (25.76,50.16)
            for j in range(7):
                z=4*j+.82
                for u in positions(w-1.92,round(w/4)):
                    window(u,-d/2,z,2.58,2.33,2,lite=True)
                rect(0,-d/2-.084,z-.42,w,.182,'aea89c')
    low_roof(.25,12.88,50.16,25.76,28.38,1.85,'7d8988')
    roof_plant(-10,18.6,30.48,3)
    roof_plant(11,18.6,30.48,3)
    # Four large horizontal lights and a narrow clerestory.
    for j in range(4):
        b=9.67+4.03*j
        for x,w,count in [(0,7.31,7),(-6.34,3.37,3),(6.34,3.37,3),(-10.31,2.72,2),(10.31,2.72,2)]:
            window(x,-.04,b,w,2.7,count,trim='cdc7ba')
        for s in (-1,1):
            window(s*18.7,-.03,b,3.22,2.7,3,trim='d6cfc2')
            window(s*22.04,-.03,b,1.35,2.7,1,trim='d6cfc2')
            box(s*20.83,-.24,b+1.28,.73,.61,4.05,buff)
    for x in positions(21.98,10):window(x,-.04,25.95,1.23,1.87,1)
    for s in (-1,1):
        window(s*18.7,-.04,25.95,3.09,1.87,3)
        window(s*22.04,-.04,25.95,1.42,1.87,1)
        box(s*23.12,-.12,18.87,.85,.79,19.14,buff)
        box(s*14.43,-.54,19.9,4.12,1.55,21.52,'797976')
        for j in range(4):
            window(s*14.43,-1.32,9.54+j*4.1,1.34,2.82,1,trim='7e7b75')
        for z in [26.22,28.51]:window(s*14.43,-1.32,z,1.32,1.28,1,trim='89847b')
        for i in range(9):box(s*14.43,-.61,30.42+i*.236,4.29,1.73,.156,'515353')
        for x in (17.73,20.02):box(s*x,3.07,30.55,.91,1.23,2.44,'d4cec3')
    box(0,-.19,24.85,24.96,.64,.42,'ede5d1')
    box(0,-.51,29.28,25.29,1.54,.75,'eee0ca')
    box(0,4.03,31.14,26,9.2,3.92,'c9c4bb')
    glass(0,-.63,29.79,24.21,2.94,18,2,rim='817b71',bar=.099,deep=True)
    box(0,4.02,33.22,26.86,10.14,.41,'e1dacb')
    box(0,.15,33.53,27.1,2.21,.23,'b9b3a4')
    for x in (-11.94,11.94):box(x,-.628,31.22,.53,.84,3.27,'ddd2be')
    # Outline of the gold crescent to the left of the roof inscription.
    for k in range(23):
        def a(t):
            r=.46+t*.233
            theta=pi*.44+t*1.91*pi
            return (-9.37+1.31*r*cos(theta),-1.11,31.29+1.24*r*sin(theta))
        beam(a(k/23),a((k+1)/23),.246,copper)
    for i,ch in enumerate('武汉大学计算机学院'):
        letter(ch,-6.97+2.005*i,-1.19,31.26,1.96,copper)


def cs_loggia():
    group('计算机学院 · 石门廊')
    box(0,-2.58,.611,45.5,5.43,1.22,'bdb5aa')
    box(0,-2.3,7.87,45.54,4.94,3.52,'928e86')
    box(0,-2.42,9.81,45.77,5.02,.39,'c2beb5')
    for s in (-1,1):
        box(s*20.65,-2.47,4.31,4.27,4.73,7.47,'98958f')
        joints(s*20.68,-4.855,1.16,4.13,7.91,4,12,'767572')
        box(s*15.3,-.17,3.67,6.23,.47,5.3,'8c8a86')
        joints(s*15.3,-.42,1.25,6.2,4.95,1,11,'696a6a')
    with material('Metalwork'):
        for i,x in enumerate(positions(36.51,5)):
            if i!=2:
                rect(x,-4.8,7.12,6.64,1.63,'616160')
                for j in range(9):rect(x,-4.845,7.22+.17*j,6.66,.036,'393f41')
            if i in (1,2,3):
                glass(x,-.41,1.21,7.21,4.86,6,2,bar=.108,deep=True,rim='615c56')
                box(x,-.65,4.04,7.32,.41,.34,'b7b5a9')
                for v in (-1,0,1):
                    rect(x+2.39*v,-.68,1.22,.093,2.66,silver)
                    for s in (-1,1):
                        box(x+2.39*v+s*.147,-.752,2.51,.05,.086,1.16,'dbd8ca')
        box(0,-.63,3.66,7.61,.38,.53,'353633')
    for x in (-11.35,-3.94,3.94,11.35):
        box(x,-4.11,3.68,.95,1.09,5.14,'777671')
        for z,w,h in [(1.43,1.22,.47),(4.86,1.26,.41),(5.23,1.07,.32),(5.74,1.03,.7)]:
            box(x,-4.12,z,w,w+.17,h,'c3beb1')
        for s in (-1,1):box(x+s*.34,-4.71,3.69,.135,.187,1.23,'f1dfb2')
    for x in positions(45.4,11):
        rect(x,-4.84,6.11,.035,3.45,'747473')
    for i in range(1,5):
        rect(0,-4.828,6.12+i*.691,45.5,.032,'767472')
    box(0,-4.859,7.89,7.54,.165,1.95,'aca9a3')
    letter('计算机学院',0,-4.99,7.92,1.31,'e5b96f')
    for i in (-1,1):
        steps(15.57*i,-8.6,.146,7.34,3.29,1.07,7,cheek=.17,rails=False)
        topiary(12.56*i,-6.51,.64,1.03)
    steps(0,-8.61,.147,22.81,3.33,1.074,7)
    paving(0,-12.87,.142,45.41,14.92,pitch=2.08,offset=True)


def computing():
    with placement(*L.computing):
        with material('Cladding'):
            cs_yards()
            group('计算机学院 · 东西两翼')
            for s in (-1,1):cs_wing(s)
            cs_centre()
            cs_loggia()
        group('计算机学院 · 入口广场')
        for s in (-1,1):
            streetlight(14.28*s,-11.37,.14,5.21,-s*.38)
            hedge(20.59*s,-9.2,.153,3.2,2.5,.91)
            for j in range(6):bicycle(s*(22.1+j*.79),-14.49,.126,1.32)
            for j in range(6):
                student(s*rand.uniform(1,17),rand.uniform(-18,-9),.148,rand.uniform(0,tau))
            for j in range(6):
                box(s*(5.17+j*2.89),-19.94,.68,.14,.14,1.1,silver)
            rail(s*5.21,-20,.133,s*19.71,-20,.133,.92,'94a0a4',bars=7)
        for i in (-1,1):
            box(i*49.45,-14.87,.034,52.74,8.15,.18,'bbb8af')

def gables():
    # Both gable planes fold towards the viewer in plan. Each bay's frame
    # follows the fold, including the louvres, beams and the glass behind them.
    for end in (1,-1):
        k=.298 if end==1 else .175
        apex=58.26 if end==1 else 57.25
        with frame(0,end*apex,pi if end==1 else 0):
            for side in (-1,1):
                slope=k*side
                c=1/sqrt(1+k*k)
                for j in range(5):
                    x=side*(j+.5)*7.94
                    with frame(x,abs(x)*k,atan2(slope,1)):
                        w=7.94/c
                        def top(u):return 28.09-abs(x+u*c)*.269
                        a,b=-w/2,w/2
                        with material('Glazing'):
                            face([(a,.031,6.19),(b,.031,6.19),(b,.031,top(b)),(a,.031,top(a))],'354852')
                        glass(0,-.057,6.28,w-.41,5.27,5,2,deep=True,rim='485560',bar=.137)
                        box(0,-.16,12.04,w,.58,1.11,'d4c9b6')
                        box(a+.27,-.2,9.4,.64,.76,6.39,'ddd1bb')
                        box(b-.09,-.18,9.4,.21,.71,6.39,'bcb4a3')
                        joints(0,-.468,11.53,w,1.02,6,1,'a29a8f')
                        if end==1 and side<0 and j==4:
                            letter('卓尔室内体质测试室',0,-.527,12.04,.784,'8c4031')
                        if j==0 and side==1:
                            letter('北 门' if end==1 else '南 门',-.8,-.545,12.08,.907,'365478')
                        with material('Metalwork'):
                            for s in (-1,1):
                                beam((s*w*.422,-.09,12.58),(-s*w*.424,-.09,top(-s*w*.424)-.16),.15,'727d80')
                            for u in (a,a*.5,0,b*.5,b):
                                box(u,-.236,6.24+top(u)*.5,.31 if u in (a,b) else .11,.4,top(u)-12.41,'3e4c58')
                            beam((a,-.42,top(a)),(b,-.42,top(b)),.46,louver)
                            z=12.71
                            while z<max(top(a),top(b)):
                                left,right=a,b
                                if z>top(a) or z>top(b):
                                    limit=((28.09-z)/.269-abs(x))/c
                                    if side<0:left=max(a,-limit)
                                    else:right=min(b,limit)
                                if right-left>.093:
                                    box((left+right)*.5,-.44,z,right-left,.312,.132,'58666d')
                                z+=.293
                            box(a,-.521,(12.35+top(a))*.5,.356,.62,top(a)-12.35,'364750')
            for s in (-1,1):
                beam((0,-.56,28.26),(s*39.89,k*39.89-.56,17.51),.66,'35464e')


def zall_roof():
    def coord(x,end,z=0):
        return (x,62.58-.294*abs(x) if end>0 else -60.77+.174*abs(x),
                29.14-.269*abs(x)+z)
    with material('Metalwork'):
        for s in (-1,1):
            for j in range(42):
                a=s*1.077*j
                b=s*1.077*(j+1)
                lo,hi=sorted((a,b))
                top=[coord(lo,-1),coord(hi,-1),coord(hi,1),coord(lo,1)]
                face(top,rand.choice(['426473','3e6270','416271','446775','456774']))
                face([(x,y,z-.527) for x,y,z in top[::-1]],'374851')
                beam(coord(b,-1,.048),coord(b,1,.048),.099,'648391')
                for t in (-1,1):
                    beam(coord(a,t,-.21),coord(b,t,-.21),.578,'3e5c66')
                    beam(coord(a,t,.059),coord(b,t,.059),.162,'67909e')
            beam(coord(s*45.24,-1,-.19),coord(s*45.24,1,-.19),.72,'36525f')
            for x in (1.7,29.7,36.8):
                beam(coord(s*x,-1,.12),coord(s*x,1,.12),.274,'698d98')
            for i in range(10):
                y=(i-4.5)*8.73
                beam((40*s,y,13.02),(45.21*s,y,16.44),.235,'394b54')
                beam((40*s,y,15.67),(45.21*s,y,16.44),.228,'41545c')
            # Ridge monitor and two translucent light strips.
            for y in positions(82,13):
                with material('Glazing'):
                    p=[(s*x,y+d,29.25-x*.269) for x,d in [(4,-2.82),(6.04,-2.82),(6.04,2.82),(4,2.82)]]
                    face(p if s>0 else p[::-1],'80a1a8')
        box(0,.5,29.14,.92,124.06,.49,'597886')


def sports_hall():
    group('卓尔体育馆 · 基座与侧廊')
    p=[(-39.68,46.38),(0,58.26),(39.68,46.38),(39.68,39.14),(42.44,38.1),
       (42.44,31.19),(46.12,29.2),(46.12,-31.29),(42.48,-32.94),
       (42.48,-41.25),(39.68,-41.32),(39.68,-50.32),(0,-57.25),
       (-39.68,-50.32),(-39.68,-41.32),(-42.48,-41.25),(-42.48,-32.94),
       (-46.12,-31.29),(-46.12,29.2),(-42.44,31.19),(-42.44,38.1),(-39.68,39.14)]
    prism(p,-.71,6.08,'9c968b','c5c3ba')
    for s in (-1,1):
        with frame(39.67*s,-1.96,pi/2*s):
            box(0,1.22,11.58,96.77,2.61,10.9,'bfb9ab')
            for x in positions(94.23,13):
                glass(x,-.157,8.04,6.8,7.88,4,3,rim='58646a')
                for i in range(6):
                    box(x-3.04+1.17*i,-.345,12,.18,.599,7.99,'535d60')
            box(0,-2.69,7.49,63.2,7.64,2.97,'cfcabc')
            box(0,-2.74,9.12,65.19,8.17,.45,'687a81')
            for u in positions(59.7,10):
                glass(u,-6.51,1.12,5.42,5.62,4,2,deep=True)
                box(u-2.92,-6.6,3.87,.51,.54,7.62,'d2cdc0')
            for j in range(5):box(0,-6.61,7.13+.3*j,62.53,.42,.14,'65727a')
            for i in (-1,1):
                box(i*37.59,-1.44,9.62,9.3,3.24,7.44,'c7bcac')
                glass(i*37.59,-3.11,.99,7.41,10.15,4,4)
                box(i*37.59,-1.96,13.45,10.62,4.49,.45,'4b626c')
    group('卓尔体育馆 · 山墙百叶')
    gables()
    group('卓尔体育馆 · 双坡金属屋面')
    zall_roof()

def north_terrace():
    group('卓尔体育馆 · 北门月台与三道宽阶')
    # The lower edge of the terrace steps back twice toward the east.
    path=[(-45.7,44),(0,58.06),(39.5,44),(54.6,43),(54.6,59.51),
          (42,59.51),(42,67.37),(21.1,67.37),(21.1,70.55),
          (4.25,70.55),(4.25,76.5),(-45.7,76.5)]
    with material('Granite'):
        prism(path,-.42,6.19,'908c82','c1bfb6')
        for k in (1.2,2.4,3.6,4.8,5.93):
            for l,r,y in [(4.25,21.1,70.55),(21.1,42,67.37),(42,54.6,59.51)]:
                box((l+r)*.5,y+.016,k,r-l,.075,.039,'726f65')
        for a,b,end,y in [(4.25,9.4,70.55,87),(21.12,27.8,67.37,79),(40.03,44.6,59.51,66.25)]:
            box((a+b)/2,(end+y)/2,3.15,b-a,y-end,6.08,'989588')
            box((a+b)/2,(end+y)/2,6.18,b-a+.32,y-end+.12,.29,'d8d6c9')
            hedge((a+b)/2,(y+end)*.5,6.291,b-a-1.12,y-end-1.29,.72)
            rail(a,y,6.25,b,y,6.25,.95,'90999a')
            for j in range(1,6):box((a+b)/2,y+.016,j*1.02,b-a,.04,.032,'767571')
            for j in range(4):box(a+(j+1)*(b-a)/5,y+.016,3.24,.024,.04,6.05,'767571')
        for i,(x,y,end,w) in enumerate([(15.31,94.4,70.53,11.15),(33.78,84.36,67.35,11.52),(50.78,75.67,59.47,11.39)]):
            with frame(x,y,pi):
                rise=6.048
                run=end*-1+y
                landing=3.11 if i==0 else 1.78
                flight=(run-landing)/2
                steps(0,0,.141,w,flight,rise*.5,19,cheek=.36,c='a19b94')
                box(0,flight+landing*.5,.141+rise*.25,w+.722,landing,rise*.5,'a8a197')
                steps(0,flight+landing,.141+rise*.5,w,flight,rise*.5,19,cheek=.36,c='a19b94')
                box(0,run-.5*flight,.141+rise*.25,w+.719,flight,rise*.5,'928f85')
                for s in (-1,1):
                    u=s*(w/2+.18)
                    rail(u,flight,3.345,u,flight+landing,3.345,c='9da6a8')
                    box(u,landing*.5+flight,3.23,.38,landing,.23,'d5d5cf')
                if i==2:
                    rail(0,0,.257,0,flight,3.284,c='757e80')
                    rail(0,flight,3.284,0,flight+landing,3.284,c='757e80')
                    rail(0,flight+landing,3.284,0,run,6.307,c='757e80')
            box(x,end-1.87,5.98,w+.63,4.08,.412,'c9c7be')
        box(52.75,54.04,3.04,8.43,10.92,6.14,'adab9f')
        box(52.71,54.02,6.13,8.41,10.91,.12,'d0cdc0')
        for x in (-32,-18,-4):
            hedge(x,67.2,6.2,9.81,2.05,.71)
            topiary(x,67.28,6.45,1.23)
        rail(-40,72.19,6.2,2,72.19,6.2,.97,'a5afb1')
        rail(57.02,47.59,6.21,57.02,59.38,6.21,1.01,'a5afb1')
        for x,y in [(24.38,80.62),(6.59,88.68),(42.55,67.68)]:
            hedge(x,y,.156,3.9,1.7,.92)
    # Secondary staircase on the south gable.
    box(0,-54.54,3.01,53,8.3,6.27,'b0a99c')
    steps(0,-74.6,.1,24.2,16.04,6.03,36)
    for s in (-1,1):
        rail(12.78*s,-58.41,6.16,26.12*s,-58.41,6.16)
        hedge(s*19.62,-62.59,.1,9.51,4.42)


def annex():
    group('卓尔体育馆 · 附馆')
    with frame(-26.62,98.53):
        envelope(0,0,40.42,43.78,9.13,'d1c5b1','ada89e')
        for j in range(4):
            with frame(0,0,j*pi/2):
                w,d=(40.42,43.78) if j%2==0 else (43.78,40.42)
                for x in positions(w-1.74,7):
                    glass(x,-d/2-.07,1.29,4.77,6.78,3,3,deep=True)
                    box(x-2.58,-d/2-.2,4.73,.38,.52,8.83,'cfcbc0')
                box(0,-d/2-.17,5.22,w+.35,.75,.52,'e3d8bf')
        low_roof(0,0,40.53,43.85,9.29,1.69,'426878')
        for i in range(2):
            box(0,-9+18*i,11.27,23,7,.21,'9da9a8')


def plaza():
    group('桂园广场 · 石阶与铺地')
    paving(31.38,87.48,.136,74.96,76.5,pitch=3.84,offset=True)
    for x in (3.32,26.34,43.35,58.66):
        tile(x,106.65,.163,.63,36.22,'918c86')
    for y in (102.18,115.54,123.38):
        tile(31.45,y,.163,74.66,.58,'918c86')
    # Central raised lawn and its short cross steps.
    for x,w,y in [(14.91,18.1,108.41),(35.03,12.14,102.74),(50.7,11.29,98.38)]:
        d=124.08-y
        box(x,y+d*.5,.373,w,d,.5,'a9a59d')
        box(x,y+d*.5,.643,w+.045,d+.067,.11,'cfcbc2')
        tile(x,y+d*.5,.705,w-.54,d-.54,'92a25b')
        for u in (-1,1):
            with frame(x+u*w/2,y+5.39,-u*pi/2):
                steps(0,-1.52,.14,3.64,1.52,.54,4,rails=False,cheek=0)
        for u in (-1,1):
            box(x+u*(w/2-.91),y+1.09,2.89,.32,.32,4.38,'909799')
            box(x+u*(w/2-.91),y+1.09,5.27,.33,.33,.6,'f7e5b8')
    with material('Track'):
        box(0,132.97,.004,145.6,7.19,.184,'666a6a')
        for x in positions(141,21):
            tile(x,132.97,.113,3.78,.164,'f2c85e')
        for s in (-1,1):
            box(0,132.97+3.65*s,.141,145.67,.315,.254,'c9c9bf')
        for x in (-43.6,4.2,40.15):
            for i in range(8):tile(x+i*.76-2.7,132.97,.124,.49,6.82,'dadacf')
    for a,b in [(6.9,22.1),(29.31,37.17),(44.79,57.3)]:
        rail(a,125.05,.12,b,125.05,.12,.922,'a7b2b1',spacing=2,bars=10)
    for x,y in [(25.7,119.6),(1.1,106.5),(44.6,109.24),(60.8,90.43)]:
        streetlight(x,y,.141,7,1.1)
    for i in range(9):bicycle(-4.78,91.3+i*2.1,.143,.95)
    for i in range(21):
        x=rand.choice((3.4,26.41,43.2,58.24))+rand.uniform(-1,1)
        student(x,rand.uniform(96.3,123.18),.136,rand.uniform(-.7,.7)+rand.choice([pi,0]))
    for i in range(7):student(-2.84+rand.uniform(-.61,3.47),rand.uniform(78,101),.154,0)


def build():
    computing()
    with placement(*L.zall):
        with material('Cladding'):
            sports_hall()
            north_terrace()
            annex()
        plaza()
