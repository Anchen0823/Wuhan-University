"""The east approach to the Lei Jun Technology Building, and Zhenhua Hall."""
from math import sqrt
from modern import *
import layout as L

white='e7e7e2'
shell='dcdfdb'
pale='c5ccc9'
glint='aabec0'
fins='b9c6c6'
navy='354955'
eave='394a51'
frit=('73909a','688189','67818c','73929a','597480')
slate='666862'
ivory='d3d0c6'


def ribbon(w,h,n,floors,*,fine=False):
    """Grid of ceramic fins against the shading layer of the glass curtain wall."""
    step=(h-4.4)/floors
    bay=w/n
    for j in range(floors):
        z=step*j
        glass(0,-.092,z+.67,w-.59,step-.95,n*2,2 if fine else 1,bar=.082,rim='415058')
        box(0,-.254,z+.12,w,.53,.73,white)
        for dz in (.84,1.34,1.81) if fine else (.91,):
            box(0,-.606,z+step-dz,w,.42,.152,'c7ceca')
    for j in range(n+1):
        box(-w*.5+j*bay,-.307,(h-4.48)*.5,.38 if j%4 else .7,.72,h-4.11,shell)
    box(0,-.285,h-4.21,w+.13,.65,.59,white)
    glass(0,-.064,h-3.85,w,3.79,max(5,round(w/1.55)),2,deep=True,bar=.087,rim='485965')


def corner(u,w,h,*,slit=False):
    box(u,-.498,h*.5-.37,w,1.47,h-.16,white)
    joints(u,-1.253,.021,w,h-.77,max(3,round(w/1.42)),round(h/2.05),'a4aaa7',.044)
    if slit:
        for j in range(7):
            z=1.45+(h-2.29)*j/7
            for side in (-1,1):
                window(u+side*w*.233,-1.247,z,.972,(h-2.3)/7-.975,1,
                       trim='d5d9d6',rim='59676c')


def tower(x,y,w,d,h,levels,*,south=False):
    with frame(x,y):
        envelope(0,0,w,d,h-.56,shell,'c6c9c5')
        for j in range(4):
            width,depth=(w,d) if j%2==0 else (d,w)
            with frame(0,0,pi/2*j):
                with frame(0,-depth/2):
                    ribbon(width,h,round(width/2.47),levels,fine=j in (1,2) or not south)
                    for side in (-1,1):
                        bw=5.71 if j%2 else 6.48
                        corner(side*(width-bw)/2,bw,h-1.68,slit=(j==2 or (j==1 and side==-1)))
                    if south and j==1:
                        sign_vertical('雷军科技楼',(width-5.71)*.5,-1.345,h-8.37,2.957,2.32,'ebbd60')
        box(0,0,h-.074,w+5.74,d+5.91,.68,eave)
        box(0,0,h+.31,w+5.84,d+6.07,.146,'879395')
        box(0,0,h+.432,w+.12,d+.18,.133,'bec0b7')
        parapet(0,0,w,d,h+.46,'94a09f',.41)
        # Service cores and screened roof plant.
        box(-w*.165,1,h+1.05,w*.41,d*.47,1.13,'b7bdb9')
        for s in (-1,1):roof_plant(w*.156,d*.24*s,h+.52,4)
        for s in (-1,1):
            box(-w*.165,s*d*.201+1,h+1.75,w*.4,.57,.26,'7c8e8b')
        for k in range(8):
            tile(-w*.165,(k-3.5)*d*.043+1,h+1.653,w*.36,d*.038,'879ca0')


