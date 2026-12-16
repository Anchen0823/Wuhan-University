"""Old Engineering, 9.12 Field, old Science and Songqing gymnasium.
Metres in a local frame. For each hall the entrance faces local south.
"""
from geom import *

ivory='eadcc4'
lime='d2c5af'
stone='b4ac9f'
slate='787673'
dark='4a4842'
jade='327b78'
tile='2d6c6b'
blue='2c456d'
ridge='b7af91'
steel='708285'
glass='354951'
wood='573931'

def rect(w,d):
    return [(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]

def patch(x,y,z,w,h,c):
    face([(x+i,y,z+j) for i,j in rect(w,h)],c)

def join(p,q,c):
    n=len(p)
    shape(p+q,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],c)

def taper(z,w,d,h,w1,d1,c):
    p=[(x,y,z) for x,y in rect(w,d)]
    q=[(x,y,z+h) for x,y in rect(w1,d1)]
    join(p,q,c)
    face(q,c)

def row(w,n):
    return [w*((i+.5)/n-.5) for i in range(n)]

def dome(r,h,z,c,courses=8,n=32):
    p=[(x,y,z) for x,y in ring(0,0,r,n)]
    for i in range(1,courses):
        a=i*pi/(2*courses)
        q=[(x,y,z+h*sin(a)) for x,y in ring(0,0,r*cos(a),n)]
        join(p,q,c)
        p=q
    shape(p+[(0,0,z+h)],[(i,(i+1)%n,n) for i in range(n)],c)

def roof(w,d,z,h,top=0,clr=jade,accent=ridge,density=.57,up=.54):
    # Radial hipped panels with raised corners and slightly concave rafters.
    with material('Tile'):
        for k in range(4):
            if k%2==0:
                a,b,l,t=w/2,d/2,max(.02,top/2),0
            else:
                a,b,l,t=d/2,w/2,.01,top/2
            with frame(0,0,k*pi/2):
                def point(u,v):
                    return ((a+(l-a)*v)*u,-b+(b-t)*v,
                            z+h*(.57*v+.43*v*v)+up*abs(u)**8*(1-v)**2)
                count=max(10,int(a*2/density))
                pp=[]
                ff=[]
                cc=[]
                for i in range(count+1):
                    u=2*i/count-1
                    for j in range(5):
                        pp.append(point(u,j*.25))
                        if not i or not j: continue
                        f=len(pp)-1
                        ff.append((f-6,f-1,f,f-5))
                        cc.append(clr)
                    if 0 < i < count:
                        # Thin raised rolls on the glazing.
                        roll=[]
                        for j in range(5):
                            x,y,zz=pp[-5+j]
                            roll.extend([(x+dx,y,zz+.035) for dx in [-.042,.042]])
                        shape(roll,[(j,j+1,j+3,j+2) for j in range(0,8,2)],
                              '458b85' if clr==jade else '3c597f' if clr==blue else dark)
                shape(pp,ff,cc)
                for j in range(4):
                    beam(point(1,j/4),point(1,j/4+.25),.25,accent)
                for i in range(count):
                    p,q=pp[5*i],pp[5*i+5]
                    face([(x,y,zz-.4) for x,y,zz in [p,q]]+[q,p],dark)
                    face([(p[0],p[1],p[2]-.4),(p[0]*.81,p[1]*.81,z-.6),
                          (q[0]*.81,q[1]*.81,z-.6),(q[0],q[1],q[2]-.4)],stone)
                beam(point(1,0),(a+.12,-b-.12,z+up+.45),.29,accent)
        if top:
            box(0,0,z+h,top+.65,.37,.39,accent)
            for s in (-1,1):
                beam((s*top/2,0,z+h),(s*(top/2+.36),0,z+h+.56),.36,accent)

def panes(x,y,z,w,h,cols=2,rows=3,c=steel):
    patch(x,y-.025,z,w+.18,h+.19,dark)
    with material('Glass'):
        patch(x,y-.075,z,w,h,glass)
    for j in range(1,cols):
        patch(x+w*(j/cols-.5),y-.112,z,.06,h,c)
    for j in range(1,rows):
        patch(x,y-.12,z+h*(j/rows-.5),w,.07,c)
    box(x,y-.11,z-h/2-.09,w+.32,.38,.16,stone)

