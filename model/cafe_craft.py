"""Fixtures at the coffee-shop return. X, Y in the existing terrace frame."""
from math import cos,sin,pi,tau,ceil,sqrt
from random import Random
from geom import shape,sheet,material,box,placement,face,beam,prism,cyl,ring
from modern import limb,oval,rect,tile

alloy='3f4344'
beige='b79369'
white='f2eee3'


def drift(x,y,z,width,length,height,seed,seat=False,fine=False):
    """Continuous height patches bounded by the swept edge of the object."""
    rng=Random(seed)
    m=14 if seat else 18 if fine else 7
    n=ceil(length*(22 if seat else 24 if fine else 9))
    a,b=width*.5,length*.5
    v=[];f=[];c=[]
    offset=rng.random()*4
    for i in range(n+1):
        t=-1+2*i/n
        q=b*t
        radius=min(a*.92,b) if seat else min(a,b)
        clip=max(0,abs(q)-(b-radius))
        w=a-radius+sqrt(max(.00001,radius**2-clip**2))
        for j in range(m+1):
            u=-1+2*j/m
            p=u*w
            fall=max(0.,(1-t*t)*(1-u*u))
            edge=fall**(.24 if seat else .56)
            ripple=.102*sin(15*p-13*q+offset)+.085*cos(7*q+39*p)*sin(15*q-8*p)
            ripple+=.082*sin(18*q-offset)+.048*sin(24*p-35*q)
            rough=rng.uniform(-.043,.052)
            h=(.79+ripple+rough)*edge+.124*(1-abs(t))*(1-abs(u))
            if seat:h=.198+.828*h
            s=.006 if seat or fine else .018
            r=p*(.953+(.039 if seat else .119)*cos(q*14+offset))+(0 if seat else .053*sin(5*q+offset))
            v.append((x+r+rng.uniform(-s,s),y+q+rng.uniform(-s,s),z+h*height-.008))
            if i and j:
                k=i*(m+1)+j
                f.append((k-m-2,k-m-1,k,k-1))
                c.append(rng.choice(['e5e9ef','e3e9ef','e7ebf1','e6ebf3']))
    if seat:
        edge=list(range(m+1))+[i*(m+1)+m for i in range(1,n+1)]
        edge.extend(n*(m+1)+j for j in range(m-1,-1,-1))
        edge.extend(i*(m+1) for i in range(n-1,0,-1))
        first=len(v)
        for j,k in enumerate(edge):
            p,q,h=v[k]
            v.append((p,q,z-.014))
            f.append((first+j,first+(j+1)%len(edge),edge[(j+1)%len(edge)],k))
            c.append('d6dbe1')
    with material('SnowCap'):shape(v,f,c)


def capsule(x,y,w,d,r,h,top,color):
    # Independent radius and vertical fillet, a shadow gap in the base.
    pts=[];fs=[];cols=[]
    n=36
    for j,(inset,z) in enumerate([(h*.046,0),(.004,.011),(0,.024),(0,h-.018),(.005,h-.006),(.015,h)]):
        for i in range(4):
            u=x+(w*.5-r)*(1 if i in (0,3) else -1)
            v=y+(d*.5-r)*(1 if i<2 else -1)
            for k in range(9):
                a=(i+k/8)*pi*.5
                pts.append((u+(r-inset)*cos(a),v+(r-inset)*sin(a),top+z))
        if not j:continue
        for i in range(n):
            u=(j-1)*n+i
            b=(j-1)*n+(i+1)%n
            fs.append((u,b,b+n,u+n))
            cols.append(color)
    fs.extend([tuple(range(n-1,-1,-1)),tuple(range(5*n,6*n))])
    cols.extend([color,color])
    shape(pts,fs,cols)


def bench(x,y,size,n):
    with material('Metalwork'):
        capsule(x,y,.584,size-.128,.259,.135,.133,'353735')
    with material('Terracotta'):
        capsule(x,y,.711,size,.319,.346,.251,'d68a62')
        capsule(x,y,.704,size-.008,.315,.044,.591,'e09a70')
        for s in (-1,1):
            box(x+.355*s,y,.431,.008,.008,.284,'a8654a')
            for j in (-1,1):
                oval(x+s*.349,y+.098*j,.278,.009,.016,.016,'ae745c',6,4)
    drift(x,y,.63,.681,size-.04,.145,1262+n,seat=True)


