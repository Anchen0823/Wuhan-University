"""Zhuyuan sports grounds and the library at the north end of the field."""
from math import sqrt
from modern import *
import layout as L

white='f6efdc'
blue='629ba7'
turquoise='39877e'
track_red='b65e4b'


def pitch():
    def loop(r):
        return [(s*r*cos(i*pi/54),s*(42.195+r*sin(i*pi/54)))
                for s in (1,-1) for i in range(55)]
    with material('Track'):
        box(0,0,-.19,105.2,181.8,.58,'5b9086')
        poly(loop(46.55),.127,track_red)
        # Straight sprint extension and the staggered starting marks.
        tile(-41.39,-5,.136,10.11,110,track_red)
        for j in range(9):
            r=36.5+1.22*j
            line(loop(r),.172,.102,white,True)
            line([(-r,-60),(-r,50)],.176,.095,white)
            for s in (-1,1):
                t=.004+pi*j*1.22/r
                if j<8:line([(s*a*cos(t),s*(42.195+a*sin(t))) for a in (r,r+1.225)],.178,.125,white)
        for d in (-59.5,-50,42.195,49.5):
            line([(-46.26,d),(-36.5,d)],.185,.112,white)
        for y in (-37,32):
            for k in range(8):
                tile(-37.1-1.22*k,y,.18,.42,.15,'f3c656')
        poly(loop(36.425),.153,'528b79')
        w,d=34,52.5
        for k in range(16):
            tile(0,(k-7.5)*6.68,.177,68.95,6.68+1e-4,('699951','629250')[k%2])
        line([(-w,-d),(w,-d),(w,d),(-w,d)],.203,.16,white,True)
        line([(-w,0),(w,0)],.204,.16,white)
        line(ring(0,0,9.15,60),.203,.155,white,True)
        poly(ring(0,0,.24,14),.203,white)
        for s in (1,-1):
            for a,b in [(20.16,16.5),(9.16,5.5)]:
                line([(-a,d*s),(-a,(d-b)*s),(a,(d-b)*s),(a,d*s)],.203,.16,white)
            line([(9.15*sin(j*.046),s*(d-11-9.15*cos(j*.046))) for j in range(-20,21)],.202,.16,white)
            poly(ring(0,s*(d-11),.2,12),.205,white)
            for a in (-1,1):
                line([(a*(w-cos(j*pi/14)),s*(d-sin(j*pi/14))) for j in range(8)],.204,.14,white)
    for s in (-1,1):
        with frame(0,52.5*s,0 if s>0 else pi):
            for u in (-3.66,3.66):
                cyl(u,0,1.41,.072,2.48,white,8)
                beam((u,0,2.63),(u,1.12,2.48),.06,white)
                beam((u,1.12,2.48),(u,1.98,.21),.053,white)
                box(u,1,.22,.079,2,.079,white)
            box(0,0,2.63,7.42,.145,.145,white)
            box(0,1.12,2.48,7.35,.05,.05,white)
            for u in positions(7.32,27):beam((u,1.12,2.48),(u,1.98,.21),.016,'deddd0')
            for i in range(10):box(0,1.99-i*.086,.21+i*.227,7.33,.018,.018,'deddd0')
    for s in (-1,1):
        with frame(-.6 if s>0 else 0,64.85*s):
            basketball()
    for x in (-40.7,40.2):
        with frame(x,-81.2):volleyball()
    # Climbing frame in the foreground of the south-to-north view.
    with material('Metalwork'):
        for x in (-2,2,6.1):
            for y in (-89,-87.95):cyl(x,y,1.46,.065,2.76,'253c56',8)
        for i in range(11):
            for x in (-2,2,6.1):
                box(x,-88.48,.36+i*.24,.052,1.04,.052,'d7ad58')
        for y in (-89,-87.95):box(2.05,y,2.81,8.1,.086,.086,'344963')
        for x in positions(8.1,26):box(2.05+x,-88.48,2.8,.056,1.04,.056,'c3a451')