def high_wings():
    group('雷军科技楼 · 南座与金字')
    tower(.68,-47.32,55.04,36.21,36.34,7,south=True)
    group('雷军科技楼 · 北座及西侧连楼')
    tower(1.96,57.1,52.55,20.7,40.44,8)
    # Continuously glazed upper storey on the west block. The tallest point
    # is based on the mapped 50 m envelope, not a second full-height podium.
    with frame(-27.16,7.36):
        envelope(0,0,16.88,73.16,47.9,'d2d6d3','a7b0ae')
        for s in (-1,1):
            with frame(8.44*s,0,s*pi/2):
                ribbon(73.16,47.9,28,8)
                for k in (-1,1):corner(k*32.42,7.2,45.27,slit=True)
            with frame(0,s*36.58,pi if s>0 else 0):ribbon(16.87,47.9,7,8)
        box(0,0,47.89,20.22,76.49,.84,eave)
        box(0,0,48.38,20.41,76.6,.164,'91a2a2')
        box(0,0,48.64,16.1,72.37,.52,'b8bbb0')
        for i in range(4):roof_plant(0,-26.5+i*16.8,48.91)
    group('雷军科技楼 · 东座与内院')
    envelope(20.19,27.21,15.93,38.71,30.92,white,'bbbcb6')
    for s in (-1,1):
        with frame(20.19+7.96*s,27.21,s*pi/2):
            ribbon(38.68,31.12,14,6,fine=True)
            for a in (-1,1):corner(a*16.7,5.28,28.13,slit=True)
    with frame(20.19,7.84):ribbon(15.93,31.12,6,6,fine=True)
    box(20.19,27.2,31.26,20.01,41.63,.76,eave)
    box(20.19,27.2,31.67,20.08,41.74,.12,'a4aeab')
    parapet(20.19,27.21,16.11,38.61,31.79,'929d9b',.37)
    roof_plant(20.2,25.15,31.74)
    for x,y,w,d,h in [(-.83,35.61,32.1,22.54,17.02),(-16.53,.2,4.3,48.85,14.73),
                      (-1.06,-26.61,31.4,5.31,14.73),(17.05,4.69,9.74,6.54,14.78)]:
        envelope(x,y,w,d,h,'c5c9c6','acb6b0')
        parapet(x,y,w,d,h)
        for s in (-1,1):
            width=max(w,d)
            with frame(x,y,(pi if s>0 else 0) if w>d else pi/2*s):
                glass(0,-min(w,d)/2-.077,.5,width-.22,h-1.42,round(width/1.41),5,deep=True,bar=.103)
    box(-.93,-.21,.011,26.73,48.69,.113,'a0a966')
    for s in (-1,1):
        tile(-1.08+s*10,0,.097,3.34,48.63,'d6cbb4')
        tile(-1.08,s*18.84,.105,26.51,3.2,'d6cbb4')
        for y in (-12,2,13):topiary(-1.18+s*5.91,y,.101,1.85)


def polyhedron(x,y,z,r=.76):
    # Twenty triangular panels meeting at the two poles of a faceted lamp.
    with placement(x,y,z):
        def v(j,k):
            a=(j+k*.5)*tau/5
            return .894*r*cos(a),.894*r*sin(a),(.447 if k else -.447)*r
        for i in range(5):
            a,b,c,d=v(i,0),v(i+1,0),v(i,1),v(i-1,1)
            for p in ([a,b,c],[d,a,c],[c,v(i+1,1),(0,0,r)],[(0,0,-r),b,a]):
                face(p,'dae2e0')
            for p,q in ((a,b),(a,c),(a,d),(c,d),(a,(0,0,-r)),(c,(0,0,r))):beam(p,q,.027,'8b9997')
            beam(a,(v(i+1,0)[0],v(i+1,0)[1],-1.94*r),.041,'798888')

def book():
    """Splayed stone pages with a binding, separate page edges and raised relief."""
    group('雷军科技楼 · 书形雕塑')
    stone='998576'
    with material('Granite'):
        box(0,0,.48,1.12,.82,.97,'71665c')
        box(0,0,.94,1.97,1.21,.232,'7d7065')
        box(0,.05,2.015,.19,.31,2.06,'716254')
        for s in (-1,1):
            def page(t,v,off=0):
                return s*1.27*t,-.49*t-.128*sin(pi*t)+off,1.01+.17*t+1.94*v+.065*sin(pi*t)
            for k in range(12):
                l,r=k/12,(k+1)/12
                def side(points,c=stone):face(points if s>0 else points[::-1],c)
                side([page(l,0),page(r,0),page(r,1),page(l,1)])
                side([page(l,1,.364),page(r,1,.364),page(r,0,.364),page(l,0,.364)],'7c6f63')
                side([page(l,1),page(r,1),page(r,1,.364),page(l,1,.364)],'a99280')
                side([page(l,0,.364),page(r,0,.364),page(r,0),page(l,0)],'6e6158')
                beam(page(l,1,.358),page(r,1,.358),.064,'8c7665')
            for j in range(11):
                beam(page(1,0,.033*j),page(1,1,.033*j),.039,'ac9988' if j%3 else '837365')
            # Text is suggested in relief; unseen inscriptions are not transcribed.
            marks=Random(1871+s)
            for row in range(15):
                n=marks.randint(8,12)
                for i in range(n):
                    t=(i+1)/(n+1)
                    v=.035+.064*row
                    if row in (3,4,5,9,10,11) and .153<t<.846:continue
                    # Broken strokes at different depths, following the curvature of the stone.
                    for _ in range(marks.randint(5,8)):
                        a,b=marks.randint(-2,1),marks.randint(0,3)
                        c,d=marks.choice([(2,b),(a,4),(a+1,b+1),(a-1,b+2),(a+2,b-1)])
                        depth=marks.uniform(-.022,-.009)
                        beam(page(t+.015*a,v+.011*b,depth),page(t+.015*c,v+.011*d,depth),
                             marks.uniform(.007,.013),marks.choice(['c3b09c','b5a38f','a7937f']))
            for v,text in zip((.313,.698),('世界','计算机') if s<0 else ('时代','发展')):
                for i,ch in enumerate(text):
                    t=.49+s*.188*(i-(len(text)-1)/2)
                    letter(ch,*page(t,v,-.042),.243,'cfbaa2',-s*.368)