def balustrade(x,y,z,w,step=2.6,angle=0):
    with frame(x,y,angle):
        n=max(1,round(w/step))
        box(0,0,z+.12,w,.31,.24,lime)
        box(0,0,z+.84,w,.23,.18,ivory)
        for i in range(n+1):
            u=w*(i/n-.5)
            box(u,0,z+.59,.27,.3,1.17,lime)
            box(u,0,z+1.16,.34,.35,.14,ivory)
        for u in row(w,n):
            box(u,0,z+.46,.18,.21,.5,lime)
            box(u,0,z+.66,.61,.23,.22,ivory)

def stairs(x,y,z,w,run,rise,angle=0,n=None,rail=True):
    """First riser at x,y. Stairs ascend along local +Y."""
    n=n or round(rise/.17)
    with frame(x,y,angle):
        for i in range(n):
            h=(i+1)*rise/n
            box(0,(i+.5)*run/n,z+h/2-.19,w,run/n+.02,h+.38,'b8b1a8' if i%2 else 'cbc3b6')
        if rail:
            for s in (-1,1):
                a=s*w/2
                beam((a,0,z+.13),(a,run,z+rise+.1),.39,stone)
                beam((a,0,z+.98),(a,run,z+rise+.98),.23,ivory)
                for i in range(5):
                    box(a,run*i/4,z+rise*i/4+.57,.25,.24,1.12,lime)

def arch(x,y,z,r):
    for i in range(16):
        p,q=i*pi/16,(i+1)*pi/16
        def a(t,u,dy=0):
            return (x+u*cos(t),y+dy,z+u*sin(t))
        face([a(p,r),a(p,r+.38),a(q,r+.38),a(q,r)],ivory)
        face([(x,y+.06,z),a(p,r,.06),a(q,r,.06)],wood if i%2==0 else '492f2c')

def wing(w,d,z,levels=2,science=False):
    h=levels*4+z+1
    box(0,0,(z+h)/2-.8,w,d,h-z+1.6,lime)
    box(0,0,z+.38,w+.44,d+.44,1.28,stone)
    box(0,0,h-.35,w+.37,d+.37,.4,ivory)
    for k in range(4):
        wid,dep=(w,d) if not k%2 else (d,w)
        with frame(0,0,k*pi/2):
            sy=-dep/2
            n=max(3,round(wid/3.25))
            for i,x in enumerate(row(wid-1,n)):
                if not science and k in (1,3) and i==n//2:
                    box(x,sy-.15,z+2,2.17,.35,4,stone)
                    patch(x,sy-.36,z+2,1.66,3.7,wood)
                    panes(x,sy-.4,z+2.76,1.34,1.21,3,2,wood)
                    continue
                for j in range(levels):
                    panes(x,sy,z+2.93+j*4,1.47 if science else 1.6,2.92,2,3,wood)
                if science: patch(x,sy-.059,z+5,1.6,1.16,slate)
            for s in (-1,1):
                box(s*(wid/2-.48),sy,h/2+z/2,.8,.37,h-z,ivory)
    if science:
        box(0,0,h+1.33,w-.8,d-.8,2.85,lime)
        for k in range(4):
            wid,dep=(w,d) if k%2==0 else (d,w)
            with frame(0,0,k*pi/2):
                n=round(wid/4)
                for x in row(wid-1.6,n):panes(x,-dep/2+.4,h+1.42,(wid-1.6)/n-.4,2.22,4,2,wood)
        h+=2.8
    box(0,0,h,w+.82,d+.82,.29,dark)
    # Cross-gable end panels.
    roof(w+3,d+3,h+.43,4.4,w-4.5)
    for s in (-1,1):
        with frame(s*(w/2-.35),0,s*pi/2):
            span=(d/2+1.5)*.52
            foot=h+2.14
            peak=h+4.85
            face([(-span,0,foot),(span,0,foot),(0,0,peak)],wood)
            beam((-span,-.04,foot),(span,-.04,foot),.19,stone)
            for a in (-1,1):
                beam((a*span,-.12,foot),(0,-.12,peak),.23,ivory)
                q=[(a*span,-.12,foot),(a*span,2.06,foot),(0,2.06,peak),(0,-.12,peak)]
                face(q if a>0 else q[::-1],jade)
                for j in range(1,5):
                    x=a*span*j/5
                    beam((x,-.05,foot),(x,-.05,peak-(peak-foot)*j/5),.075,ridge)
            beam((0,-.18,peak),(0,2.22,peak),.24,ridge)
            beam((0,-.18,peak),(0,-.33,peak+.44),.25,ridge)

