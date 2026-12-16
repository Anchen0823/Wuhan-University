"""The old library and four terraced dormitories on Shizi Hill, local south front at -Y."""
from geom import *

STONE='cbb99e'
EDGE='e1d1b6'
GRAIN='bcad99'
WALL='b5aa98'
GOLD='c69f63'
JADE='267471'
TEAL='358984'
DARK='184748'
RED='693936'
INK='483f38'
ASH='847667'
PAVE='c4bbaa'
SLATE='807b72'

def panel(x,y,z,w,h,color):
    face([(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2,y,z+h/2)],color)

def window(x,y,z,w,h,i=0,framecolor=RED,detail=1):
    """Lattice windows against the local south wall."""
    panel(x,y-.031,z,w+.25,h+.24,EDGE)
    panel(x,y-.051,z,w+.12,h+.12,framecolor)
    c=('324349','495555','303c41','495153','27373c','435259','536465')[i%7]
    with material('Glass'):
        panel(x,y-.074,z,w-.1,h-.1,c)
    if detail:
        panel(x,y-.093,z+.22*h,w-.06,.065,framecolor)
        panel(x,y-.093,z,.064,h-.04,framecolor)
        if detail>1:
            box(x,y-.045,z-h/2-.09,w+.38,.26,.12,STONE)
            panel(x,y-.093,z-.14*h,w-.08,.045,framecolor)
            for j in [-1,1]:
                panel(x+j*.27*w,y-.093,z,.044,h-.04,framecolor)

def coursing(x,y,z0,z1,w):
    """Large granite courses; a few offsets to break up monolithic surfaces."""
    for j in range(int((z1-z0)/1.18)):
        z=z0+1.18*(j+.5)
        panel(x,y-.012,z,w,.026,'908576')

def brackets(w,y,z,count):
    for i in range(count):
        x=w*((i+.5)/count-.5)
        box(x,y,z-.81,.31,.42,.28,GRAIN)
        box(x,y-.11,z-.56,.66,.64,.19,EDGE)
        box(x,y-.32,z-.32,.34,.86,.27,ASH)
        box(x,y-.43,z-.16,.84,.35,.11,STONE)

def ridge(path,w=.23,color=GRAIN):
    for a,b in zip(path,path[1:]):
        beam(a,b,w,color)