def lecture_entrance():
    group('雷军科技楼 · 东门与百叶')
    envelope(0,7.95,29.36,15.89,14.54,shell,'b6bfbb')
    parapet(0,7.95,29.36,15.87,14.52,white,.34)
    glass(0,-.124,.26,29.2,12.71,21,7,bar=.086,rim='34464e',deep=True,colors=frit)
    glass(0,-.298,.29,28.96,3.38,21,2,rim='3d5056',bar=.066,colors=('88a19e','95acac','9daeb0'))
    box(0,-.25,13.89,29.4,.643,2.06,white)
    joints(0,-.59,12.89,29.36,2.04,22,1,'a0aaa6',.042)
    with material('Metalwork'):
        for j in range(13):
            box(0,-.633,7.7+j*.424,29.3,.436,.137,'c4d1cf')
        for u in (-13.38,13.38):
            glass(u,-.49,.16,2.65,6.47,2,3,bar=.124,rim='3a5059')
            for a in (-1,1):box(u+a*.15,-.741,1.54,.058,.09,1.07,'bbc2c1')
        for i,u in enumerate((-10.32,-3.44,3.44,10.32)):
            box(u,-.534,6.55,1.26,1.36,13.36,'e9ebe4')
            joints(u,-1.228,.18,1.25,13.03,1,7,'abb4ae',.036)
            box(u,-.65,13.24,1.41,1.36,.183,'d9dfdb')
            if i<3:
                body=['武汉大学机器人学院','武汉大学数学与统计学院','武汉数学与智能研究院'][i]
                box(u,-1.248,4.19,.753,.111,5.31,'faf9ed')
                sign_vertical(body,u,-1.34,6.15,4.09/(len(body)-1),.414,'353332')
        for u in (-10.32,10.32):polyhedron(u,-.66,14.627,.785)
        # Suspended gridded glass soffit with independent perimeter channels.
        with material('Glazing'):
            for u in positions(26.36,22):
                for y in (-1.49,-3.03):box(u,y,9.16,1.154,1.45,.083,'b8d9d7')
        for i in range(23):
            box(-13.18+i*26.36/22,-2.19,9.16,.074,3.24,.19,'718588')
        for y in (-.763,-2.245,-3.758):box(0,y,9.15,26.52,.105,.184,'697e81')
        box(0,-3.9,9.49,26.88,.394,.63,'e2e6e1')
        box(0,-3.904,9.87,27.14,.52,.16,'9aa9aa')
        for x in positions(26.36,14):rect(x,-4.107,9.197,.031,.56,'9fa9a7')
        for x in positions(26.36,7):
            beam((x,-3.76,9.61),(x,-.61,11.56),.048,'829390')
    for u,ch in zip(positions(18.85,18),'MATHEMATICS WISDOM'):
        if ch==' ':continue
        color='437596' if ch in 'A' and u<-6 else 'be6947' if ch=='S' else 'a9b0b1'
        letter(ch,u,-.754,14.48,1.51,color)
    group('雷军科技楼 · 前庭')
    paving(0,-4.11,.196,29.94,9.18,pitch=1.52,offset=True,
           colors=['b0b7b3','acb4b2','b6bdb7','bdc2bb'])
    for i in range(9):bicycle(-13+i*.798,-3.88,.202,1.76+rand.uniform(-.12,.12))
    for i in range(6):bicycle(11.93-i*.74,-3.41,.202,1.22)
    with frame(0,-13.44):
        rim=[(-7.42,-.82),(-3.32,-3.82),(-1.55,-4.41),(1.55,-4.41),
             (3.32,-3.82),(7.42,-.82),(7.42,1.45),(5.8,2.42),(-5.8,2.42),(-7.42,1.45)]
        prism(rim,.08,.354,'aca79c','758051')
        line(rim,.365,.2,'ccc8bd',True)
        with material('Foliage'):
            for i in range(3):
                w=1-.222*i
                line([(x*w,y*w) for x,y in rim],.419,.57,'7a9049',True)
                for a,b in zip(rim,rim[1:]+rim[:1]):
                    n=max(2,int(hypot(b[0]-a[0],b[1]-a[1])*w*2.38))
                    for j in range(n):
                        x,y=(.92*w*(a[k]+(b[k]-a[k])*j/n) for k in (0,1))
                        h=rand.uniform(.241,.313)
                        oval(x,y,.59+.061*i,.39,.45,h,
                             rand.choice(['5d813a','698943','749745','809a4d']),8,5)
                        # Rounded hedge tops with individual leaf sprays.
                        leaf=Random(7877+i*434+j+round(x*91))
                        for k in range(14):
                            u,v=leaf.uniform(0,tau),leaf.uniform(.1,1.73)
                            a1=x+cos(u)*sin(v)*.367
                            b1=y+sin(u)*sin(v)*.421
                            z=.619+.061*i+cos(v)*h
                            size=leaf.uniform(.041,.085)
                            q=[(a2,b2,z+leaf.uniform(-.032,.032)) for a2,b2 in ring(a1,b1,size,4,off=u)]
                            shape(q+[(a1,b1,z+.047),(a1,b1,z-.028)],
                                  [(m,(m+1)%4,4) for m in range(4)]+[((m+1)%4,m,5) for m in range(4)],
                                  leaf.choice(['81a447','658632','708c3e','9ba958','889e39']))
        book()
    group('雷军科技楼 · 东门步道')
    box(0,-16.1,-.103,33.6,16.28,.422,'838781')
    for s in (-1,1):
        for j in (7.84,10.63,13.47):
            cyl(j*s,-7.59,.261,.345,.13,'959992',10)
            oval(j*s,-7.59,.658,.358,.358,.363,'aaa9a4',12,7)
        for j in range(3):topiary(16.62*s,-2.66-2.73*j,.086,.884)
        for i in range(4):student(s*rand.uniform(6.16,11.35),rand.uniform(-6.84,-4.91),.208,rand.uniform(0,tau))
        hedge(s*12.66,-19.13,.115,4.81,1.49,.679)
        streetlight(s*13.49,-21.72,.092,5,-s)
    for u in (9.68,10.62):student(u,-16.59,.118,1.68)