def watchtower():
    with material('Stone'):
        box(0,0,-.4,5.94,5.94,7.6,stone)
        box(0,0,-2.75,6.17,6.17,.46,slate)
        box(0,0,.43,6.22,6.22,.44,lime)
        box(0,0,3.55,6.25,6.25,.42,lime)
        box(0,0,3.83,6.62,6.62,.26,stone)
        cyl(0,0,4,3.02,.35,dark,32)
        dome(2.93,2.76,4.06,'8d8077',7)
        for k in range(4):
            with frame(0,0,k*pi/2):
                panes(0,-3,2,1.37,2.25,2,2,wood)
                box(0,-3.27,.52,2.4,.93,.24,lime)
                balustrade(0,-3.64,.63,2.13)
                for s in (-1,1):
                    patch(s*.43,-3.03,-1.09,.27,1.5,dark)
                    box(s*2.53,-2.95,.27,.66,.33,6.3,lime)
        for k in range(12):
            a=tau*k/12
            def p(t):
                return (2.96*cos(a)*cos(t),2.96*sin(a)*cos(t),4.08+2.77*sin(t))
            for j in range(7):
                beam(p(j*pi/14),p((j+1)*pi/14),.055,'66584a')

def administration():
    group('行政楼 · 四翼配楼')
    for s in (-1,1):
        with frame(s*34.5,-20.25,pi/2): wing(22.8,14.7,-2.95)
        with frame(s*34.5,10.1,pi/2): wing(23.8,14.7,-2.89)
    box(0,14,2.11,55,14.92,11.39,lime)
    box(0,14,7.8,55.4,15.4,.52,stone)
    box(0,14,8.19,55.62,15.67,.31,'aba397')
    for i in (-1,1):
        with frame(0,14,0 if i==1 else pi):
            for x in row(54,18):
                if i==1 and abs(x)<15: continue
                for z in (-.34,3.49): panes(x,-7.5,z,1.66,2.42)
    group('行政楼 · 原工学院主楼')
    with frame(0,-9.4):
        with material('Stone'):
            box(0,0,6.54,29.42,30.1,20.32,'dacbb4')
            box(0,0,-.58,29.76,30.6,2.13,stone)
            taper(16.7,29.42,30.1,1.81,27,27.7,lime)
            box(0,0,18.56,27.7,28.2,.31,ivory)
            box(0,0,20.4,24.8,25.4,3.64,lime)
            box(0,0,22,26.1,26.8,.77,dark)
        for k in range(4):
            with frame(0,0,k*pi/2):
                d=15.06 if k%2==0 else 14.72
                for s in (-1,1):
                    for x in [s*5,s*7.13,s*9.26]:
                        box(x,-d-.21,8.09,2.2,.52,12.95,slate)
                        for z in (3.13,7.3,11.79):
                            panes(x,-d-.51,z,1.93,3.69 if z<10 else 4.29,3,4)
                        box(x-1,-d-.51,8.17,.13,.26,13.1,steel)
                    for x in [s*12.51,s*13.17]:
                        box(x,-d,7.97,.07,.06,16,stone)
                if k==0:
                    box(0,-15.16,8,6.55,.62,12.76,stone)
                    box(0,-15.52,11.95,5.94,.14,3.52,'f2e8d5')
                    letter('武汉大学',0,-15.69,12,1.37,'a3312a')
                    panes(0,-15.58,6.64,4.37,6.27,4,4)
                    box(0,-15.71,1.79,4.17,.33,3.75,wood)
                    for s in (-1,1):
                        panes(s*.91,-15.95,2.18,1.45,2.09,2,3,wood)
                        box(s*2.53,-15.74,5.03,.54,.64,10.11,ivory)
                        box(s*2.53,-15.74,9.68,.78,.8,.47,lime)
                else:
                    for x in (-2.45,0,2.45): panes(x,-d-.02,7.82,1.81,10.45,2,8)
                for x in row(24.5,8):
                    panes(x, -12.73 if k%2==0 else -12.43,20.42,2.39,2.42,3,2)
                    box(x-1.53,-13,20.33,.45,.66,3.76,ivory)
                balustrade(0,-13.85 if k%2==0 else -13.55,18.74,27.2,3.04)
        roof(31.5,31.5,22.86,3.27,clr=blue,accent='c3ba9b',density=.39)
        box(0,0,25.66,19.6,19.6,1.79,glass)
        roof(21.71,21.71,26.1,3.14,clr='71969a',accent='aa9e7e',density=.58)
        for i in range(4):
            with frame(0,0,i*pi/2):
                for t in (.32,.57,.79):
                    l=10.85*(1-t)
                    box(0,-l,26.2+3.14*(.57*t+.43*t*t),2*l,.2,.18,dark)
                for u in (-.57,0,.57):
                    def mullion(v):
                        return (10.84*u*(1-v),-10.84*(1-v),26.18+3.14*(.57*v+.43*v*v))
                    for j in range(4):beam(mullion(j/4),mullion((j+1)/4),.17,dark)
        for i in range(5):
            cyl(0,0,29.41+i*.48,1.61-.22*i,.49,'468184',20)
            cyl(0,0,29.48+i*.48,1.74-.22*i,.12,ridge,20)
        dome(.78,.58,31.6,'679699')
        # The small collector bowls at the four corners, and rafter ends.
        for k in range(4):
            with frame(0,0,k*pi/2):
                cyl(15.41,-15.41,22.84,.61,.26,slate,14)
                cyl(15.41,-15.41,22.93,.72,.16,ridge,14)
                cyl(15.41,-15.41,22.65,.35,.24,stone,14)
                beam((13.29,-13.29,18.68),(15.41,-15.41,22.61),.12,steel)
                for u in row(27,33):
                    beam((u,-12.4,21.85),(u,-15.72,22.53+.56*abs(u/15.75)**8),.11,ridge)
                for u in row(24,8):
                    box(u,-12.91,21.83,2.76,.84,.43,stone)
                    box(u,-13.2,21.62,2.31,.56,.13,ivory)
    group('行政楼 · 双碉楼与门廊')
    for s in (-1,1):
        with frame(12*s,-31.98):watchtower()
    box(0,-27.1,-1.67,28,5.14,3.62,stone)
    box(0,-30.34,-1.71,9,5.2,3.73,lime)
    arch(0,-33.06,-3.12,2.34)
    balustrade(0,-32.84,.17,8.71)
    for s in (-1,1):
        stairs(s*6.72,-35.21,-3.14,4.48,5.71,3.29)
        balustrade(s*11.42,-29.47,.14,4.76)
    box(0,-35.06,-3.64,94,15.34,1.05,'888580')
    box(0,-40.7,-3.11,88,2.48,.21,'c3bba9')
    for x in (-16,-4.5,4.5,16):
        cyl(x,-34.4,-1.45,.093,3.58,dark,8)
        for u in (-.42,0,.42):
            beam((x,-34.4,.02),(x+u,-34.4,.35),.06,dark)
            with frame(x+u,-34.4):
                h=.44 if u!=0 else .62
                cyl(0,0,h-.08,.2,.28,'eee4cd',8)
                dome(.23,.24,h,'fff0d1',4,8)
