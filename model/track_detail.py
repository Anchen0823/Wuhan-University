"""Zhuyuan field fittings, curved bleachers and tension roof. Metres.
The palette follows both snow-free and winter views. Sector boundaries,
radii, hardware dimensions and seat spacing are visual approximations.
"""
from math import cos, sin, tau, hypot, sqrt, ceil, pi, atan2
from geom import frame, group, material, box, beam, shape, prism, cyl, poly, ring
from modern import positions, steps, rail

steel='d6dbdc'
dark='303a40'
aqua='80c3d8'
sand='ead296'
concrete='919b9e'

def tube(p,q,r,col,n=7):
    """Cylinder with an orthonormal ring perpendicular to its chord."""
    x,y,z=(b-a for a,b in zip(p,q))
    d=hypot(x,y); length=hypot(d,z)
    if length<.0001:return
    u=(-y/d,x/d,0) if d>.00001 else (1,0,0)
    v=((-z*u[1])/length,z*u[0]/length,(x*u[1]-y*u[0])/length)
    verts=[tuple(end[k]+r*(cos(tau*i/n)*u[k]+sin(tau*i/n)*v[k]) for k in range(3))
           for end in (p,q) for i in range(n)]
    faces=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    shape(verts,faces+[list(reversed(range(n))),list(range(n,2*n))],col)

def high_bars():
    group('竹园操场 · 南侧横梯')
    navy='273957'
    with material('Metalwork'):
        for j in range(6):
            x=-2.04+j*1.47
            for y in (-89,-87.95):
                box(x,y,1.487,.082,.082,2.629,navy)
                box(x,y,.223,.183,.16,.101,'2c3643')
                box(x,y,2.804,.127,.149,.092,'1c2c48')
            for z in (.35,1.42,2.716):
                box(x,-88.476,z,.083,1.154,.089,navy)
            if j==5:continue
            for y in (-89,-87.95):
                for i in range(11):
                    h=.318+i*.24
                    tube((x,y,h),(x+1.47,y,h),.025,'dab25b',8)
                tube((x,y,2.81),(x+1.47,y,2.81),.034,'d8b061',8)

def net():
    # One continuous top, swept rear plane and taut side nets.
    for i in range(45):
        x=i*7.30/44-3.65
        dip=.079*(1-(x/3.66)**2)
        beam((x,.046,2.604),(x,1.12,2.48-dip),.012,'f4f2e5')
        beam((x,1.12,2.48-dip),(x,1.98,.21),.012,'e6e3d7')
    for j in range(21):
        back=j>=7
        s=(j-7)/14 if back else j/7
        y=1.12+.86*s if back else 1.12*s
        z=2.48-2.27*s if back else 2.604-.124*s
        sag=.079*((1-s) if back else s)
        def chord(i):
            return 3.66*i/3,y,z-sag*(1-(i/3)**2)
        for i in range(-3,3):beam(chord(i),chord(i+1),.012,'eceadf')
        if back:
            for side in (-3.66,3.66):
                beam((side,0,z),(side,y,z),.011,'edeae1')
    for side in (-3.66,3.66):
        for j in range(1,12):
            y=j*.165
            z=2.604-.124*y/1.12 if y<1.12 else 2.48-2.27*(y-1.12)/.86
            beam((side,y,.21),(side,y,z),.011,'edeae1')

