"""Local only, geometry study of the 20 / 19 courtyard. Metres in the local C4 frame."""
from math import sin,cos,hypot,pi,tau,sqrt,atan2,ceil
from random import Random
from mathutils import Vector
import geom as G, modern as M, guoruan as U
import court_fit
from geom import material as mat,box,beam,shape,frame,placement,group,cyl,face,letter
from modern import rect,positions,glass,limb
from west_site import local_z as grade
r=Random(27039)
# Handmade additions only. Structural bay centres, units, entrance and roads come from the existing project.
def tube(a,b,radius,color,n=7,r2=None):
    a,b=Vector(a),Vector(b)
    if (a-b).length<.0001:return
    d=(b-a).normalized()
    i=d.orthogonal().normalized()
    j=d.cross(i)
    vs=[tuple(p+w*(i*cos(tau*k/n)+j*sin(tau*k/n))) for p,w in ((a,radius),(b,r2 or radius)) for k in range(n)]
    fs=[(k,(k+1)%n,(k+1)%n+n,k+n) for k in range(n)]
    fs.extend((tuple(reversed(range(n))),tuple(range(n,n*2))))
    shape(vs,fs,color)
def wire(pts,radius,col,n=6):
    for p,q in zip(pts,pts[1:]):tube(p,q,radius,col,n)
def hoop(x,y,z,t,th,col,n=32,s=5,start=0,arc=tau):
    # A ring in the xz plane. Smooth circular profile, not a square prism.
    vs=[];fs=[]
    for i in range(n+1):
        a=start+arc*i/n
        for j in range(s):
            b=tau*j/s
            vs.append((x+(t+th*cos(b))*cos(a),y+th*sin(b),z+(t+th*cos(b))*sin(a)))
            if i:fs.append(((i-1)*s+j,(i-1)*s+(j+1)%s,i*s+(j+1)%s,i*s+j))
    shape(vs,fs,col)
def fan(x,z,near):
    with placement(x,0,z):
        color=r.choice(['d1d5d4','d7dbda','dfdfd9','ebece6','c5cdcf','d9dada'])
        with mat('Enamel'):
            box(0,-.247,0,.842,.344,.562,color)
            box(.225,-.424,0,.015,.008,.543,'969d9d')
            box(.311,-.43,.12,.115,.015,.042,r.choice(('59738b','608792','7698a4','435572')))
            box(.315,-.44,.12,.085,.003,.009,'d6ded8')
            box(.425,-.22,-.068,.034,.153,.235,'b8c1bb')
            for t in [-1,1]:
                box(t*.304,-.229,-.313,.049,.454,.046,'596867')
                box(t*.304,-.021,-.399,.049,.048,.247,'68716e')
                beam((t*.304,-.03,-.481),(t*.304,-.34,-.327),.032,'6b6f6d')
            fx=-.109
            tube((fx,-.42,0),(fx,-.432,0),.234,'343d42',36 if near else 18)
            if near:
                for k in range(4):
                    def wing(t,rad):
                        a=k*pi*.5+t
                        return (fx+cos(a)*rad,-.434,sin(a)*rad)
                    face([wing(.08,.017),wing(-.31,.114),wing(-.14,.204),wing(.29,.199),wing(.59,.156),wing(.56,.047)],'555e62')
                for i in range(6):
                    t=i*pi/3
                    tube((fx,-.444,0),(fx+cos(t)*.225,-.444,sin(t)*.225),.0032,'b4bab6',4)
            tube((fx,-.432,0),(fx,-.456,0),.046,'879193',14)
            hoop(fx,-.437,0,.23,.011,color,32 if near else 18)
            for rad in ([.069,.095,.122,.146,.171,.197,.214] if near else [.104,.17]):
                hoop(fx,-.451,0,rad,.0033 if near else .006,'8a9391',26 if near else 16,3)
            if near:
                for k in range(8):box(-.427,-.128-k*.033,.025,.009,.016,.349,'717b7d')
        with mat('Pipe'):
            wire([(.44,-.232,-.083),(.531,-.205,-.135),(.583,-.134,-.119),(.593,-.1,.147),(.655,-.02,.258),(.69,0,.279)],.024,'c1c1b7')
            wire([(.445,-.195,-.132),(.489,-.192,-.19),(.496,-.09,-.336),(.481,-.086,-.48)],.009,'6b726c')
        # Staining fans out from the brackets. A transparent falloff in the shader
        # follows the bottom of each bracket, never painted onto the glazing.
        with mat('Runoff'):
            for u in [-.31,.306,.46]:
                h=r.uniform(.118,.71)
                rect(u,-.002,-.456-h,r.uniform(.065,.162),h,r.choice(['918b7d','696259','717675']))