def field():
    group('九一二操场 · 跑道与球场')
    with frame(0,-147):
        z=-9.7
        def race(a,b=None,l=42):
            b=a if b is None else b
            return [(s*a*cos(i*pi/36),s*(l+b*sin(i*pi/36)))
                    for s in (1,-1) for i in range(37)]
        prism(race(61.7,48),z-1.2,z-.16,'847f71','79a69a')
        poly(race(46.95),z-.08,'bd6751')
        poly(race(36.5),z,'729646')
        for i in range(14):
            y=(i-6.5)*7.5
            poly([(x,y+t) for x,t in rect(68,7.5)],z+.055,'93af56' if i%2 else '7a9e49')
        line(race(36.25),z+.09,.38,'c3bbab',True)
        white='f9ead7'
        for i in range(9):
            line(race(36.5+1.22*i),z+.055,.124,white,True)
            if i<8:
                for s in (-1,1):
                    t=.104*i
                    line([(s*a*cos(t),s*(42+a*sin(t))) for a in (36.5+1.22*i,37.72+1.22*i)],z+.07,.16,white)
        line(rect(68,105),z+.11,.2,white,True)
        for side in (-1,1):
            line([(side*36.4,-42),(side*46.5,-42)],z+.075,.19,white)
            line([(side*36.4,42),(side*46.5,42)],z+.075,.19,white)
            for y in range(-40,41,10):
                line([(side*46.5,y),(side*47.15,y)],z+.066,.16,white)
            # Long jump runways and sand pits on the peripheral apron.
            for end in (-1,1):
                poly([(side*50.52+x,end*19+y) for x,y in rect(1.66,35.6)],z-.05,'719b90')
                line([(side*50.52+x,end*19+y) for x,y in rect(1.66,35.6)],z,.11,white,True)
                poly([(side*50.52+x,end*41+y) for x,y in rect(3.16,8.44)],z-.034,'c6b190')
                line([(side*50.52+x,end*41+y) for x,y in rect(3.16,8.44)],z,.16,stone,True)
        line([(-34,0),(34,0)],z+.11,.2,white)
        line(ring(0,0,9.15,48),z+.11,.2,white,True)
        poly(ring(0,0,.34,10),z+.12,white)
        for side in (-1,1):
            with frame(0,0,0 if side==1 else pi):
                # Keeper's area and penalty box.
                for w,d in [(18.32,5.5),(40.32,16.5)]:
                    line([(-w/2,52.5),(-w/2,52.5-d),(w/2,52.5-d),(w/2,52.5)],z+.11,.2,white)
                line([(9.15*sin(u/10),41.5-9.15*cos(u/10)) for u in range(-9,10)],z+.11,.2,white)
                poly(ring(0,41.5,.3,12),z+.11,white)
                for x in (-3.66,3.66):
                    beam((x,52.5,z),(x,52.5,z+2.46),.17,white)
                    beam((x,52.5,z+2.46),(x,54.55,z),.12,white)
                box(0,52.5,z+2.46,7.4,.17,.17,white)
                for x in row(7.32,19):
                    beam((x,52.5,z+2.4),(x,54.55,z+.1),.03,'c2cbba')
                box(0,54.55,z+.09,7.3,.12,.12,white)
                for j in range(5):
                    box(0,54.55-.38*j,z+.1+.43*j,7.3,.038,.038,'b7c1b3')
                # Stepped terraces with aisle breaks.
                for j in range(8):
                    for y in (-32,0,32):
                        box(55.2+j*.84,y,z-.4+j*.18,.86,30,1.1+j*.36,'aea99a')
                        box(55.01+j*.84,y,z+.15+j*.36,.43,30,.105,'d6c9b4')
                for y in (-16,16):
                    stairs(54.7,y,z-.15,2.16,6.77,2.85,-pi/2,16,False)
                for y in (-39,39):
                    cyl(52.5,y,z+6.35,.14,13.45,'d2d3cb',8)
                    box(52.5,y,z+13,.57,3.5,.83,slate)
                    for u in (-1.2,-.4,.4,1.2):
                        box(52.23,y+u,z+12.9,.22,.68,.58,'efebde')
                # Curving concrete benches behind the ends of the field.
                for j in range(6):
                    a=55.2+j*.84
                    b=47+j*.66
                    pts=[(a*cos(t*.064),42+b*sin(t*.064)) for t in range(1,19)]
                    ff=[]
                    for x,y in pts:
                        ff.extend([(x,y,z-.32),(x,y,z+j*.37+.08)])
                    shape(ff,[(i,i+1,i+3,i+2) for i in range(0,len(ff)-2,2)],stone)
                    line(pts,z+j*.37+.1,.95,'c6bfae')
                    pts=[(-x,y) for x,y in pts]
                    shape([(-x,y,h) for x,y,h in ff],[(i,i+2,i+3,i+1) for i in range(0,len(ff)-2,2)],stone)
                    line(pts,z+j*.37+.1,.95,'c6bfae')