def basketball():
    with material('Track'):
        tile(0,0,.179,29.6,16.26,'538e85')
        line([(-14,-7.5),(14,-7.5),(14,7.5),(-14,7.5)],.204,.106,white,True)
        line([(0,-7.5),(0,7.5)],.2,.093,white)
        line(ring(0,0,1.8),.201,.095,white,True)
        for s in (-1,1):
            tile(s*11.1,0,.186,5.78,4.9,'bb7759')
            line([(s*14,-2.45),(s*8.2,-2.45),(s*8.2,2.45),(s*14,2.45)],.209,.097,white)
            line(ring(8.2*s,0,1.8),.208,.092,white,True)
            line([(14*s,-6.6)]+[(s*(12.42-6.75*cos(j*.068)),6.75*sin(j*.068)) for j in range(-20,21)]+[(14*s,6.6)],.203,.1,white)
    for s in (1,-1):
        with frame(s*14,0,s*pi/2):
            c='268357'
            box(0,-2.05,.4,1,2,.48,c)
            beam((0,-1.55,.47),(0,-1.75,3.26),.212,c)
            beam((0,-1.75,3.26),(0,-1.34,3.61),.204,c)
            beam((0,-1.34,3.61),(0,1.19,3.61),.182,c)
            for side in (-1,1):
                beam((side*.37,-2.86,.6),(0,-1.75,3),.05,metal)
                beam((0,-.5,3.6),(side*.71,1.14,3.25),.083,c)
                box(side*.88,1.2,3.65,.058,.069,1.08,c)
            with material('Glazing'):box(0,1.2,3.65,1.8,.049,1.06,'9abcd1')
            for z in (3.14,4.18):box(0,1.2,z,1.8,.078,.054,c)
            for z in (3.32,3.73):box(0,1.232,z,.57,.04,.045,white)
            for a in (-.27,.27):box(a,1.232,3.52,.044,.04,.43,white)
            loop=ring(0,1.54,.231,16)
            for a,b in zip(loop,loop[1:]+loop[:1]):beam((*a,3.23),(*b,3.23),.038,'bb5534')
            for j in range(8):
                beam((*loop[2*j],3.22),(.132*cos(j*pi/4),1.54+.132*sin(j*pi/4),2.92),.016,white)


def volleyball():
    with material('Track'):
        tile(0,0,.151,19.4,10.3,'868d83')
        line([(-9,-4.5),(9,-4.5),(9,4.5),(-9,4.5)],.183,.104,white,True)
        for x in (-3,0,3):line([(x,-4.5),(x,4.5)],.183,.08,white)
    for y in (-5,5):cyl(0,y,1.49,.061,2.71,'2c4361',8)
    for u in positions(9.92,46):
        h=2.58+.09*(u/5)**2
        box(0,u,h-.5,.016,.016,1,metal)
    for j in range(7):
        for i in range(-6,6):
            def pt(k):return (0,k*5/6,1.58+j/6+.09*(k/6)**2)
            beam(pt(i),pt(i+1),.039 if j==6 else .014,white if j==6 else metal)