def drape(x,y,b,w,h,col):
    if w<.028:return
    n=max(8,round(w/.019))
    verts=[];faces=[]
    phase=r.random()*tau
    for j in range(3):
        for i in range(n+1):
            a=i/n
            v=sin(a*w*45+phase+.17*j)
            verts.append((x+(a-.5)*w,y+v*.028+sin(a*w*58+phase)*.011,b+h*.5*j+.026*(1-j*.5)*sin(a*w*13+phase)))
    for j in range(2):
        for i in range(n):
            idx=j*(n+1)+i
            faces.append((idx,idx+1,idx+n+2,idx+n+1))
    shape(verts,faces,col)
def opening(cx,b,w,h,n,barred,near=True):
    # Positive depth is interior. All glazing sits behind an actual masonry return.
    with frame(cx,0):
        d=.144
        with mat('Reveal'):
            for k in (-1,1):
                box(k*(w/2+.017),.211,b+h/2,.037,.424,h+.037,'a9a99f')
            box(0,.183,b+h+.016,w,.368,.032,'bdbdb6')
            box(0,.126,b-.026,w+.077,.374,.057,'bbbbaf')
            box(0,-.055,b-.046,w+.117,.046,.069,'d3d2c7')
        sash=r.choice(('e7e4d8','dddcd4','dedfdc','c6c8c4'))
        transom=h-.417 if h>1.2 else h
        with mat('Aluminium'):
            for t in range(n+1):
                x=w*(t/n-.5)
                box(x,d,b+h/2,.053 if t in (0,n) else .042,.076,h,sash)
                if 0<t<n:box(x-.016,d-.043,b+h/2,.01,.013,h,'797f80')
            for t in set([0,transom,h]):
                box(0,d,b+t,w,.087,.051,sash)
                box(0,d-.046,b+t+.017,w,.01,.008,'818583')
            if n>=2 and h>1.2:
                box(w/n-w/2+.033,d-.054,b+transom*.45,.023,.029,.117,'9a9e9c')
            if barred:
                for u in positions(w,int(w/.117)):cyl(u,-.047,b+h/2,.011,h,'485459',8)
                for off in [.14,h-.16]:box(0,-.047,b+off,w,.042,.022,'566164')
        zc=b+min(transom/2,.838)
        # Some sliding lights sit ajar. Their opening reveals the drape and dark room.
        slide=r.uniform(.16,.76) if n>1 and not barred and r.random()<.23 else 0
        which=r.choice((0,n-1))
        with mat('Pane'):
            for j in range(n):
                width=w/n
                a=width*(j+.5)-w*.5
                k=slide*width if j==which else 0
                dx=k if which==0 else -k
                rect(a+dx,d+.008+.014*(j%2)+.024*bool(k),b+.013,width-.022,transom-.017,'e4eff1')
                if k:
                    with mat('Aluminium'):
                        m=a+dx+(-1 if which==0 else 1)*(width/2-.015)
                        box(m,d+.017,b+transom*.5,.034,.047,transom-.03,sash)
                if h>transom:rect(a,d+.028,b+transom+.013,width-.02,h-transom-.029,'e3e9eb')
        with mat('Interior'):
            rect(0,1.185,b-.26,w+.66,h+.53,r.choice(['4e5251','2b3336','69655c','363f44','52575a','3f4745']))
            box(0,.672,b-.023,w+.217,1.06,.054,'5a5750')
            box(0,.651,b+h+.037,w+.234,1.064,.088,'908e81')
            for s in (-1,1):box((w/2+.016)*s,.685,b+h/2,.052,1.023,h,'716f68')
            if near and h>1 and r.random()<.66:
                for i in range(r.randint(1,5)):
                    u=r.uniform(-w*.389,w*.389)
                    ww=r.uniform(.052,.23)
                    hh=r.uniform(.073,.37)
                    color=r.choice(('a09286','777e80','b0b7af','995741','baa570','626974','718879'))
                    if i%2:box(u,.369,b+hh/2,ww,.128,hh,color)
                    else:
                        cyl(u,.345,b+hh/2,.05,hh,color,10)
                        cyl(u,.345,b+hh,.028,.04,'d7d4c6',8)
        cloth=r.choice(['849495','ede1c4','dfd4af','b0bcb7','b9c8ca','788793','8a9da4','ccccbe','9ba78d','b5c0c2','baa2a1'])
        choice=r.random()
        with mat('Drape'):
            if not near:
                if choice<.74:rect(0,.38,b+.005,w,h-.05,cloth)
            elif h>1.1:
                if choice<.18:
                    for j in range(r.randint(6,26)):
                        y=b+h-.15-j*.062
                        if y>b+.05:box(0,.37,y,w,.046,.042,cloth)
                elif choice<.92:
                    l=r.uniform(.05,.93) if choice<.78 else .52
                    f=min(1-l,r.uniform(.025,.44)) if choice<.78 else .48
                    drape(-w/2+w*l*.5,.462,b+.01,w*l,h-.091,cloth)
                    drape(w/2-w*f*.5,.443,b+.02,w*f,h-.096,cloth)
        if near and not barred:
            with mat('Runoff'):
                for s in (-1,1):
                    hh=r.uniform(.14,.72)
                    rect((w*.5+.022)*s,-.0014,b-hh-.049,.125,hh,'837c71')