def podium():
    group('九一二操场 · 石砌看台')
    # Five metres per flight. The two runs converge, then diverge.
    box(0,-43,-5.12,68,4.8,10.49,'8c7c6c')
    box(0,-44.3,.15,69,2.52,.25,'cec1ac')
    box(0,-50.1,-7.63,10.78,9.65,5.84,'928273')
    box(0,-50.1,-4.78,10.85,9.75,.24,lime)
    for s in (-1,1):
        stairs(s*15.14,-52.25,-9.82,4.33,9.72,5.12,s*pi/2)
        stairs(s*5.44,-47.48,-4.7,4.15,9.52,4.93,-s*pi/2)
        box(16.6*s,-45.21,-5.25,3.6,8.72,10.93,'8f8072')
        box(10.2*s,-47.7,-7.52,9.66,3.99,5.66,'89796d')
        # Dressed stone under the switchbacks, clipped at the inclined stringers.
        tones=('918170','9b8977','968475','8c7d70','a18f7f')
        for upper in (True,False):
            y=-49.79 if upper else -54.56
            def ceiling(x):
                return (-4.76+(x-5.44)*.516 if upper else -4.76-(x-5.44)*.526)
            for j in range(16 if upper else 8):
                h=-10+j*.656
                for k in range(8):
                    x0=max(5.36,5.36+1.38*k-(j%2)*.69)
                    x1=min(14.92,5.36+1.38*(k+1)-(j%2)*.69-.042)
                    a,b=ceiling(x0),ceiling(x1)
                    if max(a,b)<=h or x1<=x0:continue
                    if min(a,b)<=h:
                        u=x0+(x1-x0)*(h-a)/(b-a)
                        if a<h: x0=u
                        else: x1=u
                    points=[(x0*s,y,h),(x1*s,y,h)]
                    if b>h:points.append((x1*s,y,min(b,h+.616)))
                    if a>h:points.append((x0*s,y,min(a,h+.616)))
                    if len(points)>2:face(points if s>0 else points[::-1],tones[(j*3+k*2)%len(tones)])
        beam((s*5.36,-49.84,-4.68),(s*14.97,-49.84,.26),.31,lime)
        beam((s*5.36,-54.58,-4.69),(s*15.06,-54.58,-9.83),.31,lime)
        balustrade(s*16.6,-49.55,.22,3.63)
        balustrade(s*26,-45.18,.23,15.04)
    balustrade(0,-54.91,-4.68,10.85)
    balustrade(0,-45.4,.25,29.68)
    arch(0,-55.11,-9.76,2.93)
    for j in range(8):
        y=-45.42 if j>3 else -54.97
        w=64 if j>3 else 10.61
        patch(0,y,-9.62+(j+.5)*1.196,w,.07,'786f60')
        for x in row(w,round(w/2.24)):
            if j<3 and abs(x)<3.24: continue
            patch(x+.46*(j%2),y,-9.62+j*1.196,.05,1.19,'786f60')
    # Forecourt between the retaining wall and the running track.
    prism([(-19,-49),(19,-49),(19,-56),(15,-58),(-15,-58),(-19,-56)],
          -10.23,-9.74,'a7a190','b6aa94')
    for x in [-14,-7,0,7,14]:
        line([(x,-54.6),(x,-57.92)],-9.71,.086,'928779')
    # Flagstaff.
    cyl(0,-42.93,7.16,.12,14.21,steel,10)
    cyl(0,-42.93,14.35,.16,.28,ridge,10)
    box(0,-42.93,.45,1.23,1.23,.84,stone)
    def flagpoint(u,v):
        return (3*u,-42.93-.26*sin(u*8)-.45*u,14-2*v-.21*u+.11*sin(u*8))
    for j in range(11):
        p=[flagpoint((j+i)/11,v) for i,v in [(0,1),(1,1),(1,0),(0,0)]]
        face(p,'cf2520')
        face(p[::-1],'cf2520')
    for u,v,r in [(.164,.25,.287),(.331,.103,.096),(.404,.206,.096),(.404,.338,.096),(.331,.444,.096)]:
        for side in (-1,1):
            pts=[]
            for j in range(10):
                a=pi/2+j*pi/5
                m=r*(.42 if j%2 else 1)
                x,y,h=flagpoint(u+m*cos(a)/3,v-m*sin(a)/2)
                pts.append((x,y+.054*side,h))
            face(pts if side<0 else pts[::-1],'ffda49')

