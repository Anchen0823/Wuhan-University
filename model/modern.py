"""Exterior detailing shared by the modern buildings. A front faces local -Y."""
from math import ceil, sin, cos, tau, pi, hypot
from random import Random
from geom import (box, face, prism, poly, ring, cyl, shape, line, frame, placement,
                  material, group, beam, letter)

rand=Random(2026)
porcelain='e6e4dc'
ashlar='c6c4bf'
metal='475056'
charcoal='333d43'
silver='bbc3c3'
bronze='dfab57'
ink='2d383f'
limestone='c6c2b8'
pane_colors=('435b66','526e79','58717a','637d85','516971','687e84','627983')


def positions(w,n):
    return [w*((i+.5)/n-.5) for i in range(n)]


def rect(x,y,b,w,h,color):
    """One south-facing rectangle, useful for lightweight mullions."""
    l,r=x-w/2,x+w/2
    face([(l,y,b),(r,y,b),(r,y,b+h),(l,y,b+h)],color)


def tile(x,y,z,w,d,color):
    face([(x-w/2,y-d/2,z),(x+w/2,y-d/2,z),
          (x+w/2,y+d/2,z),(x-w/2,y+d/2,z)],color)


def glass(x,y,b,w,h,n=3,m=2,*,rim=metal,bar=.075,colors=pane_colors,deep=False):
    """Subdivided glazing. Variations follow the panes, independent of tessellation."""
    dx,dz=w/n,h/m
    with material('Glazing'):
        for a in positions(w,n):
            c=rand.choice(colors)
            for k in range(m):
                rect(x+a,y,b+k*dz,dx,dz,c if k else rand.choice(colors))
    if not bar:return
    with material('Metalwork'):
        for i in range(n+1):
            u=x-w/2+i*dx
            if deep:box(u,y-.065,b+h/2,bar,.16,h, rim)
            else:rect(u,y-.032,b,bar,h,rim)
        for j in range(m+1):
            rect(x,y-.059,b+j*dz-bar/2,w,bar,rim)


def window(x,y,b,w,h,n=3,*,trim=ashlar,rim=metal,lite=False):
    """Window with returns, a projecting sill and asymmetric top light."""
    if lite:
        glass(x,y-.055,b,w,h,n,1,rim=rim,bar=.079)
        rect(x,y-.124,b+h*.71,w,.08,rim)
        rect(x,y-.09,b-.14,w+.18,.13,trim)
        return
    rect(x,y-.022,b-.12,w+.26,h+.22,ink)
    glass(x,y-.048,b,w,h,n,1,rim=rim)
    rect(x,y-.133,b+h*.7,w,.088,rim)
    for s in (-1,1):
        box(x+s*(w/2+.078),y-.122,b+h/2,.134,.32,h+.13,trim)
    box(x,y-.174,b-.092,w+.38,.44,.154,trim)
    box(x,y-.086,b+h+.095,w+.32,.3,.16,trim)


def joints(x,y,b,w,h,n,m,color='a8a7a2',t=.028):
    """Flush stone panel joints, aligned with the local facade."""
    for i in range(1,n):
        rect(x-w/2+w*i/n,y,b,t,h,color)
    for k in range(1,m):
        rect(x,y-.004,b+h*k/m,w,t,color)


def sign_vertical(s,x,y,z,spacing,size,color):
    for j,ch in enumerate(s):letter(ch,x,y,z-j*spacing,size,color)


def envelope(x,y,w,d,h,c,top,base=-.55):
    box(x,y,(h+base)/2,w,d,h-base,c)
    tile(x,y,h+.027,w-.18,d-.18,top)


def parapet(x,y,w,d,h,c=porcelain,rise=.63):
    for s in (-1,1):
        box(x+s*w/2,y,h+rise/2,.34,d+.35,rise,c)
        box(x,y+s*d/2,h+rise/2,w,.34,rise,c)
        box(x+s*w/2,y,h+rise+.046,.48,d+.48,.115,'e3e2db')
        box(x,y+s*d/2,h+rise+.046,w,.48,.115,'e3e2db')


def roof_plant(x,y,z,n=3):
    with material('Metalwork'):
        for u in positions(n*2.2,n):
            box(x+u,y,z+.12,2.08,2.58,.24,'61686b')
            box(x+u,y,z+.77,1.94,2.25,1.16,'c6c8c2')
            for a in (-.51,.51):
                cyl(x+u,y+a,z+1.39,.46,.11,'4a5254',10)
                cyl(x+u,y+a,z+1.46,.16,.065,'8c9493',8)
            for j in range(4):rect(x+u,y-1.14,z+.43+j*.177,1.68,.097,'838c8b')