def wallblock(u,v,z1,z2,offset=0):
    if v-u<.0005 or z2<=z1+.00005:return
    for a,b,col in [(z1,min(4.18,z2),'8b9baa'),(max(4.18,z1),z2,'d7d7ce')]:
        if b>a+.0001:
            box((u+v)*.5,.154+offset,(a+b)/2,v-u,.308,b-a,col)
def wall_with_window(left,right,low,high,cx,b,w,h,n,barred,near):
    with mat('Stucco'):
        wallblock(left,cx-w/2,low,high)
        wallblock(cx+w/2,right,low,high)
        wallblock(cx-w/2,cx+w/2,low,b)
        wallblock(cx-w/2,cx+w/2,b+h,high)
    opening(cx,b,w,h,n,barred,near)
def road_window(left,right,low,high,x,b,w,h,n,storey,seed,end=False):
    """Reuse the previous exterior stations. Reveals are inferred from the court."""
    if end or storey<2:
        # Changing a rear window must not rearrange the original courtyard.
        original=r.getstate()
        try:
            r.seed(seed)
            wall_with_window(left,right,low,high,x,b,w,h,n,storey==0,storey<3)
        finally:
            r.setstate(original)
        return
    # At the upper levels keep the opaque backing and a physical reveal.
    # The wall opening still reads correctly when seen from the pavement.
    with mat('Stucco'):
        wallblock(left,x-w/2,low,high)
        wallblock(x+w/2,right,low,high)
        wallblock(x-w/2,x+w/2,low,b)
        wallblock(x-w/2,x+w/2,b+h,high)
    M.glass(x,.149,b,w,h,n,2,rim='ced2cd',bar=.056)
    with mat('Reveal'):
        box(x,-.017,b-.041,w+.105,.242,.082,'bdc1bc')
    with mat('Aluminium'):
        for s in (-1,1):
            box(x+s*w*.5,.093,b+h*.5,.055,.131,h+.025,'d0d3ce')