def build():
    # The principal entrance is reached by a second, shorter flight.
    with placement(0,0,3.27):
        administration()
    podium()
    field()

def north():
    group('老理学院 · 东西配楼')
    for s in (-1,1):
        with frame(44*s,-2):
            wing(38.6,17.2,.31,2,True)
        with frame(44*s,22):
            wing(38.5,17.3,.28,2,True)
        for x in (26.5,61):
            box(s*x,10,2.22,4.77,8.4,5.15,lime)
            box(s*x,10,4.93,5.35,8.7,.31,stone)
        for y in (-1.4,21.48):
            box(s*19,y,2.15,13.6,5.8,4.84,lime)
            box(s*19,y,4.82,14,6.32,.55,stone)
            for i in range(4):
                panes(s*(14+2.61*i),y-2.97,2.38,1.85,2.5)
        box(s*44,-12.27,-1,40,4.3,2.47,stone)
        balustrade(s*44,-14.41,.24,40,3.03)
    group('老理学院 · 科学会堂')
    with material('Stone'):
        prism(ring(0,0,16.88,8,off=pi/8),-2.21,11.8,lime)
        prism(ring(0,0,17.2,8,off=pi/8),11.55,12.14,ivory)
        for k in range(4):
            with frame(0,0,k*pi/2):
                box(0,-15,5.3,11.37,2.84,12.83,ivory)
                for x in [-7.35,7.35]:
                    panes(x,-14.89,5.66,1.77,7.92,2,7,wood)
                for x in (-2.65,0,2.65):
                    panes(x,-16.45,5.13,2.35,9.27,3,7,wood)
                box(0,-17.07,10,10.66,2.71,.48,stone)
                face([(-5.43,-18.48,10.32),(5.43,-18.48,10.32),(4.98,-16.21,11.41),(-4.98,-16.21,11.41)],jade)
                for x in row(10.41,23):
                    beam((x,-18.48,10.34),(x*.93,-16.24,11.45),.085,tile)
                for s in (-1,1):
                    box(s*4.74,-16.39,5.18,.87,.9,10.47,lime)
                with frame(0,0,pi/4):
                    for x in (-3.65,-1.22,1.22,3.65):
                        panes(x,-15.65,5.67,1.66,7.98,2,6,wood)
        box(0,19.25,4.27,17,8.6,10.27,lime)
        box(0,19.25,9.54,17.74,9.18,.42,stone)
        cyl(0,0,12.35,11.94,.52,'908874',48)
        cyl(0,0,14.24,10.73,3.52,lime,48)
        cyl(0,0,15.78,10.95,.39,ivory,48)
        for k in range(24):
            with frame(0,0,tau*k/24):
                panes(0,-10.77,14.28,1.72,1.28,3,2,wood)
                beam((1.4,-11.51,12.47),(1.4,-10.75,15.8),.26,stone)
        dome(10.82,5.78,15.88,'918a81',10,48)
        cyl(0,0,21.6,2.38,.19,slate,24)
    box(0,-19.7,-1.46,34,9.37,3.6,stone)
    stairs(0,-37.1,-6.92,9.4,13.32,7.26,n=42)
    for s in (-1,1):
        balustrade(s*10.95,-24.3,.36,12)
        balustrade(s*16.94,-17.44,.36,4.77,2.5,pi/2)
        stairs(s*18.24,-21.85,-.02,4.07,1.4,.36,s*pi/2,n=3,rail=False)