def tiles(p,q,r,s,n,hue=0):
    """A ruled patch with raised ceramic courses; p,q are the dripline."""
    pts=[]; f=[]; cs=[]
    palette=(JADE,TEAL,'3d8b82','216965','388380','2c7976') if hue==0 else ('225a54','2f7266','398577','236063','35766f','296760')
    for j in range(2*n+1):
        t=j/(2*n)
        for a,b in ((p,q),(r,s)):
            pts.append(tuple(a[k]*(1-t)+b[k]*t+(.04 if j%2 and k==2 else 0) for k in range(3)))
        if j:
            v=j*2
            f.append((v-2,v,v+1,v-1))
            cs.append(palette[(j*5+j//7)%6])
    shape(pts,f,cs)

def xieshan(w,d,z,h,sweep=.72,hue=0):
    """Curved hip-and-gable roof with ridge along X. Dormitory roofs rise more sharply."""
    a,b=w/2,d/2
    g=a-min(b*.52,2.6)
    k=.47
    def ht(t):
        return z+h*(.22*t+.78*t**2)
    def coord(u,t):
        half=a-(a-g)*min(t/k,1)
        return u*half,-b*(1-t),ht(t)+sweep*abs(u)**5*max(1-t/k,0)**3
    with material('Tile'):
        for rot in [0,pi]:
            with frame(0,0,rot):
                intervals=[0,.17,.34,k,.64,.82,1]
                width=[-1,-.88,-.68,-.41,0,.41,.68,.88,1]
                for l,r in zip(width,width[1:]):
                    for u,v in zip(intervals,intervals[1:]):
                        tiles(coord(l,u),coord(r,u),coord(l,v),coord(r,v),max(1,round(a*(r-l)/.36)),hue)
                    p,q=coord(l,0),coord(r,0)
                    beam(p,q,.22,DARK)
                    beam((*p[:2],p[2]-.155),(*q[:2],q[2]-.155),.12,ASH)
                    face([(0,0,z-.2),(*q[:2],q[2]-.17),(*p[:2],p[2]-.17)],INK)
                for j in (-1,1):
                    path=[coord(j,t) for t in intervals]
                    ridge(path,.245)
                    x,y,u=path[0]
                    beam((x,y,u),(x+j*.21,y-.19,u+.42),.19,STONE)
                    for i in range(1,5):
                        x,y,u=coord(j,.046*i)
                        box(x,y,u+.15,.16,.16,.29,STONE)
            with frame(0,0,rot+pi/2):
                def side(u,t):
                    return u*b*(1-t),-a+(a-g)*(t/k),ht(t)+sweep*abs(u)**5*max(1-t/k,0)**3
                for l,r in zip(width,width[1:]):
                    for u,v in zip(intervals[:3],intervals[1:4]):
                        tiles(side(l,u),side(r,u),side(l,v),side(r,v),max(1,round(b*(r-l)/.36)),hue)
                    p,q=side(l,0),side(r,0)
                    beam(p,q,.22,DARK)
                    face([(0,0,z-.2),(*q[:2],q[2]-.16),(*p[:2],p[2]-.16)],INK)
                # Gable lattice and ceramic verge.
                outline=[(j*b*(1-u),-g,ht(u)) for j,ts in ((-1,intervals[3:]),(1,intervals[-2:2:-1])) for u in ts]
                face(list(reversed(outline)),STONE)
                wid=b*(1-k)*.67
                lo=ht(k)+.14
                peak=ht(1)-.53
                face([(-wid,-g-.024,lo),(wid,-g-.024,lo),(0,-g-.024,peak)],INK)
                for i in range(-4,5):
                    hh=(peak-lo)*(1-abs(i)/5)
                    panel(wid*i/5,-g-.048,lo+hh/2,.085,hh,EDGE)
                for i in range(1,4):
                    panel(0,-g-.05,lo+(peak-lo)*i/4,2*wid*(1-i/4),.085,EDGE)
                box(0,-g-.13,z+h+.28,.36,.35,.75,STONE)
                beam((0,-g-.09,z+h+.31),(0,-g+.33,z+h+.61),.27,EDGE)
        box(0,0,z+h+.12,g*2,.34,.39,GRAIN)
        box(0,0,z+h+.36,g*2,.37,.1,EDGE)

def stair(x,start,end,z0,z1,n,w,rails=False):
    tread=(end-start)/n
    rise=(z1-z0)/n
    for i in range(n):
        top=z0+rise*(i+1)
        box(x,start+(i+.5)*tread,top-.18,w,tread+.002,.36,('bcb09c','c5baa6','bdb39f')[i%3])
        panel(x,start+i*tread-.015,top-rise/2,w,rise,ASH)
    if rails:
        for j in (-1,1):
            xx=x+j*w/2
            beam((xx,start,z0+.13),(xx,end,z1+.13),.41,STONE)
            beam((xx,start,z0+.38),(xx,end,z1+.38),.18,EDGE)

def arch(r,y,z,depth,cap):
    """Circular vault in the gate tower. Wall spans over a real through opening."""
    n=22
    for i in range(n):
        a=i*pi/n
        b=(i+1)*pi/n
        x1,z1=r*cos(a),z+r*sin(a)
        x2,z2=r*cos(b),z+r*sin(b)
        f=[(x1,y,z1),(x2,y,z2),(x2,y+depth,z2),(x1,y+depth,z1)]
        face(f,'786e60')
        for d,j in ((y,-1),(y+depth,1)):
            p=[(x2,d,z2),(x1,d,z1),(x1,d,cap),(x2,d,cap)]
            face(p if j<0 else p[::-1],GRAIN)
            def q(t,radius):
                return (radius*cos(t),d+j*.09,z+radius*sin(t))
            p=[q(a,r),q(a,r+.49),q(b,r+.49),q(b,r)]
            face(p if j<0 else p[::-1],(STONE,'b9ab94','cfc1aa')[i%3])
            beam(q(a,r+.52),q(b,r+.52),.13,EDGE)
    for j in (-1,1):
        for d in [y-.08,y+depth+.08]:
            box(j*(r+.25),d,(z-16)/2,.48,.21,16+z,STONE)
            box(j*(r+.22),d,z,.83,.42,.32,EDGE)
        box(j*r,y+depth/2,(z-16)/2,.06,depth,16+z,ASH)
    for d in (y-.13,y+depth+.13):
        box(0,d,z+r+.36,.68,.27,.7,STONE)
        box(0,d,z+r+.38,.46,.33,.46,EDGE,pi/4)
        for j in (-1,1):
            # A pair of scrolling mouldings over the springing points.
            q=[]
            for i in range(16):
                t=i*.47
                x=j*(r+.23+(.015+.028*i)*cos(t))
                h=z+.03+(.015+.028*i)*sin(t)
                q.append((x,d+(.07 if d>y else -.07),h))
            ridge(q,.1,GRAIN)

def gateway():
    r=2.75
    arch(r,-87,-7.3,8.6,0)
    for j in [-1,1]:
        box(j*(r+3.94),-82.7,-8.9,7.88,8.6,17.8,WALL)
        # Stairwell returns and the capstone that wraps each tower.
        box(j*(r+3.95),-82.69,.07,7.92,8.74,.18,EDGE)
        box(j*(r+3.94),-86.96,-14.55,7.92,.36,2.9,GRAIN)
        box(j*(r+.82),-87.04,-8,.37,.36,15.97,GRAIN)
        for i in range(4):
            window(j*6.88,-87,-11.63+3.12*i,1.03,1.72,i,detail=2)
        for i in range(12):
            for k in range(4):
                x=j*(r+1.0+1.78*k+.69*(i%2))
                if abs(x-6.88*j)>.87:
                    panel(x,-87.014,-15.04+i*1.18,.03,1.16,'a29685')
        # Carved parapet frieze.
        for i in range(12):
            x=j*(.46+i*.875)
            panel(x,-87.028,-.43,.78,.59,GRAIN)
            panel(x,-87.052,-.43,.67,.48,STONE)
            key=[(x-.18,-87.08,-.43),(x,-87.08,-.59),
                 (x+.18,-87.08,-.43),(x,-87.08,-.27)]
            face(key,EDGE)
        box(5.32*j,-87.06,-.08,10.64,.21,.12,EDGE)
        box(5.32*j,-87.04,-.78,10.64,.17,.08,GRAIN)
        window(j*1.67,-87,-2, .74,1.68,5,detail=2)
        with frame(0,-78.4,pi):
            window(j*1.67,0,-2,.74,1.5,6)
        coursing(j*(r+3.94),-87,-16,0,7.88)
        for i in range(4):
            y=-74.95+6.86*i
            top=-9.48+i*2.78
            with frame(j*r,y,-pi/2*j):
                box(0,3.89,-8.7,6.87,7.78,17.4,WALL)
                if i<3:
                    box(0,-.012,top+.98,1.5,.14,2.14,INK)
                    for s in (-1,1):
                        box(.79*s,-.07,top+.98,.12,.26,2.19,GRAIN)
                        beam((.74*s,-.17,top+1.73),(.44*s,-.17,top+2.04),.14,STONE)
                    if i<2:
                        box(2.63,-.12,top+2.4,.26,.35,.99,INK)
                        box(2.63,-.15,top+2.4,.28,.39,.78,EDGE)
                    for row in range(11):
                        panel(-2.19,-.017,-3.48-row*.19,2.46,.025,'8b8379')
                    box(-1.05,-.04,top+.34,.24,.15,.7,ASH)
                    box(0,-.1,top+2.13,1.82,.21,.2,STONE)
                    window(2.5,0,top+1.4,1.02,1.6,i)
                if i==0:
                    window(2.5,0,-5.3,1.02,1.65,3)
                window(0,0,-1.96,1.09,1.7,0)
                box(0,.91,.4,6.87,1.28,.85,WALL)
                box(0,1.17,.85,6.89,.84,.12,EDGE)
        # Dripline over the stairwell windows.
        with frame(j*r,-66,-pi/2*j):
            with material('Tile'):
                tiles((-12,-.46,.22),(12,-.46,.22),(-12,1.32,1.01),(12,1.32,1.01),65)
                box(0,-.46,.2,24.03,.14,.12,DARK)
                box(0,1.32,1.02,24,.24,.17,STONE)
        for i in range(5):
            box(j*(r+.35),-78.55+i*6.73,.47,.71,.69,1.08,GRAIN)
    box(0,-82.74,.2,13.3,8.5,.64,GRAIN)
    box(0,-82.74,2.0,12.96,8.16,3.45,STONE)
    for rot in (0,pi):
        with frame(0,-82.74,rot):
            for i in range(5):
                window((i-2)*2.43,-4.08,1.89,2.1,2.21,i,detail=2)
            box(0,-4.09,3.28,13.3,.44,.28,EDGE)
            brackets(13.2,-4.14,4,11)
            box(0,-4.31,3.54,1.13,.18,.54,GRAIN)
        with frame(0,-82.74,rot+pi/2):
            for i in (-1,1):
                box(i*2.26,-6.44,1.49,1.37,.06,2.54,INK)
            brackets(8.2,-6.54,4,7)
    with frame(0,-82.74):
        xieshan(16.72,11.54,4,3.95,1.09)
    for j in (-1,1):
        box(8.55*j,-86.87,.57,3.94,.36,.88,WALL)
        box(8.55*j,-86.87,1.04,4.03,.43,.13,EDGE)
    # 95 exposed risers between the avenue and the reading terrace.
    y=-91.33
    low=-15.885
    delta=15.925/5
    for i in range(5):
        stair(0,y,y+6.24,low,low+delta,19,2*r-.02,i==0)
        y+=6.24;low+=delta
        box(0,y+1.035,low-.42,2*r,2.08,.84,PAVE)
        y+=2.07
    box(0,-87.21,-15.67,2*r,.25,1.86,WALL)

def dorm(mid,w,left=False,right=False):
    with frame(mid,0):
        for i,(south,north,levels) in enumerate(((-85.1,-77.55,3),(-72.38,-66.12,2),(-59.61,-50.92,1))):
            ys=(south+north)*.5
            d=north-south
            box(0,ys,-8.84,w,d,17.65,WALL)
            box(0,ys,-.07,w+.07,d+.07,.18,PAVE)
            box(0,north-.1,.34,w,.23,.74,WALL)
            box(0,north-.1,.73,w,.32,.105,EDGE)
            for j in range(levels):
                z=-2.66-3.62*j
                panel(0,south-.028,z,w-.05,3.08,('ac9c87','a19484','b4a48c')[j])
                box(0,south,z+1.65,w,.32,.21,STONE)
                for k in range(10):
                    x=(k-4.5)*w/10
                    window(x,south-.027,z,1.55,2.06,k+5*i+4*j,detail=2 if i==0 else 1)
                    if k<9:
                        box(x+.05*w,south-.052,z,.38,.24,3.53,GRAIN)
                if i<2:
                    with frame(0,north,pi):
                        panel(0,-.016,z,w,2.9,SLATE)
                        for k in range(10):
                            x=(k-4.5)*w/10
                            window(x,0,z,1.48,2.04,4+k,detail=0)
                            box(x+.05*w,-.186,z,.18,.42,3.59,STONE)
                        box(0,-.26,z-.95,w,.53,.79,WALL)
                        box(0,-.28,z-.51,w,.61,.11,EDGE)
            if i==0:
                # Quilts hung from some of the inward-facing upper galleries.
                cloths=['d6ccae','e2cbbe','afc7c2','d1b1a6','be877c','efe1c8']
                for k in range(10):
                    index=(k*5+int(mid))%11
                    if index<len(cloths):
                        x=(k-4.5)*w/10
                        clr=cloths[index]
                        box(x,north+.26,-2.99,1.65,.83,.08,clr)
                        box(x,north+.66,-3.44,1.65,.08,.91,clr)
                        if index%2:
                            box(x,north+.66,-3.71,1.65,.1,.08,'a37670')
            if i>0:
                box(0,south+.11,.25,w,.3,.55,WALL)
                box(0,south+.11,.55,w,.36,.085,EDGE)
            else:
                box(0,south,-13.8,w,.47,4.25,GRAIN)
                box(0,south,-11.6,w,.6,.16,EDGE)
                for t in range(5):
                    panel(0,south-.25,-12.17-.77*t,w,.036,'9b8b78')
                    for k in range(13):
                        panel(w*((k+.68+.2*(t%2))/13-.5),south-.25,-12.55-.77*t,.04,.75,'9f917f')
                with material('Tile'):
                    for j in range(3):
                        def p(x,t):
                            return x,south-.74+3.14*t,-1.09+1.67*(.4*t+.6*t*t)
                        a,b=j/3,(j+1)/3
                        tiles(p(-w/2,a),p(w/2,a),p(-w/2,b),p(w/2,b),100)
                    for sign in (-1,1):
                        x=sign*w*.5
                        ridge([p(x,t/3) for t in range(4)],.17,GRAIN)
                    box(0,south+2.38,.62,w,.26,.29,STONE)
                    box(0,south+2.44,.24,w,.22,.58,GRAIN)
                    box(0,south-.71,-1.14,w,.19,.13,DARK)
        for i,(a,b) in enumerate([(-77.55,-72.38),(-66.12,-59.61)]):
            box(0,(a+b)/2,-15+i*3,w,b-a,13.1,SLATE)
        for j,flag in [(-1,left),(1,right)]:
            if flag:
                x=j*(w/2+3.98)
                box(x,-68.9,-8.78,8.03,36.2,17.58,WALL)
                box(x,-68.9,.37, .3,36.2,.74,GRAIN)
                box(x,-86.83,.38,8.0,.34,.76,GRAIN)
                for i in range(5):
                    window(x,-87,-14.65+i*3.12,1.11,1.8,i,detail=2)
                with frame(x,-68.9,j*pi/2):
                    for i in range(8):
                        for t in range(4):
                            window((i-3.5)*4.09,-4.015,-2.49-3.6*t,1.18,1.85,i+t)

def crown():
    """Reading room lantern with an octagonal drum and four intersecting gables."""
    a,b=9.48,5.61
    outline=[(-b,-a),(b,-a),(a,-b),(a,b),(b,a),(-b,a),(-a,b),(-a,-b)]
    def octagon(z0,z1,scale,c):
        prism([(u*scale,v*scale) for u,v in outline],z0,z1,c)
    octagon(14.6,22.14,1,STONE)
    octagon(15.2,15.66,1.066,GRAIN)
    octagon(18.39,18.61,1.013,EDGE)
    octagon(20.2,20.45,1.021,GRAIN)
    octagon(21.16,21.43,1.054,EDGE)
    octagon(21.55,22.31,1.096,INK)
    for i,((x1,y1),(x2,y2)) in enumerate(zip(outline,outline[1:]+outline[:1])):
        w=hypot(x2-x1,y2-y1)
        n=2 if i%2 else 5
        with frame((x1+x2)*.5,(y1+y2)*.5,atan2(y2-y1,x2-x1)):
            for j in range(n):
                x=w*((j+.5)/n-.5)
                window(x,0,19.41,w/n-.49,1.14,j,ASH)
                box(x-w/n*.5,-.1,19.5,.37,.31,1.98,EDGE)
                box(x,-.057,20.81,w/n-.18,.14,.32,GRAIN)
            for j in range(3):
                window(1.16*(j-1),0,17.04,.94,.44,j,INK,0)
            brackets(w,-.51,22.19,n*2)
    z=22.25
    def main(u,t):
        return (u*(6.4-3.5*t),-11.0+8.1*t,z+4.84*(.16*t+.84*t*t)+.79*abs(u)**4*max(0,1-t/.39)**2)
    t0=.28
    def chamfer(u,t):
        x,y,h=main(1,t)
        return x+(-y-x)*u,y+(-x-y)*u,h-.32*(1-(2*u-1)**2)*(1-t/t0)
    def peak(u,t):
        x,y,h=chamfer(u,t0)
        t=(t-t0)/(1-t0)
        return x*(1-t)+t*7.076,y*(1-t)-t*7.076,h+(z+5.17-h)*t
    def diag(t):
        x,y,h=main(1,t)
        return -y,-x,h
    ts=[0,.095,.19,t0,.41,.53,.65,.77,.89,1]
    with material('Tile'):
        for i in range(4):
            with frame(0,0,i*pi/2):
                for j in range(8):
                    l,r=j*.25-1,j*.25-.75
                    for t,v in zip(ts,ts[1:]):
                        tiles(main(l,t),main(r,t),main(l,v),main(r,v),4,1)
                    p,q=main(l,0),main(r,0)
                    beam(p,q,.26,DARK)
                    face([(0,0,z-.17),(*q[:2],q[2]-.1),(*p[:2],p[2]-.1)],INK)
                for j in range(4):
                    l,r=j*.25,j*.25+.25
                    for t,v in zip(ts[:3],ts[1:4]):
                        tiles(chamfer(l,t),chamfer(r,t),chamfer(l,v),chamfer(r,v),5,1)
                    p,q=chamfer(l,0),chamfer(r,0)
                    beam(p,q,.23,DARK)
                    face([(0,0,z-.17),(*q[:2],q[2]-.1),(*p[:2],p[2]-.1)],INK)
                for j in [0,1]:
                    path=[chamfer(j,t) for t in ts[:4]]+[peak(j,t) for t in ts[4:]]
                    ridge(path,.26,GRAIN)
                    for n in range(5):
                        x,y,h=chamfer(j,.046*n)
                        box(x,y,h+.19,.17,.21,.36 if n else .7,EDGE)
                for t,v in zip(ts[3:],ts[4:]):
                    if t==t0:
                        face([main(1,t),peak(0,v),main(1,v)],JADE)
                        face([diag(t),diag(v),peak(1,v)],JADE)
                    else:
                        tiles(main(1,t),peak(0,t),main(1,v),peak(0,v),8,1)
                        tiles(peak(1,t),diag(t),peak(1,v),diag(v),8,1)
                face([peak(0,t0),peak(1,t0),peak(0,1)],STONE)
                with frame(7.076,-7.076,pi/4):
                    base=peak(0,t0)[2]+.22
                    hh=z+4.66-base
                    face([(-2.07,-.014,base),(2.07,-.014,base),(0,-.014,base+hh)],INK)
                    for j in range(-5,6):
                        h=hh*(1-abs(j)/6)
                        panel(j*.345,-.037,base+h/2,.095,h,EDGE)
                    for j in range(1,7):
                        panel(0,-.049,base+hh*j/7,4.14*(1-j/7),.096,EDGE)
                    box(0,-.06,z+5.31,.39,.38,.85,GRAIN)
                    box(0,.24,z+5.35,.41,.4,.57,EDGE)
                beam(peak(0,1),(2.9,-2.9,z+4.84),.35,GRAIN)
                beam((2.9,-2.9,z+4.84),(0,0,z+4.94),.35,GRAIN)
        box(0,0,z+4.74,5.8,5.8,.2,JADE)
    # A stack of seven rings above the glazed roof.
    for r,level,h,c in [(.89,4.99,.33,GRAIN),(.64,5.24,.22,EDGE),(.38,6.02,1.57,'856b44'),(.44,6.99,.44,GOLD),(.22,7.28,.29,'927746')]:
        cyl(0,0,z+level,r,h,c)
    for i in range(7):
        cyl(0,0,z+5.42+i*.2,.44+i*.017,.1,'dfbf80')

def pier(x,y,z0,z1,w=.62):
    box(x,y,(z0+z1)/2,w,w,z1-z0,STONE)
    box(x,y,z0+.31,w+.25,w+.26,.62,GRAIN)
    box(x,y,z0+.68,w+.31,w+.33,.13,EDGE)
    box(x,y,z1-.62,w+.19,w+.18,.45,GRAIN)
    box(x,y,z1-.32,w+.42,w+.41,.22,EDGE)
    box(x,y,z1-.11,w+.62,w+.6,.21,STONE)

def wing(w,d,front):
    # The southern annexes are a single tall reading room, the book stacks have more floors.
    z=11.87 if front else 11.65
    box(0,0,(z-2.8)/2,w,d,z+2.8,STONE)
    box(0,0,.56,w+.49,d+.53,2.82,GRAIN)
    box(0,0,2.08,w+.74,d+.79,.28,EDGE)
    box(0,0,z-1.38,w+.38,d+.42,.34,EDGE)
    box(0,0,z-.24,w+.61,d+.58,.34,ASH)
    for i in range(4):
        breadth,depth=(d,w) if i%2 else (w,d)
        y=-depth/2
        with frame(0,0,i*pi/2):
            if front and i==0 or not front and i==2:
                for j in (-1,1):
                    for pos in (breadth/2-.46,breadth/2-1.44):
                        pier(j*pos,y-.18,1.03,10.78,.72)
                area=breadth-4.03
                n=3 if front else 5
                for j in range(n):
                    x=area*((j+.5)/n-.5)
                    for v,(height,z0) in enumerate(((3.32,4.62),(1.65,7.44),(.77,9.55))):
                        window(x,y,z0,area/n-.24,height,j+v,ASH,2)
                box(0,y-.21,8.65,area+.36,.48,.37,EDGE)
                box(0,y-.16,2.62,area+.36,.37,.4,GRAIN)
                for j in range(7):
                    box((j-3)*area/7,y-.37,8.64,.58,.22,.3,GRAIN)
            else:
                n=5 if front else 6
                for j in range(n):
                    x=(breadth-2.08)*((j+.5)/n-.5)
                    w0=(breadth-2.08)/n-.58
                    for l in range(3):
                        window(x,y,3.78+l*2.64,w0,2.05,j*2+l,ASH,1)
                    if not front:
                        window(x,y-.28,.86,w0,1.1,j,ASH,0)
                for j in [-1,1]:
                    pier(j*(breadth/2-.49),y,1.19,10.82,.66)
            brackets(breadth,y-.34,z,11)
    with frame(0,0,pi/2):
        xieshan(d+3.27,w+3.02,z,4.13 if front else 4.25,.64,1)

def library():
    group('樱顶 · 老图书馆 门廊与阅览室')
    box(0,-1.15,6.35,27,15.4,17.2,STONE)
    box(0,-11.64,5.01,21.3,9.56,12.13,STONE)
    box(0,8.73,5.97,21,11.72,17.84,STONE)
    for j in [-1,1]:
        with frame(j*15,-13):
            wing(10,14,True)
        with frame(j*18.12,10.5):
            wing(16.76,15,False)
        with frame(j*13.5,-1.49,j*pi/2):
            for k in range(4):
                for idx in range(3):
                    window((k-1.5)*2.07,0,3.75+idx*3.24,1.39,2.54,k+idx,INK,1)
    box(0,-18.36,1.03,20.34,4.65,3.21,GRAIN)
    box(0,-18.36,2.75,20.6,4.84,.25,EDGE)
    for i in (-1,0,1):
        x=i*6.21
        stair(x,-26.65,-20.74,.055,2.85,17,5.59,True)
        box(x,-16.5,6.28,6.26,.22,7.11,INK)
        for j in (-1,0,1):
            window(x+j*1.38,-16.66,4.99,1.25,3.84,i+j,RED,2)
        panel(x,-16.72,7.67,4.69,.89,'392e24')
        for j in (-1,1):
            beam((x+j*1.75,-20.1,9.23),(x+j*2.72,-20.1,8.19),.27,GRAIN)
            box(x+j*2.16,-20.14,8.98,.82,.29,.39,STONE)
        box(x,-20.12,9.43,6.21,.86,.52,GRAIN)
        box(x,-20.36,9.46,6.12,.56,.24,EDGE)
        box(x,-20.12,10.34,6.21,.78,1.21,STONE)
        for m in range(6):
            panel(x+(m-2.5)*.92,-20.54,10.16,.75,.35,ASH)
    for i in (-1.5,-.5,.5,1.5):
        for j in [-1,1]:
            pier(i*6.21+j*.38,-20.08,2.86,9.5,.53)
    # Gilt inscription at the centre of the portico.
    box(0,-20.63,9.93,3.04,.18,1.18,ASH)
    box(0,-20.75,9.93,2.84,.12,1.03,INK)
    letter('圖 書 館',0,-20.841,9.94,.72,'d6b37c')
    brackets(20.24,-20.41,11.73,16)
    box(0,-18.09,11.29,20.4,4.85,.64,INK)
    with frame(0,-12.58):
        xieshan(26.72,18.26,11.76,4.89,.44,1)
    group('樱顶 · 老图书馆 北侧书库')
    with frame(0,14.59,pi):
        stair(0,-4.58,-1.43,.053,1.92,11,5.21,True)
        box(0,-.62,.56,15.65,1.63,2.71,GRAIN)
        box(0,-.67,6.07,13.58,.22,8.39,ASH)
        for i in range(7):
            for j in range(4):
                window((i-3)*1.9,-.85,2.96+j*2.16,1.7,1.89,i+j,ASH,1)
        box(0,-.35,10.92,14,1.53,.54,GRAIN)
        for t in range(8):
            window((t-3.5)*1.76,0,13.31,1.37,.7,t,INK,0)
    group('樱顶 · 老图书馆 八角塔楼')
    box(0,3.67,14.85,27.44,22.11,.56,GRAIN)
    for i in range(4):
        with frame(0,3.67,pi*i/2):
            w,d=(27.44,22.11) if i%2==0 else (22.11,27.44)
            y=-d*.5
            box(0,y,15.38,w,.42,.87,STONE)
            box(0,y,15.93,w,.49,.24,EDGE)
            for k in range(11):
                x=w*(k-5)/11
                box(x,y,16.08,.34,.47,.64,GRAIN)
                panel(x,y-.24,15.42,1.0,.28,ASH)
            if i%2==0:
                for j in (-1,1):
                    x=j*(w/2-.49)
                    box(x,y,16.5,1.11,1.21,2.86,GRAIN)
                    box(x,y,17.55,1.44,1.44,.24,EDGE)
                    box(x,y,17.89,.86,.88,.42,STONE)
    with frame(0,1.54):
        crown()

def build():
    group('樱顶 · 石坪与平台')
    box(0,-30.1,-.46,96,39.8,.94,PAVE)
    box(-1,-50.57,-.68,216,1.37,1.35,PAVE)
    box(0,0,-.46,58,40.94,.98,PAVE)
    for i in range(23):
        x=(i-11)*4.0
        line([(x,-49.92),(x,-20.62)],.031,.032,GRAIN)
    for i in range(7):
        line([(-47.8,-48+i*4),(47.8,-48+i*4)],.032,.038,GRAIN)
    for i in (-1,1):
        box(i*10.55,-38.28,.065,.52,23.4,.096,EDGE)
    # Low seat walls flanking the processional way.
    for j in (-1,1):
        box(j*23.14,-35.31,.14,24.36,.27,.47,GRAIN)
        box(j*23.14,-35.31,.4,24.55,.35,.11,EDGE)
        for n in range(4):
            x=j*(11.11+7.91*n)
            box(x,-35.31,.31,.56,.55,.72,GRAIN)
            box(x,-35.31,.71,.66,.65,.14,EDGE)
    group('樱园 · 樱花大道北侧步道')
    box(-1,-89,-16.58,216,8.06,1.38,PAVE)
    for i in range(54):
        line([(4*i-107,-93),(4*i-107,-87.15)],-15.865,.039,SLATE)
    box(-1,-92.88,-15.928,216,.35,.19,EDGE)
    for i,x in enumerate((-54,0,55)):
        group('樱园 · '+['西','中','东'][i]+'门楼及石阶')
        with frame(x,0):
            gateway()
    for name,mid,w,l,r in [('四',-82.815,36.37,1,0),('三',-27,32.74,0,0),('二',27.5,33.74,0,0),('一',82.315,33.37,0,1)]:
        group('樱园 · 老斋舍'+name+'舍')
        dorm(mid,w,l,r)
    library()