def end_wall(num,half,pitch,top,k):
    # The end bays match the existing distant model. No new door or room
    # layout is inferred from the downhill view.
    with frame(29.39*k,0,k*pi/2):
        for s in (-1,1):
            x=s*5.07
            left,right=(-half,0) if s<0 else (0,half)
            for j in range(7):
                b=.29+j*pitch
                road_window(left,right,b if j else .238,b+pitch,
                            x,1.355+j*pitch,1.199,1.482,2,
                            j,num*10000+100*(2+k)+10*(2+s)+j,True)
        with mat('Reveal'):
            for x in positions(half*2,6)[1:-1]:
                # Short vertical control joints avoid the sill projections.
                if abs(abs(x)-5.07)<.71:continue
                rect(x,-.006,.24,.015,top-.24,'929997')
            for j in range(7):
                h=.288+j*pitch
                rect(0,-.006,h,half*2,.014,'838e94')
                rect(0,-.006,h+.017,half*2,.011,'cacdc6')
            rect(0,-.006,4.171,half*2,.023,'7f898d')
            box(0,-.031,.316,half*2,.068,.19,'75838e')
            box(0,-.024,.427,half*2,.064,.027,'9ba8ae')
        with mat('Pipe'):
            for x in (-half+.819,half-.819):
                court_fit.pipes(x,top)
                cyl(x,-.111,top*.5,.063,top,'b5bcb6',13)
                for j in range(7):
                    z=.464+pitch*j
                    cyl(x,-.111,z,.079,.086,'a3aaac',14)
                    box(x,-.061,z-.04,.159,.109,.028,'747e83')
                # Small shoe at the low end of the existing downpipe.
                wire([(x,-.111,.439),(x,-.111,.281),(x,-.201,.154),(x,-.28,.146)],
                     .069,'707d84',12)
        box(0,-.065,7.931,2.625,.142,2.262,'f1efe5')
        box(0,-.152,7.931,2.459,.072,2.103,'345474')
        letter(str(num)+'舍',0,-.22,7.964,.98,'fffcf2')