def paving(x,y,z,w,d,*,pitch=2.4,offset=False,colors=None):
    """Stone flags with staggered joints. No texture dependencies."""
    n,m=max(1,round(w/pitch)),max(1,round(d/(pitch*.59)))
    dx,dy=w/n,d/m
    with material('Granite'):
        box(x,y,z-.33,w,d,.62,'8d8b83')
        for k in range(m):
            stagger=.5 if k%2 and offset else 0
            for i in range(n+int(bool(stagger))):
                a=max(0,i-stagger)
                b=min(n,i+1-stagger)
                tile(x-w/2+dx*(a+b)/2,y-d/2+dy*(k+.5),z,dx*(b-a)-.019,dy-.019,
                     rand.choice(colors or ['c2bfb7','c7c5bc','c9c6bc','c1bdb3','cbc8bf']))


def rail(x1,y1,z1,x2,y2,z2,h=1.04,c=metal,*,spacing=1.84,bars=0):
    """Railing between two points on a walking surface, including sloping flights."""
    n=max(1,ceil(hypot(x1-x2,y1-y2)/spacing))
    def p(t):return x1+(x2-x1)*t,y1+(y2-y1)*t,z1+(z2-z1)*t
    with material('Metalwork'):
        for a in (h,.19 if bars else h*.49):
            beam((x1,y1,z1+a),(x2,y2,z2+a),.076 if a==h else .052,c)
        for i in range(n+1):
            x,y,z=p(i/n)
            box(x,y,z+h/2,.088,.088,h+.036,c)
            if bars and i<n:
                for j in range(bars):
                    x,y,z=p((i+(j+1)/(bars+1))/n)
                    box(x,y,z+(h+.19)/2,.039,.039,h-.19,c)


def steps(x,y,z,w,run,rise,n,*,cheek=.31,rails=True,c='bdbbb3'):
    """Flight rises towards +Y."""
    dd,dz=run/n,rise/n
    with material('Granite'):
        for j in range(n):
            t=(j+1)*dz
            box(x,y+dd*(j+.5),z+t*.5-.04,w,dd,t+.08,c)
            rect(x,y+dd*j-.012,z+t-.045,w,.042,'e6e3d8')
        for s in (-1,1):
            u=x+s*(w*.5+cheek/2)
            if cheek:
                with frame(u,y):
                    prism_points=[(-cheek/2,0), (cheek/2,0),(cheek/2,run),(-cheek/2,run)]
                    verts=[(a,b,z-.22) for a,b in prism_points]+[(a,b,z+.21+rise*b/run) for a,b in prism_points]
                    shape(verts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'d8d6ca')
            if rails:rail(u,y,z+.18,u,y+run,z+rise+.18,c='9ea9ac')

def oval(x,y,z,a,b,c,col,n=9,m=5):
    """Ringed ellipsoid with summit caps."""
    vs=[(x,y,z-c)]
    for j in range(1,m):
        r=pi*j/m
        vs.extend((x+u,y+v,z-c*cos(r)) for u,v in ring(0,0,a*sin(r),n,b*sin(r)))
    vs.append((x,y,z+c))
    fs=[]
    for j in range(n):
        v,w=j+1,(j+1)%n+1
        fs.append((0,w,v))
        for i in range(m-2):
            fs.append((v,w,w+n,v+n))
            v+=n
            w+=n
        fs.append((v,w,len(vs)-1))
    shape(vs,fs,col)


def hedge(x,y,z,w,d,h=.8,*,border=True):
    if border:box(x,y,z+.09,w+.32,d+.32,.2,'aba598')
    with material('Foliage'):
        box(x,y,z+h*.5,w,d,h*.89,'496536')
        for u in positions(w,max(1,ceil(w/1.2))):
            for v in positions(d,max(1,ceil(d/1.2))):
                oval(x+u,y+v,z+h*.83,min(w*.59,.85),min(d*.61,.84),h*rand.uniform(.28,.45),
                     rand.choice(['637f3f','748f47','577638','7e9945','6a883f']),6,3)


def topiary(x,y,z,r=1):
    with material('Foliage'):
        cyl(x,y,z+r*.7,.092,1.4*r,'544933',7)
        for k,(w,h) in enumerate([(1,.72),(.77,1.26),(.52,1.88)]):
            oval(x,y,z+r*h,r*w,r*w,r*.43,('3d5e37','4a703c','65833e')[k],10,5)