def membrane():
    """Four masts. A catenary edge, double curvature and two depths of steel truss."""
    n=16
    span=9.96
    steel='d6dbd8'
    def skin(u,v):
        # Distance from the high point, with curved arcs between the perimeter stays.
        radius=sqrt(u*u+v*v-.62*u*u*v*v)
        z=7.24+3.18*(max(0,1-radius)**2.45)+.61*(1-u*u)+.48*(1-v*v)
        return (u*span/2,v*(6.75-.75*(1-u*u)),z)
    for mid in positions(span*4,4):
        with frame(mid,0):
            with material('Fabric'):
                vs=[skin(i*2/n-1,j*2/n-1) for j in range(n+1) for i in range(n+1)]
                fs=[]
                for i in range(n):
                    for j in range(n):
                        a=j*(n+1)+i
                        fs.extend([(a,a+1,a+n+2),(a,a+n+2,a+n+1)])
                shape(vs,fs,'faf8f1')
                shape([(x,y,z-.038) for x,y,z in vs],[p[::-1] for p in fs],'e1e4df')
            with material('Metalwork'):
                cyl(0,0,9.89,.098,4.74,steel,10)
                cyl(0,0,11.45,.255,.16,'b0babc',10)
                for j in (-1,1):
                    for k in (-1,1):
                        beam((j*4.96,k*4.92,7.33),(0,0,10.76),.067,steel)
                    prev=None
                    for i in range(n+1):
                        a=skin(i*2/n-1,j)
                        b=(a[0],a[1]+.22*j,a[2]-.52)
                        if prev is not None:
                            beam(prev[0],a,.115,steel)
                            beam(prev[1],b,.079,steel)
                            beam(prev[i%2],[a,b][(i+1)%2],.046,steel)
                        prev=(a,b)
                for y in (-3.52,3.56):
                    beam((-span/2,y,7.36),(span/2,y,7.36),.163,steel)
                    beam((0,y,7.36),(0,0,9.16),.15,steel)
                beam((0,-3.52,7.36),(0,3.56,7.36),.17,steel)
    for x in [span*j for j in (-2,-1,0,1,2)]:
        for y in (-3.51,3.51):
            cyl(x,y,4.11,.178,6.63,steel,10)
            for s in (-1,1):
                beam((x,y,5.23),(x,y+s*3.11,7.21),.129,steel)
                if abs(x+s*2.6)<20:beam((x,y,5.42),(x+s*2.6,y,7.32),.144,steel)
        beam((x,-6.7,7.19),(x,6.7,7.19),.163,steel)


def stands():
    # South terrace and continuous rails along the two sides.
    for s in (-1,1):
        with frame(0,90.91*s,0 if s>0 else pi):
            for j in range(7):
                b=.33*(j+1)
                box(0,j*.772+.389,b/2,105.2,.774,b,('bdc8c6' if s==1 else 'd7cfbe'))
                for i in (-1,1):
                    box(24*i,j*.772+.39,b+.037,27,.65,.093,'83b1c2' if s==1 else 'c3b6a6')
            for x in (-42,-12,12,42):steps(x,-.1,.134,2.5,5.55,2.23,14,rails=False,cheek=0)
            for l,r in [(-52,-43.48),(-40.5,-13.6),(-10.4,10.4),(13.6,40.5),(43.48,52)]:
                rail(l,0,.19,r,0,.19,bars=8)
            rail(-52,5.21,2.31,52,5.21,2.31)
    for s in (-1,1):
        sections=[(-90,-51),(-48,48),(51,90)] if s<0 else [(-90,-24),(24,90)]
        for a,b in sections:
            for j in range(6):
                h=.32*(j+1)
                box((48.7+j*.77)*s,(a+b)/2,h*.5,.775,b-a,h,'b8beb7')
                if j>0:
                    box((48.7+j*.77)*s,(a+b)/2,h+.032,.67,b-a-.11,.075,
                        '80b7c9' if (a+b)*s>0 else '89afbc')
            rail(48.3*s,a,.14,48.3*s,b,.14,bars=7)
            rail(52.77*s,a,1.92,52.77*s,b,1.92)
    with frame(51.47,.77,-pi/2):
        box(0,0,.77,39.76,9.62,1.54,'b4aea1')
        box(0,0,1.615,40.12,9.78,.19,'d2cebf')
        box(0,3.94,3.24,38.95,1.71,3.29,'c2bdb0')
        for i in range(3):
            box(0,1.04+i*.75,1.84+.26*i,38.92,.77,.28,'c6c7bc')
        for x in (-18,18):
            glass(x,3.047,1.69,2.17,2.49,2,2)
        for x in (-13,13):
            glass(x,3.046,2.79,4.32,1.37,4,2)
        letter('武 汉 大 学',0,3.015,3.75,1.025,'614337')
        for i in range(3):
            for x in positions(35,32):
                if any(abs(x-j)<.6 for j in (-10,0,10)):continue
                box(x,1.03+i*.75,2.08+.26*i,.85,.44,.16,'7396a2')
                box(x,1.25+i*.75,2.26+.26*i,.85,.079,.39,'6a8f9a')
        for s in (-1,1):
            steps(21.45*s,-6.15,.14,2.66,5.9,1.562,10,cheek=.14,rails=True)
            box(21.45*s,2,.833,2.9,4.56,1.67,ashlar)
            rail(22.79*s,-.27,1.69,22.79*s,4.6,1.69)
            rail(10.09*s,-4.58,1.71,19.71*s,-4.58,1.71)
        group('竹园操场 · 张拉膜与钢桁架')
        membrane()
    # Lighting and the long jump runway on the west side of the grounds.
    tile(-48.1,51,.212,1.61,48.4,'a36554')
    tile(-47.84,81,.213,3.14,8.16,'dac8a4')
    for a in (-1,1):
        for b in (-1,1):
            with frame(50.5*a,84*b,pi if b<0 else 0):
                cyl(0,0,7.24,.126,14.4,'c2c3ba',9)
                box(0,0,14.13,2.59,.216,.23,'757c7a')
                for x in positions(2.7,4):
                    box(x,0,14.51,.608,.26,.61,'7e8686')
                    rect(x,-.14,14.29,.51,.44,'ffefd0')