def residence(num,cy,base,half):
    group('宿舍立面 · '+str(num)+'舍')
    inside=1 if num==20 else -1
    pitch=3.19; top=.29+7*pitch
    with placement(0,cy,base):
        with mat('Stucco'):
            box(0,0,.019,58.78,half*2, .492,'83939e')
            box(0,0,-.559,58.78,half*2,1.087,'7d8994')
            box(0,0,top-.033,58.76,half*2,.067,'d6d5c9')
            box(0,0,11.19,56.02,2*half-2.92,22.44,'625f57')
            M.parapet(0,0,58.47,2*half-.31,top,rise=.49)
        for side in [inside,-inside]:
            with frame(0,-side*half,0 if side==1 else pi):
                entries=[-17.84*side,11.39*side]
                near=side==inside
                for i,x in enumerate(positions(58.78,16)):
                    e=min(entries,key=lambda a:abs(x-a))
                    stair=abs(x-e)<58.78/32
                    width=58.78/16
                    with frame(x,0):
                        if stair and near:
                            with mat('Stucco'):wallblock(-width/2,width/2,.24,3.48)
                            U.lobby(e-x,num)
                            with frame(e-x,0):
                                with mat('Aluminium'):
                                    for k in (-1,1):
                                        for h in (1.126,1.709):
                                            tube((k*.116,-.171,h),(k*.116,-.253,h),.018,'a9b0ae')
                                        tube((k*.116,-.253,1.05),(k*.116,-.253,1.795),.021,'b0b3af',10)
                                        box(k*.357,-.159,.435,.639,.015,.135,'9b9f9e')
                                        for v in (-.752,-.462):box(k*.963,v,3.003,.097,.049,.054,'a9b4b5')
                                    box(1.591,-.601,1.438,.159,.072,.269,'5d6061')
                                    box(1.591,-.645,1.495,.106,.029,.086,'1c272d')
                                    box(1.591,-.659,1.391,.075,.006,.013,'35a375')
                                    for i in range(4):
                                        box(.001,-1.231+i*.043,.218,3.46,.018,.009,'858989')
                                    for v in [-1.65,-1.42,-1.19,-.96,-.73]:
                                        box(0,v,2.991,4.01,.029,.026,'b9beb9')
                        for j in range(7):
                            if near and stair and j==0:continue
                            b=.29+j*pitch
                            l,h=b if j else .238,b+pitch
                            if j==0 and near and min(abs(x-t) for t in entries)<2.9:
                                # Tight bay between the entry jamb and the next seam.
                                sign=1 if x>e else -1
                                wall_with_window(-width/2,width/2,l,h,.794*sign,b+.879,1.42,1.766,2,True,True)
                            elif not near:
                                road_window(-width/2,width/2,l,h,0,b+.82,2.38,1.83,3,j,num*1000+i*10+j)
                            elif i in (0,15):
                                wall_with_window(-width/2,width/2,l,h,0,b+(.825 if j else 1.51),1.27 if j else 1.13,1.79 if j else .59,2,not j,j<5)
                            elif stair:
                                wall_with_window(-width/2,width/2,l,h,0,b+.49,1.46,2.19,2,j==0,j<5)
                            else:
                                wall_with_window(-width/2,width/2,l,h,.127,b+.834,2.486,1.826,3,not j,j<6)
                                if j or i%2==0:fan(-.802,b+.423,j<5)
                                if j>=1 and (i+j)%4==1:
                                    with mat('Aluminium'):
                                        tube((-1.21,-.44,b+.99),(1.36,-.44,b+.99),.016,'a4afb2')
                                        for k in [-1.21,1.36]:
                                            tube((k,-.14,b+.832),(k,-.44,b+.988),.017,'a1aeaf')
                    if i>0:
                        rect(x-width/2,-.005,.21,.016,top-.21,'909792')
                    if near and i in (0,15):
                        u=x+(2.049 if i==0 else -2.049)
                        with mat('Stucco'):
                            box(u,-.302,12.766,1.245,.65,19.807,'d2d5cf')
                            box(u,-.347,3.56,1.286,.741,1.362,'8e9fa9')
                        with frame(u,-.638):
                            for j in range(1,7):
                                b=.31+j*pitch+.76
                                M.glass(0,-.019,b,.727,1.707,1,1,rim='ddddd8',bar=.042,deep=True)
                                rect(0,-.082,b+1.21,.74,.038,'e8e6df')
                        cyl(u,-.305,1.492,.083,2.99,'687b83',14)
                for j in range(7):
                    z=.295+j*pitch
                    rect(0,-.004,z-.008,58.78,.016,'8c9192')
                    rect(0,-.004,z-.026,58.78,.011,'e6e3d7')
                rect(0,-.004,4.174,58.78,.017,'84908f')
                with mat('Pipe'):
                    for x in (-28.88,-22.88,-8.13,6.6,21.29,28.89):
                        if near:court_fit.pipes(x,top)
                        cyl(x,-.111,top/2+.05,.063,top+.164,'bfc6c2',14)
                        for j in range(7):
                            z=.469+pitch*j
                            cyl(x,-.111,z,.079,.083,'a8b1b1',14)
                            box(x,-.084,z-.041,.174,.149,.028,'878c89')
                        if near and x in (-8.13,6.6):
                            cyl(x-.144,-.067,top*.485,.021,top*.957,'8d9394',8)
        for k in (-1,1):
            end_wall(num,half,pitch,top,k)

