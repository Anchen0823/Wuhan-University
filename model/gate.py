"""2013 granite paifang. Dimensions 14.3 × 8.4 m. Local -Y faces the square."""
from geom import *

stone='e4dfd3'
milk='f1ece1'
ash='c4bfae'
edge='d3cdbf'
dark='9e9b91'
ink='211d1a'
jade='14756d'
mid=3.67
out=6.78
base='正门牌坊 · '

def front(points,y0,y1,color,lip=None):
    """Extrude a silhouette in the front elevation."""
    p=ccw(points)
    n=len(p)
    faces=[list(range(n)),list(reversed(range(n,2*n)))]
    faces += [(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
    shape([(x,y,z) for y in (y0,y1) for x,z in p],faces,[color,color]+[lip or color]*n)

def roundel(x,y,z,r,col,n=16):
    face([(a,y,b) for a,b in ring(x,z,r,n)],col)

def lotus(h):
    """Two courses of overlapping, inverted lotus petals."""
    cyl(0,0,h-.55,.345,1.082,ash,36)
    for i in range(2):
        z=h-.554*i
        for j in range(16):
            a=tau*(j+.5*i)/16
            with frame(0,0,a):
                pts=[(0,-.377,z-.30)]
                for x,d in [(0,-.574),(.033,-.553),(.062,-.482),(.069,-.295),(.060,-.105),(.03,-.013),(0,0),(-.03,-.013),(-.060,-.105),(-.069,-.295),(-.062,-.482),(-.033,-.553)]:
                    pts.append((x,-.347,z+d))
                shape(pts,[(0,k+1,(k+1)%12+1) for k in range(12)],stone if j%3 else edge)
                for k in [-1,1]:
                    face([(k*.01,-.375,z-.25),(k*.049,-.357,z-.175),(k*.049,-.355,z-.125),(k*.021,-.371,z-.183)][::k],dark)
                    face([(k*.015,-.375,z-.26),(k*.032,-.367,z-.38),(k*.020,-.374,z-.435)][::-k],ash)
                roundel(0,-.376,z-.122,.017,dark,6)
    cyl(0,0,h-.012,.354,.024,stone,32)

def relief():
    # Raised eight-petal medallions on the side of each shoe
    z=.702
    roundel(0,-.177,z,.46,dark,32)
    roundel(0,-.18,z,.443,milk,32)
    roundel(0,-.183,z,.424,edge,32)
    roundel(0,-.19,z,.153,ash,20)
    roundel(0,-.195,z,.126,milk,20)
    roundel(0,-.20,z,.101,edge,16)
    roundel(0,-.21,z,.065,stone,10)
    for i in range(8):
        a=i*pi/4
        def local(x,h,y):
            return (x*cos(a)-h*sin(a),y,z+h*cos(a)+x*sin(a))
        pts=[local(0,.233,-.225)]
        for x,h in [(0,.142),(.071,.195),(.089,.255),(.076,.315),(.041,.355),(0,.395),(-.041,.355),(-.076,.315),(-.089,.255),(-.071,.195)]:
            pts.append(local(x,h,-.186))
        shape(pts,[(0,j+1,(j+1)%10+1) for j in range(10)],stone)
        roundel(-.305*sin(a+pi/8),-.193,z+.305*cos(a+pi/8),.033,ash,8)

def pier(x,h):
    group(base+'莲瓣柱首与抱鼓石')
    with frame(x,0):
        prism(ring(0,0,.414,6,off=pi/2),-.26,h-1.055,stone)
        prism(ring(0,0,.425,6,off=pi/2),-.25,.042,ash)
        lotus(h)
        for a in [0,pi]:
            with frame(0,0,a):
                with frame(0,0,pi/2):
                    p=[(-.27,-.15),(-1.993,-.15),(-1.993,.11),(-1.968,.155),(-1.875,.195),(-1.804,.285),(-1.77,.378),(-1.64,.405),(-1.57,.427),(-1.545,.58),(-1.515,.75),(-1.437,.915),(-1.345,1.02),(-1.222,1.114),(-1.17,1.126),(-1.146,1.164),(-1.13,1.193),(-1.01,1.22),(-.88,1.301),(-.799,1.414),(-.77,1.5),(-.768,1.57),(-.811,1.61),(-.83,1.66),(-.8,1.7),(-.27,1.7)]
                    front(p,-.172,.172,edge,stone)
                    front([(-.79,1.62),(-.865,1.64),(-.865,1.687),(-.78,1.722),(-.28,1.722),(-.28,1.62)],-.182,.182,milk)
                    for s in [0,pi]:
                        with frame(-1.031,0,s):
                            relief()

def roof(span,z,count):
    # Z at bottom of the fascia. Repeated on both sides of the lintel.
    pitch=span/count
    box(0,-.504,z+.087,span+.14,.723,.15,ash)
    box(0,-.53,z+.128,span+.162,.74,.082,milk)
    box(0,-.813,z+.119,span+.172,.197,.029,edge)
    for i in range(count):
        x=(i+.5-count/2)*pitch
        box(x,-.576,z+.018,.133,.673,.093,stone)
        box(x,-.915,z+.018,.14,.027,.082,milk)
    with material('Tile'):
        # Curved tile bed with shadow reveal along the eave.
        with frame(0,0,pi/2):
            front([(-.19,z+.15),(-.932,z+.15),(-.932,z+.207),(-.62,z+.269),(-.38,z+.376),(-.2,z+.512)],-span*.5-.106,span*.5+.106,jade)
        for i in range(count+1):
            x=(i-count*.5)*pitch
            p=[]
            # End disc, raised collar, glazed barrel segments.
            profile=[(-1.006,.271,.069),(-.999,.271,.081),(-.948,.271,.081),(-.944,.271,.07),(-.733,.306,.071),(-.708,.316,.076),(-.704,.317,.07),(-.476,.4,.071),(-.452,.412,.077),(-.448,.413,.07),(-.20,.548,.073)]
            for y,h,r in profile:
                p.extend((x+u,y,z+v) for u,v in ring(0,h,r,8))
            f=[list(range(8)),list(reversed(range(len(p)-8,len(p))))]
            tones=['0c665f','136b63']
            for j in range(len(profile)-1):
                c='4ca798' if j in [0,4,7] else ('217e72','228c7f','198576','298f81')[i%4]
                for k in range(8):
                    l=(k+1)%8
                    f.append((8*j+k,8*(j+1)+k,8*(j+1)+l,8*j+l))
                    tones.append(c)
            shape(p,f,tones)
            roundel(x,-1.011,z+.271,.054,'58a698',8)
            roundel(x,-1.015,z+.271,.037,'0e675f',8)
            roundel(x,-1.019,z+.271,.015,'75c6ae',6)
            if i<count:
                # Scalloped drip tiles
                a=x+pitch*.5
                face([(a+dx,-.95,z+h) for dx,h in [(0,.115),(.115,.18),(.115,.211),(-.115,.211),(-.115,.18)]],'329987')

def lintel(x,span,z,wide):
    group(base+'门楣与琉璃瓦')
    with frame(x,0):
        box(0,0,z+1.23,span,.47,2.46,stone)
        box(0,0,z+.039,span-.008,.493,.045,ash)
        box(0,0,z+.074,span-.01,.513,.038,milk)
        box(0,0,z+1.207,span-.017,.479,.051,edge)
        box(0,0,z+2.01,span+.017,.502,.037,ash)
        for a in (0,pi):
            with frame(0,0,a):
                if wide:
                    for s in (-1,1):
                        box(s*1.105,-.237,z+2.232,.016,.018,.438,ash)
                        box(s*3.135,-.245,z+.624,.025,.027,.99,edge)
                    for h in (.13,1.11):
                        box(0,-.246,z+h,6.29,.03,.027,edge)
                    roof(7.16,z+1.474,25)
                else:
                    roof(2.7,z+1.474,10)

def lamp(x,y):
    group(base+'广场灯柱')
    with frame(x,y):
        prism(ring(0,0,.28,8,off=pi/8),-.3,2.85,edge)
        for i in range(3):
            prism(ring(0,0,.289,8,off=pi/8),.06*i,.06*i+.031,dark)
        for i in range(8 if abs(y)<10 else 0):
            with frame(0,0,i*pi/4):
                box(0,-.26,2.74,.17,.011,.14,ash)
                box(0,-.268,2.735,.129,.011,.109,stone)
                box(0,-.274,2.744,.058,.01,.048,ash)
        cyl(0,0,2.85,.25,.092,milk,16)
        cyl(0,0,3.18,.198,.628,'4f5349',16)
        for i in range(7):
            pts=[]
            for j in range(16):
                a=tau*j/16
                h=2.911+.093*i+.05*cos(2*a+i*2)
                pts.extend([(.21*cos(a),.21*sin(a),h+d) for d in (0,.046)])
            shape(pts,[(j,(j+2)%32,(j+3)%32,j+1) for j in range(0,32,2)],milk)
        cyl(0,0,3.515,.207,.033,stone,16)

def seal(x,paths):
    """Small-seal characters, drawn as rounded ribbons in a 44 × 70 unit grid."""
    for p in paths:
        anchors=[(x+a*.01065,5.045-b*.01065) for a,b in zip(p[::2],p[1::2])]
        pts=[anchors[0]]
        for i,q in enumerate(anchors[1:-1],1):
            a,b=anchors[i-1],anchors[i+1]
            for j in range(5):
                t=j/4
                pts.append(tuple((1-t)**2*.5*a[k]+(.5+t-t*t)*q[k]+t*t*.5*b[k] for k in (0,1)))
        pts.append(anchors[-1])
        pts=[q for i,q in enumerate(pts) if i==0 or hypot(q[0]-pts[i-1][0],q[1]-pts[i-1][1])>1e-5]
        verts=[]
        for i,q in enumerate(pts):
            a,b=pts[max(i-1,0)],pts[min(i+1,len(pts)-1)]
            u,v=b[0]-a[0],b[1]-a[1]
            f=.0155/max(hypot(u,v),1e-5)
            for s in (-1,1):
                verts.append((q[0]-s*v*f,-.257,q[1]+s*u*f))
        shape(verts,[(j,j+2,j+3,j+1) for j in range(0,len(verts)-2,2)],ink)
        for a,b in [pts[0],pts[-1]]:
            roundel(a,-.257,b,.0156,ink,8)

def lettering():
    group(base+'校名')
    for i,c in enumerate('學大漢武立國'):
        letter(c,(i-2.5)*1.075,-.259,5.06,.84,ink)
    group(base+'六院篆书')
    with frame(0,0,pi):
        # 文
        seal(2.70,[
            [-20,13,-21,-21,-2,-26,2,-30,-6,-34,15,-23,21,-12,20,11],
            [-11,-20,-9,-15,9,-6,9,32],
            [10,-20,8,-15,-9,-6,-9,32]])
        # 法 (灋)
        seal(1.62,[
            [-20,-31,-14,-27,-15,-19,-22,-15,-16,-16,-18,-7,-16,5],
            [-14,-34,-9,-30,-8,-19,-10,-6,-8,4],
            [-6,-31,-3,-22,-4,-7,-1,2],
            [2,-28,21,-28],[5,-32,5,-28],[11,-34,11,-23],[19,-34,19,-28],
            [0,-21,6,-21,20,-23,20,-14,2,-14],[7,-20,9,-8,15,-8,15,-21],[2,-16,2,-7],
            [0,-4,15,-4,23,-3,19,4,15,7],[15,-4,13,3,9,6],[10,-4,8,1,5,4],[5,-4,4,0,0,2],
            [-16,12,0,8,17,12],[0,5,0,15],[-20,20,0,14,20,20],[-5,23,-7,34,8,34,6,23]])
        # 理
        seal(.54,[
            [-22,-18,-12,-18],[-23,1,-11,1],[-23,24,-10,24],[-17,-18,-17,24],
            [6,-28,-7,-28,-7,-16,-6,-4,6,-4,16,-4,17,-16,17,-28,6,-28],
            [-6,-16,16,-16],[5,-28,5,25],[-5,10,15,10],[-6,25,18,25]])
        # 工
        seal(-.54,[[-17,-22,17,-22],[-21,24,21,24],[0,-22,0,24]])
        # 農
        seal(-1.62,[
            [-16,-34,-16,-11,-9,-11],[-15,-27,-11,-27],[-16,-20,-11,-20],
            [16,-34,16,-11,10,-11],[15,-27,11,-27],[16,-20,11,-20],
            [-1,-34,7,-26,6,-14,0,-10,-7,-14,-7,-26,0,-32],
            [-5,-25,1,-18,2,-12],[5,-25,-1,-18,-2,-12],
            [17,-6,-16,-6,-16,-3,-16,33],[-12,1,13,1],[-12,8,17,8],
            [-9,14,-9,25,-8,27,7,27],[0,8,0,25],[4,14,10,14,10,27,13,34]])
        # 醫
        seal(-2.70,[
            [-1,-31,-17,-31,-17,-25,-17,-8,-2,-8],[-12,-23,-9,-27,-7,-24,-3,-24],
            [-13,-18,-2,-18],[-8,-23,-8,-18],[-11,-15,-11,-11],[-5,-15,-5,-11],
            [2,-24,5,-32,17,-31,17,-26,8,-26,7,-18,18,-18],
            [3,-13,13,-13,17,-11,14,-7,2,-7],[14,-13,17,-11,19,1],
            [-20,0,16,0],[-3,1,-3,14,-14,20],[4,1,4,14,14,20],
            [0,5,-15,5,-14,20,-12,32,0,32,11,32,15,20,15,5,0,5],
            [-10,29,-1,20,0,16,1,20,10,29]])

def build():
    with material('Stone'):
        for s in [-1,1]:
            pier(s*mid,8.40)
            pier(s*out,7.94)
            lintel(s*(out+mid)/2,out-mid-.65,3.96,False)
            for y in (-7,0,7):
                lamp(s*10,y)
        lintel(0,mid*2-.65,4.43,True)
    lettering()


def plaza():
    """Jointed paving, centred at the gate. The top surface is at -60 mm."""
    import random
    r=random.Random(121)
    group(base+'广场花岗石铺装')
    with material('Stone'):
        box(0,3.5,-.365,36,83,.582,'9f998e')
        # Larger honed slabs down the processional axis. Alternate running bonds
        # along each edge. Subtle tonal changes keep the joints soft at distance.
        main=['c5c0b5','c2bdb3','c6c0b6','c6bfb2','c8c3b8','c9c4b9']
        lane=['b1ab9f','bdb7ad','b7b0a5','bcb6a9','c1baaf','b6afa6','b8b3ab']
        edge_tiles=['a09c93','ada89d','a7a297','b2aba1','b3afa4']
        rows=[(0,3.6,2,1.2,main),(3.60,4.0,1,1.2,edge_tiles),
              (4,8.4,4,.72,lane),(8.4,8.8,1,.72,edge_tiles),
              (8.8,11.2,2,.72,lane),(11.2,11.6,1,.72,edge_tiles),
              (11.6,17.6,5,.84,lane),(17.6,18,1,.84,edge_tiles)]
        for s in [-1,1]:
            group(base+'广场花岗石铺装')
            for start,end,count,step,palette in rows:
                width=(end-start)/count
                for j in range(count):
                    x=s*(start+(j+.5)*width)
                    y=-38
                    k=0
                    while y<44.999:
                        h=min(45-y,step*(.5 if start>3.6 and k==0 and j%2 else 1))
                        if h<.023:break
                        x1,x2=x-width*.5+.005,x+width*.5-.005
                        y1,y2=y+.005,y+h-.005
                        poly([(x1,y1),(x2,y1),(x2,y2),(x1,y2)],-.060,r.choice(palette))
                        y+=h
                        k+=1
            # Accent bands at the edge of the pedestrian area and lights.
            for y in (-34,-20,-7,0,7,20,34):
                x=10*s
                box(x,y,-.046,.81,.81,.035,'9f978a')
                box(x,y,-.022,.70,.70,.019,ash)
            for y in (-34,-20,20,34):
                lamp(s*10,y)
            for x in [mid,out]:
                for y in (-1.18,1.18):
                    cyl(s*(x+.76),y,-.05,.154,.03,'7b796e',16)
                    cyl(s*(x+.76),y,-.031,.117,.015,'bcb49e',16)
                    cyl(s*(x+.76),y,-.019,.097,.011,'f8eace',16)
    group(base+'步行区界桩')
    for j in range(-10,11):
        x=j*1.63
        y=-36+abs(j)**2*.012
        cyl(x,y,-.043,.166,.124,'8f8d80',8)
        cyl(x,y,.278,.105,.556,'606669',8)
        cyl(x,y,.40,.111,.05,'d7b572',8)
        cyl(x,y,.543,.116,.062,'a8a397',8)
        cyl(x,y,.58,.105,.023,'d3cbb8',8)

def motto():
    """Motto stele and flower border. Origin at the head of the median."""
    from random import Random
    r=Random(481)
    group(base+'校训石')
    with material('Stone'):
        # Raking returns and a pale inset lettering panel
        with frame(0,0,pi/2):
            front([(-.29,-.15),(.64,-.15),(.64,.86),(.47,.99),(-.19,.99),(-.29,.26)],-1.83,1.83,edge,stone)
        box(0,-.31,.614,3.38,.071,.674,milk)
        box(0,-.331,.938,3.4,.049,.034,stone)
        box(0,-.34,.27,3.4,.034,.037,ash)
        box(0,-.056,.018,3.81,.879,.18,ash)
        for i,row in enumerate(('自强弘毅','求是拓新')):
            for j,c in enumerate(row):
                letter(c,(j-1.5)*.687,-.361,.759-i*.293,.313,ink)
        # Seat-height stone coping wraps around the flower bed
        box(0,13.75,.039,6,26.5,.61,'aaa18f')
        box(0,13.75,.333,5.68,26.13,.09,'746343')
        for s in [-1,1]:
            for j in range(22):
                box(s*2.945,.48+1.20*(j+.5),.402,.442,1.192,.155,stone if j%3 else edge)
            box(s*2.456,.498,.394,1.419,.394,.164,milk)
        box(0,26.87,.397,6.316,.4,.178,stone)
    group(base+'迎宾花坛')
    box(0,13.54,.436,5.473,25.93,.264,'50602b')
    for i in range(10):
        x=(i-4.5)*.54
        for j in range(46):
            y=.944+.56*j
            h=.54+.08*r.random()
            green=j>12
            c=r.choice(('758440','859344','838e3e','718142') if green else ('57652f','546b34','63803d'))
            shade=r.choice(('c59e5b','d5a632','e2b846','efc755') if (j//3)%2==0 else ('984537','af3c30','bf5233','9f3c30'))
            pts=[(x+u,y+v,h+r.uniform(-.03,.03)) for u,v in ring(0,0,.41,6,off=pi/6)]
            pts.append((x+.08*r.random(),y,h+r.uniform(.058,.18)))
            shape(pts,[(k,(k+1)%6,6) for k in range(6)],c if green else shade)
            if not green:
                for k in range(4):
                    u,v=x+r.uniform(-.21,.21),y+r.uniform(-.21,.21)
                    z=h+r.uniform(.095,.173)
                    face([(u-.069,v,z),(u,v-.069,z+.022),(u+.071,v,z),(u,v+.074,z+.043)],r.choice(('f8d085','ffe084','f3bc44') if not (j//3)%2 else ('dda293','db8263','e47a53')))