def library():
    group('信息学部图书馆 · 书库与天窗')
    with material('Cladding'):
        envelope(0,14.2,90.9,28.4,23.92,'dad8cf','a4a5a1')
        envelope(.8,32.56,60.6,8.4,20.68,'d1cec3','b4b6ac')
        parapet(0,14.2,90.8,28.38,23.91,'d4d2c8')
        roof_plant(28,23,23.96,4)
        roof_plant(-28,23,23.96,4)
        for x in (-14,14):
            box(x,18.8,24.54,7,12.2,1.16,'c3c6bf')
            with material('Glazing'):
                for i in positions(11.88,9):tile(x,18.8+i,25.165,6.79,1.22,'829da2')
        for s in (-1,1):
            with frame(s*45.45,14.2,s*pi/2):
                for u in positions(25.2,8):
                    for j in range(5):window(u,0,1.33+j*4.51,2.21,2.84,2,lite=True)
            with frame(0,28.4,pi):
                for u in positions(13,4):
                    for j in range(5):window(s*38+u,0,1.36+j*4.51,2.2,2.84,2,lite=True)
        with frame(.8,36.76,pi):
            for j in range(4):glass(0,-.065,1.24+j*4.94,55,3.36,27,2)
        group('信息学部图书馆 · 门厅与题字')
        # Broad limestone border framing a glass reading room and two ribbed wings.
        box(0,-.31,22.57,90.92,.87,4.38,'e0ded4')
        joints(0,-.766,20.41,90.92,4.33,53,3,'c2beb4',.045)
        glass(0,-.14,1.06,75.4,19.58,41,9,rim='445660',bar=.138,deep=True)
        for j in (5.16,9.52,13.74,18.01):box(0,-.366,j,76,.264,.262,'83949b')
        for s in (-1,1):
            with frame(24.63*s,-.53):
                box(0,0,9.11,24.8,1,17.86,'d5d1c5')
                box(0,-.22,17.78,25.6,1.39,.97,'edeae1')
                for x in positions(18.52,8):
                    glass(x,-.55,2.6,1.33,14.2,1,5,rim='566570',bar=.103)
                    box(x+.72,-.62,9.7,.19,.32,14.34,'efebe0')
                for a in (-1,1):
                    joints(a*10.93,-.529,1,2.8,16.07,2,10,'b5b2a7')
            box(s*41.32,-.29,10.12,8.26,.9,20.47,'dcdad1')
            joints(s*41.32,-.762,.12,8.26,20.17,5,12,'b3b5a9')
            box(13.1*s,-.818,1.23,1.92,1.29,2.1,'b1b3ab')
        letter('图 书 馆',0,-.86,22.5,2.44,'704339')
        box(0,-2,5.2,22.68,4.35,.43,'b7c1c3')
        box(0,-4.11,5.26,23,.24,.64,'eeeee2')
        for x in positions(19.2,6):
            box(x,-2.94,2.96,.43,.54,4.24,'d1d0c6')
            glass(x,-.57,1.02,2.88,3.65,3,1,deep=True)
        paving(0,-11,.114,75.8,21.7,pitch=3)
        box(0,-2,.573,23.42,4.72,.95,'c4bfb2')
        steps(0,-7.23,.113,22.17,2.87,.925,6)
        for s in (-1,1):
            hedge(22.1*s,-7,.114,15,3.6,1.22)
            hedge(26*s,-17.32,.113,19,1.86,.71)
            for x in (12.8,32.5):streetlight(x*s,-12,.113,5.35,-s)
        cyl(0,-16.1,7.48,.073,14.57,'d5dad3',9)
        cyl(0,-16.1,.41,.62,.61,'817c70',12)
        def cloth(x,y):
            return -.094*x,-16.1+.21*sin(x*.237),14.52-.094*y-.014*x
        for j in range(30):
            p=[cloth(j,0),cloth(j+1,0),cloth(j+1,20),cloth(j,20)]
            face(p,'bd4a3f');face(p[::-1],'bd4a3f')
        from math import atan2
        for x,y,r in [(5,5,3),(10,2,1),(12,4,1),(12,7,1),(10,9,1)]:
            a=-pi/2 if r==3 else atan2(5-y,5-x)
            corners=[cloth(x+d*cos(a+i*pi/5),y+d*sin(a+i*pi/5))
                     for i,d in enumerate([r,.382*r]*5)]
            for side in (-1,1):
                p=[(u,v+.016*side,w) for u,v,w in corners]
                face(p if side<0 else p[::-1],'ffda52')
        for x,y,a in [(-10,-19,.4),(-9,-18.6,.64),(7,-15,2.9),(9,-10,-1.07),(-4.6,-9,2.67)]:
            student(x,y,.128,a)


