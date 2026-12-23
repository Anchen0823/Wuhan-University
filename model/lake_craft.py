"""Xinghu stonework and timber details, relative to the existing bridge datum.

The stone openings and exposed joints are modelled in the round. Joint
spacing, stone sizes and underside construction are visual approximations.
"""
from math import pi,cos,sin,tau,hypot,atan2
from random import Random
from geom import box,beam,prism,frame,material,ring,shape,poly,placement,cyl

def moulding(x,y,z,levels,colour,cut=.016):
    """Chamfered square stone section with changing horizontal reveals."""
    points=[];faces=[]
    for h,r in levels:
        w=r-min(cut,.36*r)
        points.extend((x+a,y+b,z+h) for a,b in [
            (-w,-r),(w,-r),(r,-w),(r,w),(w,r),(-w,r),(-r,w),(-r,-w)])
    for i in range(len(levels)-1):
        for j in range(8):
            a=8*i+j;b=8*i+(j+1)%8
            faces.append((a,b,b+8,a+8))
    n=len(points)
    shape(points,faces+[tuple(range(7,-1,-1)),tuple(range(n-8,n))],colour)

def column(x,y,z,angle):
    with frame(x,y,angle):
        moulding(0,0,z,[(.03,.114),(.127,.114),(.158,.102)],'aaa89f')
        moulding(0,0,z,[(.143,.1),(.918,.1)],'cbc9c2',.012)
        moulding(0,0,z,[(.893,.109),(.921,.112),(.957,.086),(1.004,.045),(1.016,.02)],'d3d1c9',.012)
        # Narrow incised band around a stepped stone cap.
        box(0,0,z+.883,.207,.207,.012,'979589')

def panel(w,z):
    """Matching pair of recessed rectangular apertures with filleted corners."""
    def outline(cx,hw,hh,r):
        points=[]
        for k,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
            for j in range(3):
                a=k*pi/2+j*pi/4
                points.append((cx+sx*(hw-r)+r*cos(a),z+.385+sy*(hh-r)+r*sin(a)))
        return points
    for side in [-1,1]:
        r=w*.25
        if r<.128:continue
        x=side*r
        outer=outline(x,r,.227,.016)
        opening=outline(x,r-.07,.145,.058)
        inner=outline(x,r-.092,.122,.039)
        loops=[(outer,-.067),(opening,-.067),(inner,-.047),(inner,.047),(opening,.067),(outer,.067)]
        points=[(u,y,h) for loop,y in loops for u,h in loop]
        faces=[];colours=[]
        for k,c in enumerate(['c9c8bf','dad7ce','99978f','d1cec2','cbc9c0','adaca5']):
            for j in range(12):
                a=k*12+j;b=k*12+(j+1)%12
                faces.append((a,b,(b+12)%72,(a+12)%72))
                colours.append(c)
        shape(points,faces,colours)
    moulding(0,0,z,[(.6,.074),(.635,.07),(.652,.053),(.779,.053)],'bdbbb3',.009)

def handrail(w,z):
    # Rounded outside arris catches narrow highlights in raking light.
    section=[(-.071,.766),(.071,.766),(.083,.782),(.083,.843),(.068,.86),(.036,.868),
             (-.036,.868),(-.068,.86),(-.083,.843),(-.083,.782)]
    points=[(x,y,z+h) for x in [-.5*w,.5*w] for y,h in section]
    n=len(section)
    shape(points,[(k,(k+1)%n,(k+1)%n+n,k+n) for k in range(n)],'d4d2ca')
    box(0,0,z+.137,w,.157,.092,'b4b1a8')
    box(0,0,z+.598,w,.146,.06,'d3d0c8')
    box(0,0,z+.637,w,.127,.021,'c5c3bb')

def fascia(path,deck):
    with material('Granite'):
        for p,q in zip(path,path[1:]):
            length=hypot(q[0]-p[0],q[1]-p[1])
            if length<.01:continue
            with frame(*p,atan2(q[1]-p[1],q[0]-p[0])):
                count=max(1,round(length/1.315))
                for i in range(count):
                    box(length*(i+.5)/count,0,deck-.086,length/count-.015,.033,.089,'b1aea2')
                box(length/2,0,deck-.025,length,.059,.057,'d1cbbf')
                box(length/2,0,deck-.144,length,.048,.02,'6c675a')
                box(length/2,0,deck-.219,length,.046,.017,'847e70')

def medallion(x,y,z,a):
    # Continue the hexagonal paving into the two bridge landings.
    with placement(x,y,z,a),material('Deck'):
        for r,col in [(.49,'beb8a4'),(1.074,'c2bbad'),(1.464,'bab1a4')]:
            p=ring(0,0,r,6)
            for k in range(6):
                beam((*p[k-1],.001),(*p[k],.001),.012,'8b867c')
                if r==.49:
                    poly([p[k-1],p[k],(0,0)],.003,'b8b0a0' if k%2 else 'b2aa9b')
                if r==1.464:
                    beam((.33*p[k][0],.33*p[k][1],.002),(*p[k],.002),.013,'968f83')
                    cx,cy=p[k][0]*.932,p[k][1]*.932
                    with frame(cx,cy,k*pi/3):
                        poly([(-.142,0),(0,-.076),(.071,0),(0,.076)],.004,'9d978c')