def volleyball_net():
    # Steel shoes, winding drum, guy cables, parabolic selvedge and mesh.
    with material('Metalwork'):
        for s in (-1,1):
            y=s*5.086
            cyl(0,y,1.437,.046,2.557,'233654',12)
            cyl(0,y,2.726,.052,.031,'5c6882',12)
            cyl(0,y,.184,.11,.025,'535759',12)
            cyl(0,y,.262,.066,.15,'31425c',12)
            cyl(0,y,1.75,.056,.093,'233248',10)
            for i in range(4):
                u=tau*i/4
                cyl(.086*cos(u),y+.086*sin(u),.203,.012,.014,'94938b',6)
            for h in [1.652,2.683]:
                beam((0,s*4.785,h-.01),(0,y,h),.013,'444343')
                box(0,y+.025*s,h,.097,.094,.032,'495465')
            if s==1:
                tube((-.075,y,1.753),(.079,y,1.753),.052,'454d52',10)
                beam((.089,y,1.75),(.089,y+.012,1.62),.014,'c7c3b7')
                tube((.083,y+.012,1.62),(.155,y+.012,1.62),.014,'353732')
        def cable(u,v):
            y=u*4.787
            return (.056*sin(pi*v)*cos(pi*u/2),y,
                    1.659+v-.083*(1-u*u)-.055*(1-v)*(1-u*u))
        for i in range(-48,49):
            w=.029 if abs(i)==48 else .005
            for j in range(2):
                beam(cable(i/48,j/2),cable(i/48,(j+1)/2),w,'232932')
        for i in range(11):
            for j in range(-10,10):
                a,b=cable(j/10,i/10),cable((j+1)/10,i/10)
                beam(a,b,.005 if i not in [0,10] else .014,'232728')
                if i==10 or i==0:
                    h=.047 if i else .027
                    for offset in [-.21,.21]:
                        def rim(p):return p[0],p[1],p[2]+offset*h
                        beam(rim(a),rim(b),h*.68,'373536')
        for y in (-4.508,4.508):
            box(0,y,2.111,.012,.036,.985,'a9aba7')


def hoop():
    # Height includes the rubber base. Drop net alternates loops with
    # constricted knots. Indicate the tension springs under the board.
    with material('Metalwork'):
        box(0,1.258,3.18,.206,.109,.119,'973c2d')
        for s in (-1,1):
            tube((.074*s,1.264,3.123),(.123*s,1.44,3.212),.016,'a6462e')
            tube((.071*s,1.303,3.222),(.071*s,1.434,3.222),.018,'cb603b')
        def knot(i,j):
            a=(i+.5*(j%2))*pi/6
            r=[.231,.189,.156,.128,.123][j]
            return (r*cos(a),1.628+r*sin(a),3.223-.104*j-.011*cos(2*a)*j/4)
        rim=ring(0,1.628,.231,36)
        for p,q in zip(rim,rim[1:]+rim[:1]):
            tube((*p,3.223),(*q,3.223),.012,'cc5327')
        for i in range(12):
            for j in range(4):
                for k in [0,1 if j%2 else -1]:
                    beam(knot(i,j),knot(i+k,j+1),.0072,'efeee2')
            beam(knot(i,4),knot(i+1,4),.008,'edeae1')