def football(x,y,z):
    """A light ball with twelve dark panels on an icosahedral arrangement."""
    r=.111
    oval(x,y,z,r,r,r,white,15,10)
    for s in (-1,1):
        for j in range(6):
            az=j*tau/5+(0 if s==1 else pi/5)
            dz=s*(1 if j==5 else 1/sqrt(5))
            h=sqrt(1-dz*dz)
            a,b=cos(az),sin(az)
            normal=(h*a,h*b,dz)
            u=(-b,a,0)
            v=(-dz*a,-dz*b,h)
            centre=[t+d*r*1.009 for t,d in zip((x,y,z),normal)]
            loop=[tuple(centre[k]+p*u[k]+q*v[k]-.007*normal[k] for k in range(3))
                  for p,q in ring(0,0,.039,5)]
            for i in range(5):face([centre,loop[i-1],loop[i]],charcoal)


def build():
    with placement(*L.zhuyuan):
        group('竹园操场 · 跑道与球场')
        pitch()
        group('竹园操场 · 看台与照明')
        stands()
        group('竹园操场 · 课间')
        for s in (-1,1):
            for i in range(6):
                student(s*rand.uniform(37.7,41.9),rand.uniform(-41,41),.167,pi/2*(1-s),sport=True)
            with frame(-.6 if s>0 else 0,64.85*s,pi if s>0 else 0):
                for x,y,a,pose in [(-5.2,-3.8,1.19,'drive'),(-3.1,-4.7,-1.9,'guard'),
                                   (-8.45,2.8,.81,None),(.28,.36,-1.46,None),
                                   (5.24,-1.81,1.24,None),(9.2,2.38,-1.14,'guard'),
                                   (8.9,-2.38,2.26,'shot')]:
                    student(x,y,.182,a,sport=True,pose=pose)
        student(-3.05,-15.4,.18,1.65,sport=True)
        student(-.41,-15.02,.18,-1.33,sport=True)
        football(-2.31,-15.36,.289)
        for i in range(15):
            student(rand.uniform(-29,29),rand.uniform(-44,44),.179,rand.uniform(0,tau),sport=True)
    with placement(*L.it_library):library()
    north_residence()
    practice()