# Individual bicycles use correct wheel radii, spokes, fork, carried basket,
# pedals, crank, chain, mudguards and curved handlebars.
def bicycle(x,y,z,a):
    dark=r.choice(['31393b','303638','373f41','242a2c'])
    tone=r.choice(['0c989f','e2b02c','35848b','338a99','4a525b','30373b','93acb2','d8dad9','46565b','416778','545d61','b09a64'])
    steel='909c9f'
    with placement(x,y,z,a):
        with mat('Cycle'):
            for p in [-.551,.551]:
                hoop(p,0,.321,.296,.024,'242728',48,7)
                hoop(p,0,.321,.271,.011,steel,40,4)
                hoop(p,0,.321,.277,.0039,'cccab7',42,3)
                tube((p,-.068,.321),(p,.068,.321),.028,'737a7d',10)
                for j in range(22):
                    b=j*tau/22
                    tube((p,.028*(-1)**j,.321),(p+.272*cos(b),0,.321+.272*sin(b)),.0018,'adb0a7',3)
                if p>0 or r.random()>.22:
                    hoop(p,0,.321,.334,.013,dark,24,5,.88,2.18)
            for side in [-1,1]:
                for a0,b0 in [((-.551,side*.051,.321),(-.12,side*.018,.291)),((-.551,side*.053,.321),(-.206,side*.011,.688)),((.551,side*.051,.321),(.38,side*.033,.777))]:
                    tube(a0,b0,.012,tone)
            tube((-.119,0,.29),(-.25,0,.82),.025,tone,11)
            tube((-.218,0,.688),(-.26,0,.871),.016,steel,9)
            if r.random()<.5:tube((-.219,0,.674),(.38,0,.725),.022,tone,9)
            tube((-.114,0,.3),(.399,0,.639),.029,tone,10)
            tube((.412,0,.61),(.33,0,.871),.028,tone,10)
            tube((.33,0,.864),(.349,0,1.029),.018,steel,10)
            for v in (-1,1):
                wire([(.349,0,1.02),(.354,v*.103,1.034),(.325,v*.186,1.074),(.287,v*.277,1.068)],.013,steel)
                tube((.322,v*.182,1.074),(.278,v*.294,1.069),.018,dark)
                wire([(.311,v*.215,1.058),(.407,v*.164,.98),(.428,v*.043,.853),(.392,0,.777)],.004,dark,4)
            M.oval(-.286,0,.883,.114,.086,.045,dark,12,5)
            M.oval(-.182,0,.869,.104,.042,.027,dark,10,5)
            hoop(-.119,.051,.29,.077,.011,dark,20,5)
            tube((-.119,-.084,.29),(-.119,.093,.29),.022,steel,9)
            ang=r.random()*tau
            for sign in [-1,1]:
                v=(-.119+sign*.145*cos(ang),sign*.082,.29+sign*.145*sin(ang))
                tube((-.119,sign*.082,.29),v,.011,dark)
                box(v[0],sign*.111,v[2],.081,.084,.026,dark)
                beam((-.55,.055,.321+sign*.033),(-.119,.056,.29+sign*.066),.009,dark)
            tube((-.354,-.054,.311),(-.421,-.217,.006),.01,dark)
            if r.random()<.87:
                cc=r.choice(['2f3a3c','354749','404d53','575f63'])
                box(.563,0,.718,.219,.266,.016,cc)
                for h in [0,.053,.122,.186]:
                    for k in [-1,1]:
                        beam((.563-k*.112,-.139,.723+h),(.563-k*.112,.139,.723+h),.008,cc)
                        beam((.447,k*.141,.723+h),(.679,k*.141,.723+h),.009,cc)
                for k in [-1,1]:
                    for j in range(-5,6):
                        beam((.563-k*.111,j*.027,.72),(.563-k*.111,j*.027,.908),.005,cc)
                        beam((.563+j*.021,k*.138,.72),(.563+j*.021,k*.138,.908),.005,cc)
            else:
                tube((-.61,0,.69),(-.304,0,.69),.014,dark)
                beam((-.62,0,.69),(-.55,0,.36),.021,steel)
                box(-.644,0,.692,.024,.072,.034,'b64332')