def membrane():
    group('竹园操场 · 张拉膜与钢桁架')
    n=32
    span=9.96
    # Raised rings sit on the centres of four saddle bays. The seam shared
    # by adjacent bays has the same elevation along the entire valley.
    def skin(u,v):
        r=sqrt(u*u+v*v-.60*u*u*v*v+.002)
        z=7.22+.635*(1-u*u)+.427*(1-v*v)+3.24*max(0,1-r)**2.05
        return (u*span/2,v*(6.72-.51*(1-u*u)),z)
    def lower(p,side):
        x,y,z=p
        return x,y-.22*side,z-.81+.20*(x/5)**2
    for mid in positions(span*4,4):
        with frame(mid,0):
            with material('Fabric'):
                vs=[skin(i*2/n-1,j*2/n-1) for j in range(n+1) for i in range(n+1)]
                fs=[(a,a+1,a+n+2,a+n+1) for j in range(n) for a in range(j*(n+1),j*(n+1)+n)]
                shape(vs,fs,'fffef9')
                shape([(x,y,z-.035) for x,y,z in vs],[p[::-1] for p in fs],'e3e7e7')
            with material('Metalwork'):
                # Mast, tension ring and stay ends.
                cyl(0,0,9.692,.104,4.95,'ced5d6',16)
                for h,r,d,c in [(11.417,.376,.107,'e9e9e5'),(11.52,.238,.23,steel),
                                (11.669,.178,.084,'a8adaf'),(12.144,.124,.074,'e9e9df')]:
                    cyl(0,0,h,r,d,c,16)
                for s in (-1,1):
                    for t in (-1,1):
                        p=(s*4.95,t*3.54,7.41)
                        tube(p,(0,0,10.92),.039,steel)
                        tube(p,(s*4.33,t*3.096,7.85),.074,'a2aaae')
                        # Narrow welded strip at each principal diagonal.
                        pts=[skin(s*j/16,t*j/16) for j in range(1,17)]
                        for a,b in zip(pts,pts[1:]):
                            beam(a,b,.025,'eeeae0')
                    # Twin curved eave pipes and an open triangular truss.
                    points=[skin(i*2/n-1,s) for i in range(n+1)]
                    for i,(a,b) in enumerate(zip(points,points[1:])):
                        l,r=lower(a,s),lower(b,s)
                        tube(a,b,.081,'faf9ef',8)
                        tube(l,r,.059,steel)
                        tube((a[0],a[1]-.46*s,a[2]-.104),
                             (b[0],b[1]-.46*s,b[2]-.104),.044,steel)
                        if i%2==0:
                            p=points[i+2]
                            tube(a if i%4==0 else l,lower(p,s) if i%4==0 else p,.039,steel)
                            tube(l,(a[0],a[1]-.46*s,a[2]-.104),.033,'bdc8cb')
                    for u in [-.72,0,.72]:
                        p=skin(u,s)
                        tube((u*span/2,s*3.53,7.38),lower(p,s),.062,steel)
                for y in (-3.54,3.54):
                    tube((-span/2,y,7.36),(span/2,y,7.36),.092,steel)
                    tube((0,y,7.36),(0,0,9.16),.081,steel)
                    for i in [-1,1]:tube((i*4.95,y,7.36),(0,0,7.23),.043,steel)
                tube((0,-3.54,7.36),(0,3.54,7.36),.092,steel)
    with material('Metalwork'):
        for x in [span*j for j in (-2,-1,0,1,2)]:
            for y in (-3.54,3.54):
                cyl(x,y,4.446,.175,5.97,steel,14)
                for h,r in [(1.725,.293),(1.846,.236),(5.369,.212),(7.221,.264)]:
                    cyl(x,y,h,r,.121,'b4bfc2',12)
                for s in (-1,1):
                    tube((x,y,5.23),(x,y+s*3.12,7.16),.079,steel)
                    if abs(x+s*2.6)<20:tube((x,y,5.42),(x+s*2.6,y,7.32),.087,steel)
                    for t in (-1,1):
                        cyl(x+s*.188,y+t*.148,1.811,.026,.054,'87919a',6)
            tube((x,-6.72,7.17),(x,6.72,7.17),.097,steel)
            for j in range(16):
                a=-6.68+j*.835
                tube((x,a,7.135),(x,a+.835,7.135),.062,steel)
                tube((x,a,7.135-.474*(j%2)),(x,a+.835,7.135-.474*((j+1)%2)),.039,steel)
            tube((x,-6.68,6.66),(x,6.68,6.66),.064,steel)

def grille(path,z):
    # Double handrail and shoe plates seen from inside the south bend.
    with material('Metalwork'):
        for i,(x,y) in enumerate(path):
            box(x,y,z+.479,.072,.072,.975,dark)
            box(x,y,z+.054,.142,.142,.088,'41494a')
            box(x,y,z+.977,.104,.104,.058,'475052')
            if i==0:continue
            a,b=path[i-1]
            for h,w in ((.134,.038),(.785,.041),(.952,.048)):
                beam((a,b,z+h),(x,y,z+h),w,dark)
            bars=round(hypot(x-a,y-b)/.152)
            for j in range(1,bars):
                u=j/bars
                box(a+(x-a)*u,b+(y-b)*u,z+.459,.026,.026,.652,dark)