def north_residence():
    """The pale gridded tower visible to the left of the library."""
    group('信息学部 · 18舍与屋顶构架')
    with placement(*L.dorm18),material('Cladding'):
        w,d,step=69.66,21.92,3.28
        h=step*14+.63
        envelope(0,0,w,d,h,'d4d1c8','b5b4ae')
        parapet(0,0,w,d,h,'d8d8d3')
        for s in (-1,1):
            with frame(0,s*d/2,pi if s>0 else 0):
                for i in range(14):
                    b=step*i
                    glass(0,-.05,b+.84,w-1.86,2.17,45,1,rim='667372',bar=.065)
                    rect(0,-.137,b+2.34,w-1.85,.072,'647376')
                    box(0,-.19,b+.49,w,.46,.871,'e4dfd4')
                for i in range(23):
                    c='f1ebdd' if i%5==2 else 'd6d7d1'
                    box((i-11)*3.086,-.24,h/2,.41 if i%5 else .82,.534,h+.1,c)
            with frame(s*w/2,0,s*pi/2):
                for i in range(14):
                    for u in (-4.65,4.65):window(u,0,step*i+.89,1.81,1.99,2,lite=True)
                for u in (-9,-1,1,9):box(u,-.246,h*.5,.48,.64,h,'ebece5')
                joints(0,-.039,0,d,h,8,14,'b9bbb5')
        box(3,-11.35,h/2,8.38,3.21,h+.42,'d4d5ce')
        for i in range(14):glass(3,-12.993,i*step+.85,4.3,2.17,3,1)
        # Unroofed screen in front of the set-back mechanical floor.
        for x in positions(38,12):
            box(15.5+x,-10.7,h+1.94,.53,.74,3.96,'d2d3cc')
        box(15.5,-10.7,h+3.98,38.44,.83,.75,'e1dfd7')
        box(34.4,0,h+3.98,.84,21.99,.75,'e1dfd7')
        for y in (-10.6,-3,4,10.6):box(34.4,y,h+1.94,.72,.67,3.99,'d2d3cc')
        box(11,1,h+1.4,24,7,2.9,'c3c4bb')
        roof_plant(-11,4,h+.04,4)


def practice():
    group('竹园东侧 · 球场与围网')
    with placement(*L.courts):
        box(.3,-2.8,-.33,18.7,131.83,.86,'b47256')
        for x,y in [(.6,44.73),(.07,-12.44),(-.12,-49.58)]:
            with frame(x,y,pi/2):basketball()
        for x in (-.37,21):
            with frame(x,17.52):
                box(0,0,-.17,20.03,13.93,.565,'a37056')
                volleyball()
        with material('Metalwork'):
            for x in (-9.31,9.83):
                for a,b in [(-67,-34),(-30,5.3),(10.2,24),(27,62.5)]:
                    for y in (a,b):
                        beam((x,y,.12),(x,y,3.92),.096,'3c6660')
                    for j in range(1,ceil((b-a)/3.3)):
                        y=a+(b-a)*j/ceil((b-a)/3.3)
                        box(x,y,1.97,.076,.076,3.85,'426d66')
                    for j in range(8):box(x,(a+b)/2,.352+j*.503,.026,b-a,.035,'568678')
                for y in (-61,-29,22,58):streetlight(x,y,.097,6.19,-1 if x>0 else 1)