def umbrella(x,y,z,number):
    with placement(x,y,z):
        with material('Metalwork'):
            cyl(0,0,.036,.334,.067,'393d39',36)
            cyl(0,0,.081,.266,.042,'615e56',36)
            cyl(0,0,.186,.093,.161,alloy,16)
            for i in range(4):
                a=i*pi/2+.21
                cyl(.217*cos(a),.217*sin(a),.107,.019,.019,'adb1af',8)
            cyl(0,0,1.46,.035,2.729,'736753',12)
            cyl(0,0,2.847,.06,.166,'434034',15)
        rng=Random(731+number)
        with material('Fabric'):
            for i in range(9):
                a=i*tau/9+.23*number
                verts=[];panels=[];col=[]
                bottom=rng.uniform(.63,.781)
                for j,(z,r) in enumerate([(bottom,.339),(.836,.324),(1.156,.248),(1.441,.174),
                                          (1.528,.179),(1.927,.179),(2.346,.106),(2.742,.054)]):
                    for k in range(6):
                        u=k/5
                        v=a+(u-.21*z)*tau/9
                        fold=r*(1.+.13*cos(tau*u)-.093*sin(tau*2*u))
                        verts.append((fold*cos(v),fold*sin(v),z+(.047*sin(u*pi) if j==0 else 0)))
                        if j and k:
                            p=j*6+k
                            panels.append((p-7,p-6,p,p-1))
                            col.append(('9e886f','87705b','736250','8c745f','a18b70')[k-1])
                sheet(verts,panels,col)
                for j in range(7):beam(verts[j*6],verts[j*6+6],.012,'6b5743')
                limb(verts[0],(*verts[0][:2],bottom-.062),[(0,.014),(1,.019)],alloy,7)
            for h in [1.476,1.571]:cyl(0,0,h,.216,.042,'534638',26)
        with material('SnowCap'):
            oval(0,0,2.93,.068,.069,.023,'e2e5ea',10,4)


def metal_table(x,y,z):
    with placement(x,y,z):
        with material('Metalwork'):
            cyl(0,0,.034,.271,.061,'3d3b35',28)
            cyl(0,0,.447,.044,.796,alloy,14)
            cyl(0,0,.811,.422,.074,alloy,36)
            for s in (-1,1):
                u=s*.714
                cyl(u,0,.457,.216,.046,'74543d',20)
                for g in (-1,1):
                    limb((u+s*.214,g*.17,.009),(u+s*.123,g*.142,.911),
                         [(0,.016),(1,.019)],'735644',9)
                    limb((u-s*.211,g*.169,.009),(u-s*.127,g*.105,.467),
                         [(0,.016),(1,.019)],'705441',9)
                    beam((u-s*.196,g*.144,.252),(u+s*.185,g*.159,.211),.026,'574937')
                    for t in (-1,1):cyl(u+t*.21,g*.172,.019,.023,.038,'434442',9)
                for h in [.752,.866]:
                    last=None
                    for i in range(9):
                        a=(i/8-.5)*2.11
                        p=(u+s*(cos(a)*.191-.031),.21*sin(a),h)
                        if last:beam(last,p,.049,beige)
                        last=p
        with material('Timber'):
            for j in range(-4,5):
                w=sqrt(.403**2-(.084*j)**2)
                box(.084*j,0,.861,.078,w*2,.026,'917053' if j%2 else 'a58362')
        drift(0,0,.875,.596,.647,.058,round(-x*100),seat=True)

def apron():
    # Landing elevation matches the fourth tread. Keep an open central run.
    rng=Random(12406)
    with material('Paving'):
        box(-9.77,4.79,.038,11.19,15.44,.167,'565653')
        for i in range(12):
            for j in range(18):
                x=-15.36+(i+.5)*.924
                y=-2.924+(j+.5)*.854
                box(x,y,.117,.916,.844,.031,rng.choice(['8e8c88','8c8c89','91918e','92918d','898b88']))
        box(-5.424,4.91,.191,1.068,9.592,.109,'918e85')
        for j in range(9):
            box(-5.413,.648+1.065*j,.255,1.098,1.057,.057,rng.choice(['a39a8c','979489','a19c91']))
            box(-5.966,.648+1.065*j,.258,.052,1.055,.041,'c2b7a4')
        box(-10.36,12.34,.336,8.44,4.976,.802,'656056')
        for i in range(9):
            for j in range(6):
                box(-14.104+i*.936,10.27+j*.825,.738,.929,.817,.035,'a0917e' if (i+j)%5 else '988b79')
        for j in range(4):
            y=8.61+.372*j
            z=.285+.157*j
            box(-10.049,y,z*.5,7.82,.375,z-.027,'827968')
            for i in range(9):
                x=-13.525+i*.869
                box(x,y-.014,z-.021,.861,.39,.042,rng.choice(['aba18d','a99f90','a59984']))
                box(x,y-.203,z-.016,.861,.041,.035,'dac9a9')
                with material('Marking'):
                    for k in (0,1):box(x,y-.147+k*.026,z+.004,.852,.013,.009,'756c5d')
    with material('Drain'):
        box(-4.77,4.82,.142,.197,15.57,.026,'282b2a')
        for s in (-1,1):box(-4.77+s*.102,4.82,.159,.015,15.57,.018,'767772')
        for j in range(258):
            box(-4.77,-2.934+.06*j,.162,.193,.018,.017,'656660')
        for x,y in [(-6.71,2.21),(-11.95,3.31),(-7.3,6.3),(-10.53,-.177)]:
            cyl(x,y,.144,.243,.024,'3d403e',44)
            cyl(x,y,.158,.219,.019,'252a29',40)
            for i in range(-5,6):
                radius=sqrt(.211**2-(.037*i)**2)
                box(x,y+.037*i,.169,radius*2,.02,.011,'50534e')
            for s in (-1,1):box(x+.072*s,y,.169,.014,.377,.014,'5a5d58')
    with material('Metalwork'):
        for s in (-1,1):
            x=-10.05+s*3.739
            for j in range(5):
                y=8.55+j*.847
                z=.286+.157*min(3,int((y-8.42)/.372))
                cyl(x,y,z+.459,.021,.951,'635b4f',10)
                cyl(x,y,z+.037,.068,.041,'827868',14)
            for h in [.612,.954]:
                for p,q in [((x,8.479,.285+h),(x,9.72,.756+h)),((x,9.72,.756+h),(x,12.1,.756+h))]:
                    limb(p,q,[(0,.026),(1,.026)],'928877',10)
    for i,(x,y,w,d,h) in enumerate([(-5.057,-1.09,.519,3.22,.138),(-5.224,.124,.73,1.4,.206),
           (-5.54,.278,1.15,.78,.258),(-11.682,8.038,.928,1.051,.279),(-12.62,2.134,.616,2.608,.21),
           (-12.673,6.916,.611,1.37,.209),(-12.48,7.83,1.16,1.57,.292),(-6.596,8.163,.88,.812,.204)]):
        drift(x,y,.133,w,d,h,844+i,fine=True)