def end_terraces():
    # Bow the edge towards the field on both flanks. Aisles have two
    # actual half-risers per seat row instead of an intersecting stair.
    for side in (-1,1):
        group('竹园操场 · '+('北弧形看台' if side>0 else '南弧形看台'))
        def point(x,d):return x,side*(91.42-.00431*x*x+d)
        def panel(l,r,a,b,z,h,c,top):
            prism([point(l,a),point(r,a),point(r,b),point(l,b)],z,h,c,top)
        for l,r,shade in [(-48.35,-33.45,sand),(-30.95,-1.27,concrete),
                           (1.27,30.95,aqua),(33.45,48.35,sand)]:
            n=ceil((r-l)/1.64)
            edge=[l+(r-l)*j/n for j in range(n+1)]
            with material('Terrace'):
                for a,b in zip(edge,edge[1:]):
                    for j in range(7):
                        h=.165+.333*(j+1)
                        color=shade if side>0 else 'd5cdc0'
                        panel(a,b,j*.761,(j+1)*.761,-.14,h,color,color)
                        panel(a+.008,b-.008,j*.761-.013,j*.761+.054,h-.048,h+.005,
                              'c6bca9' if side<0 else color,'e6dfd1' if side<0 else color)
                        panel(a,a+.016,j*.761+.055,(j+1)*.761,h,h+.003,'827e72','908b82')
            grille([point(t,-.081) for t in edge],.184)
            railpath=[point(t,5.276) for t in edge]
            for a,b in zip(railpath,railpath[1:]):rail(*a,2.496,*b,2.496,h=.98,c=dark)
        with material('Tread'):
            # Bridge the half-metre gap between the painted playing surface
            # and the crown of the bend. Follow the rake at both sides.
            for k in range(-7,7):
                panel(k,(k+1),-.798,.006,-.086,.164,'a8a69d','bcb7ac')
            for x in (-32.2,0,32.2):
                for j in range(14):
                    h=.165+.1665*(j+1)
                    w=1.27 if x==0 else 1.25
                    panel(x-w,x+w,j*.3805,(j+1)*.3805,-.14,h,'aaa69e','ccc5b8')
                    panel(x-w,x+w,j*.3805,j*.3805+.048,h,h+.006,'e1d9c3','e1d9c3')

def side_terraces():
    group('竹园操场 · 东西看台')
    for s in (-1,1):
        if s<0:
            sectors=[(-83.32,-51,aqua),(-48,3.21,'8cafbf'),(7.49,48,aqua),(51,83.32,concrete)]
        else:
            sectors=[(-83.32,-58,'8eadba'),(-55,-24,concrete),(24,40.2,concrete),
                     (40.2,61.4,aqua),(64.4,83.32,sand)]
        for a,b,c in sectors:
            with material('Terrace'):
                for j in range(6):
                    h=.173+.319*(j+1)
                    x=(48.7+j*.77)*s
                    box(x,(a+b)/2,h*.5,.77,b-a,h,c)
                    box(x-.36*s,(a+b)/2,h-.016,.084,b-a-.003,.049,c)
                    for y in positions(b-a,max(1,round((b-a)/3.1))):
                        box(x,y+(a+b)*.5,h+.002,.728,.022,.006,'788686')
            rail(48.253*s,a,.176,48.253*s,b,.176,h=.941,c=dark,bars=10)
            rail(52.77*s,a,2.087,52.77*s,b,2.087,c=dark)
        for y in ((-49.5,49.5) if s<0 else (-56.5,62.9)):
            with frame(48.305*s,y,-s*pi/2):
                steps(0,0,.173,2.84,4.618,1.911,12,cheek=.078,rails=True)
    # Leave the entrance opposite Xinghu Road open where the walk reaches
    # the track. Connect the end of the asphalt to the rubber apron.
    with material('Paving'):
        box(-56.829,5.376,.015,8.483,4.18,.291,'989a91')
        for x in positions(8.42,9):box(x-56.829,5.376,.163,.014,4.158,.008,'726f68')
        for s in (-1,1):
            box(-53.12,5.36+s*2.38,.968,.685,.588,1.978,'acaba4')
            box(-53.12,5.36+s*2.38,1.968,.792,.741,.115,'d8d2c2')