def ceiling(cols,angle):
    with material('Timber'):
        # Projecting tenons and bearing blocks carry the polygonal purlins.
        for k,(x,y) in enumerate(cols):
            with frame(x,y,angle+k*tau/len(cols)):
                for j in [-1,1]:
                    box(.071,.184*j,2.841,.546,.094,.102,'442e23')
                    box(.238,.184*j,2.882,.15,.096,.052,'a27a46')
                    box(.28,.286*j,2.942,.255,.096,.107,'623620')
                    beam((-.012,.129*j,2.673),(.286,.39*j,2.943),.065,'78442d')
                box(.205,0,2.968,.757,.138,.082,'875033')
                box(.575,0,2.983,.075,.145,.088,'472a20')
        # Concentric ceiling rings. The underside is visible from the deck.
        for r,z,h,c in [(1.564,2.956,.087,'472d22'),(1.517,2.941,.032,'986831'),
                        (1.435,3.052,.097,'73422d'),(1.17,3.18,.081,'4e392d'),
                        (.825,3.393,.097,'77452c'),(.711,3.429,.032,'946839'),
                        (.44,3.674,.086,'4c3025'),(.215,3.845,.076,'9e6637')]:
            p=ring(0,0,r,6,off=angle)
            for k in range(6):beam((*p[k-1],z),(*p[k],z),h,c)
        for k in range(6):
            a=angle+(k+.5)*tau/6
            with frame(0,0,a):
                for s in [-1,1]:
                    beam((.26,s*.096,3.807),(1.379,s*.411,3.018),.061,'633a2b')
        cyl(0,0,3.848,.233,.132,'503126',18)
        cyl(0,0,3.769,.108,.074,'986841',18)

def underroof(pt,j,cols):
    """Rafter tails, fascia and half-round tile lips along a curved eave."""
    u=j/cols;v=(j+1)/cols
    with material('Timber'):
        beam(pt(1.004,u,-.107),pt(1.004,v,-.107),.049,'53291f')
        if j%2==0:
            beam(pt(.847,u,-.19),pt(1.022,u,-.181),.096,'703c2c')
            beam(pt(1.019,u,-.181),pt(1.027,u,-.181),.085,'99563a')
    with material('Tile'):
        pts=[];faces=[]
        for k in range(2):
            for i in range(9):
                a=pi*i/8
                pts.append(pt(.986+.031*k,(u+v)/2+.43*(v-u)*cos(a),-.031-.049*sin(a)))
        for i in range(8):
            f=(i,i+1,i+10,i+9)
            faces.extend([f,f[::-1]])
        shape(pts,faces,'713524')

def masonry(d,rand):
    """Mortared split-faced stone, warm runoff stains down to the tide line."""
    colours=['948970','7d786a','726858','857769','928377','6d6055','8b8679','645a4b']
    with material('Revetment'):
        for row in range(4):
            count=max(1,round(d/rand.uniform(.37,.59)))
            for j in range(count):
                u=d*(j+.5)/count
                z=-.237-row*.249
                w=d/count/2-.01
                h=.123
                if w<=.012:continue
                a=rand.uniform(.08,.31);b=rand.uniform(.1,.4)
                outline=[(-1,-.64),(-1+a,-1),(1-b,-1),(1,-.73),(1,.7),(1-a,1),(-1+b,1),(-1,.67)]
                edge=[(u+w*x,z+h*y+rand.uniform(-.033,.033)) for x,y in outline]
                pts=[];fs=[]
                for scale,y in [(1,.047),(1,-.021),(.87,-rand.uniform(.046,.075))]:
                    pts.extend((u+(x-u)*scale,y,z+(k-z)*scale) for x,k in edge)
                for k in range(2):
                    for m in range(8):
                        l=m+8*k;r=(m+1)%8+8*k
                        fs.append((l,r,r+8,l+8))
                shape(pts,fs+[tuple(range(16,24))],rand.choice(colours))

def reeds(p,water):
    """Small groups in shallow water, with gaps for the bridge and boats."""
    r=Random(8012)
    with material('Reeds'):
        for i,a in enumerate(p):
            b=p[i-1]
            d=hypot(b[0]-a[0],b[1]-a[1])
            if d<1 or (a[1]<-1138 and a[0]<-589) or r.random()>.67:continue
            with frame(*a,atan2(b[1]-a[1],b[0]-a[0])):
                for _ in range(min(47,round(d*6))):
                    x=r.uniform(0,d);y=-r.uniform(.49,1.09)
                    for j in range(r.randrange(3,6)):
                        h=r.uniform(.125,.423);ang=r.uniform(0,tau)
                        u=cos(ang)*r.uniform(.037,.181);v=sin(ang)*r.uniform(.037,.181)
                        w=r.uniform(.005,.016)
                        c=r.choice(['878249','787b47','ad9554','617440','a79758'])
                        pts=[(x-w,y,water-.02),(x+w,y,water-.02),
                             (x+u*.44+w,y+v*.41,water+h*.79),(x+u*.44-w,y+v*.41,water+h*.79),
                             (x+u,y+v,water+h)]
                        shape(pts,[(0,1,2,3),(3,2,1,0),(3,2,4),(4,2,3)],c)