def brick_return(x):
    # Individual projecting brick faces, with mortar in the joints and a
    # wrapped reveal. The artwork remains an original cup illustration.
    rng=Random(7625)
    with material('Brick'):
        box(x,-.213,1.602,2.593,.561,3.201,'7f6c61')
        for j in range(39):
            z=.043+.081*j
            for i in range(-1,11):
                l=-1.297+(i+.5*(j%2))*.2594
                a,b=max(-1.297,l),min(1.297,l+.2594)
                if b-a<.02:continue
                if a> -1.106 and b<.689 and .259<z<2.912:continue
                col=rng.choice(['98533b','98553d','95563d','92513f','894b38','95533b'])
                box(x+(a+b)*.5,-.492,z,b-a-.007,rng.uniform(.032,.043),.073,col)
            for s in (-1,1):
                for i in range(2):
                    box(x+s*1.296,-.374+i*.255,z,.033,.249,.073,rng.choice(['88503c','8a4e38','9b5639']))
    with material('Metalwork'):
        box(x-.188,-.538,1.581,1.963,.065,2.687,'242e34')
        for s in (-1,1):
            box(x-.188+s*.962,-.572,1.58,.027,.034,2.667,'4c5355')
            box(x-.188,-.572,1.58+s*1.315,1.941,.034,.032,'4f5555')
        box(x,-.556,.165,2.672,.25,.081,alloy)
    # A recessed row of small downlights underneath the entrance canopy.
    for u in [-3.34,-2.215,-1.09,.035,1.16,2.285,3.41]:
        with material('Metalwork'):
            box(u,-.454,3.112,1.122,.986,.114,'757676')
            cyl(u,-.737,3.054,.081,.027,'323b41',14)
        with material('Lantern'):cyl(u,-.737,3.036,.053,.015,'fff0d6',14)
    with material('SignLit'):
        box(0,-.956,3.124,7.848,.022,.018,'ffefd2')
        for i in range(11):
            u=i*.717-3.574
            box(u,-.496,4.094,.473,.021,.019,'ffefd4')


def counter(w,cafe):
    # Short counter against the glazed facade. Stock and fittings are generic.
    if not cafe:return
    with material('Timber'):
        box(-1.842,.543,.646,2.938,.577,1.023,'846044')
        for i in range(29):box(-3.227+.097*i,.247,.677,.054,.041,.916,'ac875e')
    with material('Stone'):box(-1.858,.523,1.184,2.993,.726,.089,'cfbb98')
    with material('Metalwork'):
        for x in [-2.979,-2.481]:
            cyl(x,.549,1.419,.127,.373,'c8bfaa',16)
            cyl(x,.549,1.642,.107,.074,'605744',14)
            cyl(x,.549,1.689,.067,.025,alloy,14)
            cyl(x,.407,1.439,.041,.078,alloy)
        box(-1.596,.533,1.278,.903,.512,.102,'565255')
        box(-1.596,.714,1.537,.858,.142,.486,alloy)
        box(-1.596,.511,1.748,.917,.408,.122,'8e938c')
        for j in range(3):
            x=-1.889+.281*j
            cyl(x,.409,1.639,.065,.112,alloy)
            cyl(x,.408,1.429,.058,.163,white,14)
            cyl(x,.408,1.515,.064,.016,'d4c6b4',14)
        for j in range(4):
            x=-2.957+j*.719
            cyl(x,.444,2.84,.014,.411,'333538',7)
            limb((x,.444,2.489),(x,.444,2.671),[(0,.164),(.5,.106),(1,.051)],'544538',18)
            with material('Lantern'):cyl(x,.444,2.483,.146,.023,'ffd294',18)
    for u in (-.151,.151):
        with material('Metalwork'):
            for v in (.922,1.787):box(u,-.207,v,.047,.197,.047,'b1b1ad')
            cyl(u,-.294,1.352,.024,.971,'c1b198',12)
