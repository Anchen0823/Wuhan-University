"""Additional linked prototypes for the close-range walks at Xinghu.

Tapered limbs, folded leaf sprays and hanging willow twigs are modelled
rather than crossed image cards, so they also appear in water and shadows.
"""
from math import sin,cos,tau
from random import Random
from geom import group,material,shape
from modern import limb

def templates():
    for kind in range(4,8):
        for variant in range(2):
            group(f'Grove_{kind}_{variant}')
            with material('Foliage'):
                grow(kind,variant)

def grow(kind,v):
    r=Random(1249+kind*529+v)
    angle=r.uniform(0,tau)
    bark=['625447','534a3f','4d463c','695f52'][kind-4]
    greens=[
        ['694931','946044','a5693b','875436','74492e','966545'],
        ['526337','8c964f','697c42','65743d','7a8946','566339'],
        ['32472d','455932','5f793d','718947','374f35','506839'],
        ['655234','865f3d','85452e','623b24','a9774d','a38648']
    ][kind-4]
    def add(p,a,d,z):return p[0]+cos(a)*d,p[1]+sin(a)*d,p[2]+z
    def wood(p,q,w,b):
        limb(p,q,[(0,w),(1,b)],bark,5)
    def spray(p,s,angle,slope):
        a,b,c=p
        u=cos(angle);v=sin(angle)
        pts=[(a,b,c)]
        for i in range(6):
            m=i*tau/6
            x=s*(.59+.77*cos(m))*r.uniform(.75,1.28)
            y=s*.53*sin(m)*r.uniform(.76,1.22)
            pts.append((a+x*u-y*v,b+x*v+y*u,c+x*slope+s*r.uniform(-.59,.19)))
        pts.append((a+.51*s*u,b+.51*s*v,c-.43*s+.46*s*slope))
        fs=[(0,i+1,(i+1)%6+1) for i in range(6)]
        fs.extend([(7,(i+1)%6+1,i+1) for i in range(6)])
        color=r.choice(greens)
        shape(pts,fs,[color if r.random()<.7 else r.choice(greens) for _ in fs])
    base=(0,0,-.013)
    ztop=[.927,.47,.57,.67][kind-4]
    width=[.017,.023,.023,.021][kind-4]
    for i in range(6):
        j=i*tau/6+angle
        wood((0,0,.079),add(base,j,.036,.017),width*.66,width*.19)
    stem=[base]
    for k in range(1,7):
        t=k/6
        q=(t*.028*cos(k*.45+angle),t*.032*sin(k*.67+angle),ztop*t)
        wood(stem[-1],q,width*(1-.134*(k-1)),width*(1-.134*k))
        stem.append(q)
    if kind==4: # tapering dawn redwood and rusty sprays
        for j in range(27):
            a=j*2.39996+angle
            t=j/26
            p=(.024*cos(angle+1.35)*t,.023*sin(angle+3.4)*t,.235+.674*t)
            d=(.195-.133*t)*r.uniform(.67,1.06)
            p0=add(p,a,.43*d,.027)
            end=add(p0,a,.59*d,r.uniform(.046,.11))
            wood(p,p0,.0048,.0032);wood(p0,end,.0034,.001)
            for m in range(5):
                mid=tuple(x+(y-x)*(.17+m*.212) for x,y in zip(p0,end))
                b=a+(-1)**m*r.uniform(.37,1.415)
                tip=add(mid,b,.042,.049)
                wood(mid,tip,.0016,.0006)
                for i in range(3):spray(tip,r.uniform(.026,.046),b+i*1.27,.32)
    elif kind==5:
        for j in range(12):
            a=j*2.39996+angle
            p=stem[r.randrange(3,7)]
            mid=add(p,a,r.uniform(.044,.122),r.uniform(.125,.218))
            wood(p,mid,.009,.004)
            for k in range(4):
                b=a+(k-1.5)*.661
                shoulder=add(mid,b,r.uniform(.063,.133),r.uniform(.03,.184))
                wood(mid,shoulder,.0045,.0015)
                for i in range(4):
                    c=b+(i-1.5)*.943
                    q=add(shoulder,c,r.uniform(.059,.112),r.uniform(-.035,.063))
                    wood(shoulder,q,.002,.00085)
                    spray(q,.062,c,-.31)
                    length=r.uniform(.21,.553)
                    w=r.uniform(.008,.016)
                    pts=[];fs=[];colour=[]
                    for m in range(9):
                        t=m/8
                        l=w*(1-.91*t)
                        x,y,z=add(q,c,(2-t)*t*.084+.009*sin(m*.8+j),-length*t)
                        pts.extend([(x-l*sin(c),y+l*cos(c),z),(x+.003*cos(c),y+.003*sin(c),z+.013),(x+l*sin(c),y-l*cos(c),z-.004)])
                        if m:
                            h=(m-1)*3
                            for off in [h,h+1]:
                                fs.extend([(off,off+1,off+4,off+3),(off+3,off+4,off+1,off)])
                                colour.extend([r.choice(greens)]*2)
                    shape(pts,fs,colour)
    else:
        for j in range(11):
            a=j*2.39996+angle
            p=stem[r.randrange(3,7)]
            mid=add(p,a,r.uniform(.088,.163),r.uniform(.078,.206))
            wood(p,mid,.009,.0049)
            for i in range(4):
                b=a+(i-1.5)*.674
                end=add(mid,b,r.uniform(.055,.176),r.uniform(.045,.17))
                wood(mid,end,.0052,.0015)
                for k in range(5):
                    c=b+(k-2)*.92
                    tip=add(end,c,r.uniform(.033,.084),r.uniform(.02,.096))
                    wood(end,tip,.0027,.0008)
                    if kind==6:
                        for m in range(4):
                            f=c+m*1.86
                            spray(add(tip,f,.017,r.uniform(-.025,.014)),r.uniform(.051,.086),f,.2)
                    else:
                        for s in (-1,1):
                            last=add(tip,c+.75*s,r.uniform(.016,.064),r.uniform(.03,.077))
                            wood(tip,last,.0012,.00032)
                            if r.random()<.28:spray(last,r.uniform(.018,.031),c,.13)