def courtyard():
    # Use the same shelter, fencing, grade, drainage and bike layout as the public scene.
    U.bicycle=bicycle
    U.student=lambda *a,**k:None
    U.scooter=lambda *a,**k:None
    U.shrub=lambda *a,**k:None
    U.courtyard()
    G.meshes.pop(('国软 C4 · 院门与车棚','Foliage'),None)
    G.meshes.pop(('国软 C4 · 院门与车棚','SnowCap'),None)
    court_fit.east_fence()
    court_fit.apron()
    for x1,x2,y in U.covers:
        court_fit.canopy(x1,x2,y,wire)
        with mat('Aluminium'):
            z=grade(x1,y)+2.83
            span=x2-x1; n=round(span/1.4)
            for j in range(n+1):
                x=x1+span*j/n
                for k in [-1,1]:
                    for m in [-1.79,-.59,.59,1.79]:
                        cyl(x+.019*k,y+m,z+.07,.012,.016,'919e9f',7)
                    if j%3==0 or j==n:
                        v=y+1.479*k
                        h=grade(x,v)+.086
                        box(x,v,h+.099,.19,.196,.22,'3f4c52')
                        box(x,v,h+.012,.264,.251,.021,'47535a')
                        for t in [-1,1]:cyl(x+.11*t,v,h+.031,.013,.028,'626969',7)
            for t in [-1,1]:
                box((x1+x2)/2,y+1.824*t,z-.068,span+.172,.094,.049,'485155')
    group('院落 · 翻修沥青与混凝土接缝')
    with mat('Bitumen'):
        U.grade_patch(30.91,36.41,-65,53,2,.078,('797c79','797a78'))
    with mat('Meadow'):
        for a,b in [(-107,-30.5),(36.4,43.1),(43.15,108)]:U.grade_patch(a,b,-79,54,3.5,.062,('54613a','616841','60653d'))
        U.grade_patch(-30.5,30.87,-71,-47,2.9,.056,('64684d',))
        U.grade_patch(-30.5,30.87,9.6,33,2.9,.056,('666c48',))
        U.grade_patch(-70,95,-70,53,3.5,-.05,('656951',))
    with mat('Chisel'):
        for v in range(-58,37,2):
            for x in [30.9,36.25]:
                if x<31 and -22<v<-15:continue
                beam((x,v,grade(x,v)+.097),(x,v+1.985,grade(x,v+1.985)+.097),.119,'9f9e91')
        for x in [-28,-23,-16.25,-10,-5,0,5,9.88,12.91,18,23.68,28.1]:
            for i in range(10):
                v=-29.3+1.98*i
                def a(v):
                    return (x,v,grade(x,v)+.0805)
                beam(a(v),a(v+1.97),.007,'706b63')
    with mat('Pipe'):
        for sign in [1,-1]:
            def p(i):
                k=i/18
                return 29.09+sign*.071-.891*k,-9.79-19.49*k,9.13-.69*sin(k*pi)+sign*.074
            wire([p(i) for i in range(19)],.011,'454644')
            for i,y in [(0,-9.606),(18,-29.481)]:
                x,v,z=p(i)
                beam((x,v,z),(x,y,z),.042,'626665')
                box(x,y,z,.128,.04,.136,'868884')
    # Light service covers and scattered curled leaves along the edges.
    with mat('Enamel'):
        for xx,yy in [(20.49,-21.19),(-5.13,-24.3)]:
            h=grade(xx,yy)+.137
            for i in range(14):
                t=i*pi/7
                cyl(xx+.263*cos(t),yy+.263*sin(t),h,.008,.011,'56564e',6)
    with mat('Litter'):
        for i in range(460):
            x=r.uniform(-31,31)
            y=r.choice([r.gauss(-11,.67),r.gauss(-27,.77),r.uniform(-28,-11),r.gauss(-14.97,.38)])
            z=grade(x,y)+(.111 if min(abs(x+17.87),abs(x-11.39))<1.37 else .086)
            t=r.random()*tau
            w=r.uniform(.027,.065)
            a=(w*cos(t),w*sin(t));b=(-a[1]*.47,a[0]*.47)
            col=r.choice(['806042','8a6539','9d762a','968345','826537','826542','757938'])
            shape([(x-m*a[0]+n*b[0],y-m*a[1]+n*b[1],z+h*w) for m,n,h in [(1,0,.13),(.23,-1,.1),(0,0,0),(-.86,0,.17),(.09,1,.055)]],[(0,1,2),(1,3,2),(3,4,2),(4,0,2)],col)
    for x,y,a in [(22.4,-27.91,1.32),(-24.42,-27.96,.26),(-24.81,-25.88,-.46),(28.13,-10.91,.19),(-16.09,-24.575,1.37)]:
        bicycle(x,y,grade(x,y)+.085,a)
    for x,y,a in [(23.21,-28.1,1.04),(24.12,-28.23,1.19),(26.15,-28.79,-.08)]:
        bicycle(x,y,grade(x,y)+.085,a)
    U.laboratory()
def build():
    residence(20,0,0,9.61)
    residence(19,-38.67,.94,9.2)
    courtyard()