def gym():
    group('宋卿体育馆 · 看台与回廊')
    box(0,0,-.42,49.85,28.41,1.36,slate)
    box(0,0,4.01,45,26.61,7.89,'b9b09e')
    for s in (-1,1):
        with frame(0,0,0 if s==1 else pi):
            for a in (-1,1):
                box(a*20.83,0,2.01,8.32,35.41,4.41,'bcb5a7')
                box(a*20.83,0,4.15,8.52,35.8,.46,stone)
                box(a*20.83,0,4.51,8.69,35.98,.26,slate)
                box(a*20.83,-17.62,4.78,8.72,.33,.69,lime)
                box(a*24.95,-.1,4.78,.32,35.46,.64,lime)
                panes(20.83*a,-17.72,2.04,5.39,2.09,6,3,wood)
                box(20.83*a,-17.84,.79,5.75,.35,.33,stone)
            box(0,-13.96,4.03,34.52,2.05,.48,slate)
            box(0,-14.92,4.25,34.48,.27,.41,dark)
            box(0,-14.92,3.78,34.37,.24,.12,ivory)
            box(0,-13.95,7.76,46,2.29,.49,stone)
            for x in row(33.46,7):
                if abs(x)<1:
                    box(0,-13.68,1.91,4.06,.76,3.67,wood)
                    for a in (-1,1):
                        panes(a*.96,-14.11,2.03,1.61,2.58,3,4,wood)
                        box(a*2.26,-14.04,2.17,.68,1.3,4.07,lime)
                    stairs(0,-15.1,.015,4.23,1.17,.43,n=3,rail=False)
                else:
                    panes(x,-13.32,2.14,4.04,2.19,6,3,wood)
                panes(x,-13.34,5.97,4.02,2.21,6,3,wood)
                for h in (3.28,7.03):
                    for a in (-1,1):
                        p=x+a*2
                        face([(p,-13.58,h),(p-a*.47,-13.58,h),(p,-13.58,h-.47)],lime)
                for u in (-1.15,1.15):
                    box(x+u,-13.49,6.07,.125,.25,2.29,wood)
                    if abs(x)>1: box(x+u,-13.5,2.21,.11,.19,2.1,wood)
            for x in row(38.24,8):
                box(x,-13.34,4.28,.52,.85,7.99,lime)
                box(x,-13.45,7.17,.44,1.61,.88,stone)
                box(x,-13.73,7.68,.94,2.16,.47,lime)
                box(x,-13.75,7.4,1.17,1.74,.2,ivory)
                box(x,-13.75,7.9,1.33,2.32,.13,wood)
            for x in (-20.2,20.2):
                panes(x,-13.36,6,5.72,2.37,8,4,wood)
            with frame(22.5,0,pi/2):
                for x in row(25,5):
                    panes(x,0,6.16,3.92,2.26,6,4,wood)
                for x in row(35.41,7):
                    panes(x,-2.53,2.15,3.85,2.42,5,4,wood)
    group('宋卿体育馆 · 三重檐与高窗')
    with material('Tile'):
        for side in (-1,1):
            with frame(0,0,0 if side==1 else pi):
                for i,(w,y,b,z,h) in enumerate([(23.72,15.18,11.02,8.09,1.47),
                                                 (16.44,11.79,8.42,10.83,1.18),
                                                 (16.39,9.06,0,13.08,3.89)]):
                    # Three distinct roofs, with daylight between them.
                    if i<2:
                        box(0,-b+.39,z+h+.75,32.47,1.09,1.94,ivory)
                        for u in row(32.01,6):
                            panes(u,-b-.19,z+h+.65,4.79,1.02,7,2,wood)
                            for t in (-1.09,1.09):box(u+t,-b-.27,z+h+.65,.12,.21,1.04,wood)
                    def p(u,t):
                        l=w-(1.66*t if i==0 else .05*t)
                        return (l*u,-y+t*(y-b),z+h*t*(.54+.46*t)+.52*abs(u)**12*(1-t)**2)
                    n=int(2*w/.33)
                    for k in range(n):
                        a,c=2*k/n-1,2*(k+1)/n-1
                        for j in range(3):
                            v,t=j/3,(j+1)/3
                            face([p(a,v),p(c,v),p(c,t),p(a,t)],jade if k%2 else tile)
                            q=[(x,y0,z0+.05) for x,y0,z0 in [p(a,v),p(a+.0037,v),p(a+.0037,t),p(a,t)]]
                            face(q,'57928a')
                        face([(x,y0,z0-.32) for x,y0,z0 in [p(a,0),p(c,0)]]+[p(c,0),p(a,0)],dark)
                    for s in (-1,1):
                        for j in range(3):
                            beam(p(s,j/3),p(s,(j+1)/3),.32,ivory)
                            r,t=p(s,j/3),p(s,(j+1)/3)
                            q=[r,t,(t[0],t[1],t[2]-2.2),(r[0],r[1],r[2]-2.2)]
                            face(q[::-1] if s>0 else q,'b3ae9f')
                        beam(p(s,0),(s*(w+.12),-y-.19,z+1.04),.34,ivory)
                # Continuous outer side roofs and the light-coloured curving gables.
                for s in (-1,1):
                    for j in range(6):
                        def e(t,x):
                            return (x*s,-11.05*(1-t),9.48+7.47*t**1.47)
                        a,b=j/6,(j+1)/6
                        q=[e(a,16.08),e(a,22.27),e(b,22.27),e(b,16.08)]
                        face(q if s>0 else q[::-1],jade)
                        for x in row(6.03,17):
                            p0,p1=e(a,19.21+x),e(b,19.21+x)
                            face([p0,(p0[0]+.11,p0[1],p0[2]+.06),(p1[0]+.11,p1[1],p1[2]+.06),p1],'57928a')
                        beam(e(a,22.41),e(b,22.41),.43,ivory)
                        q=[e(a,22.41),e(b,22.41),(s*22.41,-11.05*(1-b),7.59),(s*22.41,-11.05*(1-a),7.59)]
                        face(q[::-1] if s>0 else q,'c9c2b3')
                    with frame(s*22.45,0,s*pi/2):
                        for x in (s*-2.17,s*-6.27):
                            panes(x,-.04,9.34,2.37,2.71,3,3,wood)
                    box(s*22.41,-10.89,10.32,.68,.66,2.68,lime)
                    box(s*22.41,-10.89,11.68,.87,.89,.29,ivory)
                    box(s*22.41,-10.89,12.07,.42,.42,.6,ivory)
                    box(s*22.41,-7.28,12.19,.68,.66,2.69,lime)
                    box(s*22.41,-7.28,13.49,.85,.85,.32,ivory)
        box(0,0,17.12,45.51,.56,.56,ivory)
        box(0,0,17.39,33.1,.41,.24,stone)
        for s in (-1,1):
            box(22.41*s,0,17.48,.72,.85,1.14,ivory)
            box(22.41*s,0,18.14,.94,1.13,.2,stone)