def streetlight(x,y,z,h=5.9,reach=1):
    with material('Metalwork'):
        cyl(x,y,z+.28,.157,.56,'535b61',8)
        cyl(x,y,z+h*.455,.085,h*.91,'d5d4cc',8)
        p=(x,y,z+h*.89)
        for i in range(1,6):
            t=i/5
            q=(x+reach*t*t,y,z+h*(.89+.19*t-.08*t*t))
            beam(p,q,.113,'c3c8c6')
            p=q
        box(x+reach,y,z+h,.65,.31,.115,'758489')
        box(x+reach,y,z+h-.07,.54,.24,.05,'fff3d2')


def limb(start,end,sections,colour,n=6):
    """Faceted joint-to-joint sweep. Radii interpolate along the limb."""
    dx,dy,dz=(b-a for a,b in zip(start,end))
    d=hypot(dx,dy,dz)
    if d<1e-5:return
    # Use an axis perpendicular to the sagittal plane as the first ring axis.
    h=hypot(dy,dz)
    u=(0,dz/h,-dy/h) if h>1e-6 else (0,1,0)
    v=((dy*u[2]-dz*u[1])/d,-dx*u[2]/d,dx*u[1]/d)
    points=[]
    for t,r in sections:
        for a,b in ring(0,0,r,n):
            points.append(tuple(start[i]+t*(end[i]-start[i])+a*u[i]+b*v[i] for i in range(3)))
    faces=[tuple(reversed(range(n))),tuple(range(len(points)-n,len(points)))]
    for offset in range(0,len(points)-n,n):
        for j in range(n):
            p,q=offset+j,offset+(j+1)%n
            faces.append((p,q,q+n,p+n))
    shape(points,faces,colour)


def basketball_ball(x,y,z,r=.122):
    oval(x,y,z,r,r,r,'c05a26',12,7)
    # Thin equator and two meridians make the bounce readable from the stands.
    for axis in range(3):
        loop=[]
        for a,b in ring(0,0,r*.988,19):
            p=[x,y,z]
            p[axis]+=a;p[(axis+1)%3]+=b
            loop.append(tuple(p))
        for a,b in zip(loop,loop[1:]+loop[:1]):beam(a,b,.009,'5a3928')