def zhenhua():
    group('振华楼 · 玻璃门厅')
    w,d=40.22,43.12
    envelope(0,0,w,d,24.11,'c3c0b7','9a9e97')
    with frame(0,-21.56):
        for s in (-1,1):
            box(13.37*s,-.27,2.46,13.54,1.7,5.01,'b7b4ac')
            glass(13.39*s,-1.186,.83,12.97,3.25,7,2)
        box(0,-1,.48,40.8,4.02,1.22,'898278')
        glass(0,-.11,1.14,13.64,3.61,8,2,deep=True,bar=.111)
        box(0,-.483,3.85,14.18,.812,.23,'999a93')
        for a in (-5.12,-2.52,2.52,5.12):
            box(a,-.46,2.76,.72,.83,3.44,'b7b2a6')
        box(2.52,-.928,2.89,.547,.08,2.67,'c79968')
        sign_vertical('振华楼',2.52,-.994,3.62,.459,.367,'543525')
        steps(0,-5.46,.145,22.47,2.44,.956,6,rails=False)
        group('振华楼 · 竖肋与遮阳板')
        for k in (0,1,2,3):
            width,height=(w,d) if k%2==0 else (d,w)
            with frame(0,d/2,k*pi/2):
                with frame(0,-height/2):
                    if k:
                        glass(0,-.067,.91,width-.49,3.42,round(width/2),2)
                        box(0,-.275,2.15,width,.72,.41,'a4a19a')
                    for s in (-1,1):
                        u=(width/2+6.78)*.5*s
                        span=width/2-6.78
                        glass(u,-.081,5.09,span,18.81,round(span/1.4),5,bar=.105)
                        for x in positions(span,9):
                            box(x+u,-.478,14.63,.402,1.079,19.74,'ede9df')
                            box(x+u,-.546,2.93,.413,.943,3.94,'c4c0b8')
                        for j in range(4):box(u,-.356,4.96+j*4.81,span,.74,.318,'dbd5ca')
                        for v in (-1,1):
                            box(u+v*(span/2-.18),-.391,14.42,.381,1.01,19.91,'d9d5ca')
                    glass(0,-.148,4.7,13.52,19.59,7,9,deep=True,rim=navy,bar=.113,colors=frit)
                    box(0,-.544,4.69,13.84,1.2,.623,'afa99c')
                    for j in range(36):box(0,-.513,5.13+j*.532,13.21,.414,.133,'344650')
                    for x in (-6.59,6.59):
                        box(x,-.68,14.56,.56,.751,19.67,'586064')
                        for j in range(49):box(x,-1.078,5.01+j*.39,.6,.154,.093,'98a1a0')
        for j,ch in enumerate('振华楼'):letter(ch,(j-1)*2.84,-.93,10.67,1.65,'c54450')
    group('振华楼 · 绿瓦与采光顶')
    with material('Tile'):
        box(0,0,24.36,w+2.13,d+2.13,.58,'d4d2c7')
        box(0,0,24.92,w+2.4,d+2.4,.61,'326861')
        box(0,0,25.31,w+2.82,d+2.82,.245,'59918a')
        glass_color='325d62'
        for k in range(4):
            width,depth=(w,d) if k%2==0 else (d,w)
            with frame(0,0,k*pi/2):
                def q(i,t):return (i*(width+2.67-t*11.4),-depth/2-1.32+t*5.7,25.42+2.96*t)
                face([q(-.5,0),q(.5,0),q(.5,1),q(-.5,1)],'2c6863')
                for j in range(92):
                    f=(j/92)-.5
                    beam(q(f,0),q(f,1),.095,'48847c')
                for j in range(10):
                    l,r=-.296+.059*j,-.239+.059*j
                    for a in (.185,.552):
                        face([(x,y,z+.131) for x,y,z in (q(l,a),q(r,a),q(r,a+.348),q(l,a+.348))],glass_color)
                beam(q(.5,0),q(.5,1),.28,'55938b')
                beam(q(-.5,1),q(.5,1),.34,'558c86')
        box(0,0,28.23,w-8.71,d-8.71,.32,'989a92')
        box(0,0,28.66,15.26,14.38,.68,'b4b8b2')
        for u in positions(14.4,9):tile(u,0,29.062,1.53,13.59,'688588')
        for x in (-11.17,11.17):roof_plant(x,-8,28.43,2)
    group('振华楼 · 石板广场')
    paving(-2.38,-42.01,.138,49.67,39.1,pitch=1.83,offset=True,
           colors=['bca88d','b6a995','bdb09e','b3a18b','bfb29e','cbb9a0'])
    for u in (-16.28,0,16.28):tile(u,-42,.155,.56,38.99,'85796d')
    for v in (-30.93,-58.31):tile(-2.38,v,.154,49.64,.57,'827464')
    for s in (-1,1):
        for v in (-35.74,-50.88):
            hedge(18.11*s,v,.143,2.28,10.12)
        for j in range(5):student(s*rand.uniform(2,15),rand.uniform(-51,-29),.148,rand.uniform(0,tau))
    for i in range(8):
        cyl(-24.07,-28.68-3.75*i,.217,.366,.162,slate,10)
        oval(-24.07,-28.68-3.75*i,.602,.324,.326,.329,'a7a298',9,6)


def build():
    with placement(*L.lei):
        with material('Cladding'):
            high_wings()
            with frame(28.24,-13.25,pi/2):lecture_entrance()
        group('雷军科技楼 · 林荫道')
        with frame(56.66,-14,.094):
            box(33.42,0,-.011,77.2,6.74,.204,'777b7b')
            for s in (-1,1):
                box(33.42,3.45*s,.075,77.23,.276,.262,'bfbeb4')
                box(32.42,4.97*s,.073,75.34,2.84,.115,'b2aa9b')
                for j in range(6):streetlight(j*12+3,5.37*s,.133,6.17,-.45)
                for j in range(5):student(2+rand.uniform(1.8,68.2),4.69*s,.146,pi/2*s)
    with placement(*L.zhenhua):
        with material('Cladding'):zhenhua()