def student(x,y,z,a=0,*,sport=False,pose=None):
    """Low-detail pedestrians in mid-stride, runners and players, facing -Y."""
    scale=rand.uniform(.91,1.075)
    cloth=rand.choice(['e9cda4','687d92','e0ebdd','393e57','dad2c1','bd6456','df9d3c','468880','879da1'])
    trousers=rand.choice(['314152','324455','4a4b49','575866','697685'])
    skin=rand.choice(['d0a185','dfb292','dcb296'])
    motion=Random(int(x*23139)+int(y*5812))
    phase=motion.choice([-1,1])
    hair=motion.choice(['282728','3b312d','333033','282629'])
    with frame(x,y,a):
        def pt(u,v,h):return u*scale,v*scale,z+h*scale
        stride=rand.uniform(.16,.32) if not sport else rand.uniform(.29,.44)
        lean=-motion.uniform(.052,.136) if sport else -.023
        hip_h=.878 if sport else .924
        if pose=='guard':hip_h=.793
        gap=.267 if pose=='guard' else .099
        for s in (-1,1):
            k=s*phase
            # Intersect two leg segments in the sagittal plane. Keep one sole planted.
            step=0 if pose=='guard' else k*stride
            lift=0 if k<0 or pose=='guard' else motion.uniform(.18,.34) if sport else .053
            foot=.089+lift
            reach=hypot(step,foot-hip_h)
            bend=max(0,.455**2-(reach/2)**2)**.5/reach
            hip=pt(s*.09,0,hip_h)
            knee=pt(s*(gap+.104)/2,step/2+(foot-hip_h)*bend,(hip_h+foot)/2-step*bend)
            ankle=pt(s*gap,step,foot)
            limb(hip,knee,[(-.1,.099),(.32,.1),(1.1,.074)],trousers)
            limb(knee,ankle,[(-.072,.06),(.34,.069),(.998,.044)],skin if sport else trousers)
            if sport:limb(knee,ankle,[(.705,.057),(.991,.048)],'e9e3d6')
            oval(*pt(s*gap,step-.056,foot-.027),.072,.14,.067,'e8e0cd',7,4)
            oval(*pt(s*gap,step-.066,foot-.068),.075,.146,.022,'f8f6ef',7,3)
            # Counter-swing the two arms, with a lower dribbling or wider defensive pose.
            shoulder=pt(s*.174,lean,hip_h+.432)
            elbow=pt(s*.226,lean-k*stride*.56+.017,hip_h+.184)
            hand=pt(s*.216,lean-k*stride*.59-(.215 if sport else .106),hip_h+(.27 if sport else -.046))
            if pose=='guard':
                elbow,hand=pt(s*.41,-.091,hip_h+.317),pt(s*.6,-.171,hip_h+.469)
            if pose=='drive' and s>0:
                elbow,hand=pt(.282,-.168,1.046),pt(.378,-.32,.866)
                basketball_ball(*pt(.379,-.321,.619),.122)
            if pose=='shot':
                elbow,hand=pt(s*.192,-.332,1.489),pt(s*.088,-.365,1.756)
            limb(shoulder,elbow,[(-.14,.066),(.124,.087),(.62,.073)],cloth)
            limb(shoulder,elbow,[(.56,.064),(1.12,.051)],skin if sport else cloth)
            limb(elbow,hand,[(-.09,.05),(.175,.058),(.94,.036)],skin if sport else cloth)
            oval(*hand,.049,.053,.069,skin,5,3)
        if pose=='shot':basketball_ball(*pt(0,-.429,1.854))
        # Slight forward lean through the spine and a separate collar.
        levels=[(-.037,.183,.131),(.13,.161,.116),(.388,.214,.132),(.469,.165,.105),(.495,.079,.078)]
        vs=[pt(dx,dy+lean*h/.432,hip_h+h)
            for h,rx,ry in levels for dx,dy in ring(0,0,rx,8,ry)]
        fs=[(i*8+k,i*8+(k+1)%8,(i+1)*8+(k+1)%8,(i+1)*8+k)
            for i in range(len(levels)-1) for k in range(8)]
        shape(vs,fs+[tuple(reversed(range(8))),tuple(range(len(vs)-8,len(vs)))],cloth)
        cyl(*pt(0,lean,hip_h+.52),.065,.143,skin,7)
        oval(*pt(0,lean-.023,hip_h+.674),.119,.138,.156,skin,8,5)
        oval(*pt(0,lean+.005,hip_h+.752),.135,.162,.113,hair,8,5)
        oval(*pt(0,lean+.074,hip_h+.684),.12,.084,.119,hair,7,4)
        if motion.random()<.32:
            oval(*pt(0,lean+.171,hip_h+.708),.069,.078,.09,hair,6,4)
            limb(pt(0,lean+.177,hip_h+.679),pt(0,lean+.26,hip_h+.51),[(0,.046),(.78,.064),(1,.048)],hair)
        if not sport and rand.random()<.65:
            oval(*pt(0,lean+.165,hip_h+.235),.157,.097,.217,'414956',8,5)
            for s in (-1,1):
                beam(pt(.121*s,.113,hip_h+.29),pt(.135*s,-.012,hip_h+.473),.044,'43484e')
                beam(pt(.135*s,-.012,hip_h+.473),pt(.13*s,-.13,hip_h+.312),.034,'43484e')


def bicycle(x,y,z,a=0):
    """Small shared cycles, seen in silhouette beside entrances."""
    col=rand.choice(['dfae3f','cdb64d','48a1a7','52848b','607182'])
    with placement(x,y,z,a):
        for u in (-.56,.56):
            vs=[(u+r*cos(i*tau/14),d,.315+r*sin(i*tau/14)) for i in range(14)
                for d,r in [(-.035,.32),(.035,.32),(.035,.26),(-.035,.26)]]
            fs=[(4*i+j,4*((i+1)%14)+j,4*((i+1)%14)+(j+1)%4,4*i+(j+1)%4)
                for i in range(14) for j in range(4)]
            shape(vs,fs,'303938')
            for i in range(3):
                dx,dz=.272*cos(i*pi/3),.272*sin(i*pi/3)
                beam((u-dx,0,.315-dz),(u+dx,0,.315+dz),.018,'959a94')
        for l,r in [((-.56,.32),(-.11,.29)),((-.11,.29),(.404,.71)),
                    ((-.11,.29),(-.225,.825)),((-.56,.32),(-.2,.69)),
                    ((.56,.32),(.347,1.02))]:
            beam((l[0],0,l[1]),(r[0],0,r[1]),.057,col)
        box(-.23,0,.846,.27,.177,.08,'333638')
        box(.346,0,1.032,.042,.55,.039,'474646')
        box(.612,0,.8,.249,.322,.204,'455456')
