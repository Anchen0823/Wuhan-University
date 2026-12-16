"""Construction details shared by the two pavilions and the street."""
from math import atan2,cos,sin,hypot,tau,pi
from geom import (shape,face,material,frame,box,prism,cyl,ring,beam,poly,placement)
from modern import oval

def toward(a,b,t):
    return tuple(x+t*(y-x) for x,y in zip(a,b))

def offset(path,d,closed=False):
    """Constant-width strip, with miter joints through the path bends."""
    p=list(path)
    ends=p[1:]+([p[0]] if closed else [])
    normals=[]
    for (a,b),(x,y) in zip(p,ends):
        h=hypot(x-a,y-b)
        normals.append(((b-y)/h,(x-a)/h))
    res=[]
    for i,(x,y) in enumerate(p):
        a,b=normals[i-1 if i or closed else 0]
        c,e=normals[i if i<len(normals) else (0 if closed else -1)]
        k=d/max(.46,1+a*c+b*e)
        res.append((x+(a+c)*k,y+(b+e)*k))
    return res

def ribbon(p,w,z,h,side,top=None,closed=False):
    left=offset(p,w*.5,closed)
    right=offset(p,-w*.5,closed)
    for i in range(0 if closed else 1,len(p)):
        prism([left[i-1],right[i-1],right[i],left[i]],z-h,z,side,top)
    return left,right

def turn(x,y,z,profile,c,n=12,angle=0):
    """Turned stone bases, ornamental woodwork and metal finials."""
    pts=[(a,b,z+h) for h,r in profile for a,b in ring(x,y,r,n,off=angle)]
    m=len(pts)
    fs=[tuple(range(n-1,-1,-1)),tuple(range(m-n,m))]
    for i in range(0,m-n,n):
        for j in range(n):
            a=i+j;b=i+(j+1)%n
            fs.append((a,b,b+n,a+n))
    shape(pts,fs,c)

def post(x,y,z,angle,c='bdbab1'):
    with frame(x,y,angle):
        box(0,0,z+.46,.18,.18,.92,c)
        box(0,0,z+.118,.218,.218,.22,'aca99e')
        box(0,0,z+.887,.215,.215,.079,'d8d5cc')
        turn(0,0,z,[(.90,.14),(.945,.137),(.982,.085),(1.021,.067),(1.064,.008)],'ccc8bd',4,pi/4)

def baluster(w,z):
    # A chamfered rectangular opening. The central relief and the two
    # horizontal crossbars are separate so the cut-outs stay transparent.
    def loop(cx,h,b):
        t=min(.053,b*.28)
        return [(cx+u,z+v+.376) for u,v in [(-h+t,-b),(h-t,-b),(h,-b+t),(h,b-t),(h-t,b),(-h+t,b),(-h,b-t),(-h,-b+t)]]
    for s in [-1,1]:
        c=s*w*.25
        r=w*.25
        if r<.122:continue
        outer=loop(c,r,.225);inner=loop(c,r-.076,.145)
        pts=[(x,y,b) for y in [-.057,.057] for arc in (outer,inner) for x,b in arc]
        fs=[];colors=[]
        for j in range(8):
            k=(j+1)%8
            fs.extend([(j,k,k+8,j+8),(j+16,j+24,k+24,k+16),
                       (j,j+16,k+16,k),(j+8,k+8,k+24,j+24)])
            colors.extend(['cbc7bb','d4cfc3','b1afa5','aaa79e'])
        shape(pts,fs,colors)
    box(0,0,z+.682,.112,.105,.23,'bab6a8')
    box(0,0,z+.65,.165,.114,.065,'c9c5ba')

def railing(p,z,closed=False,spacing=1.5):
    with material('Granite'):
        for j in range(0 if closed else 1,len(p)):
            a,b=p[j-1],p[j]
            length=hypot(b[0]-a[0],b[1]-a[1])
            angle=atan2(b[1]-a[1],b[0]-a[0])
            n=max(1,round(length/spacing))
            w=length/n
            if j==1 and not closed:post(*a,z,angle)
            with frame(*a,angle):
                for k in range(n):
                    post((k+1)*w,0,z,0)
                    with frame((k+.5)*w,0):
                        box(0,0,z+.817,w,.157,.104,'d7d3c6')
                        box(0,0,z+.135,w,.159,.106,'b2ab9f')
                        box(0,0,z+.579,w,.123,.071,'c9c4b6')
                        if w>.68:baluster(w-.128,z)

def bracket(x,y,z,a,s,accent):
    with placement(x,y,z,a):
        for h,w,d,c in [(0,.36,.27,'694531'),(.106,.49,.36,accent),(.19,.625,.48,'78432f'),(.27,.87,.67,'93604a')]:
            box(.04,0,h,d*s,w*s,.089,c)
        for i in (-1,1):
            beam((0,.075*i,-.087),(.058,.374*i,.198),.072,accent)
        beam((-.024,0,-.097),(.522,0,.285),.105,'603620')
        box(.456,0,.263,.125,.166,.082,accent)

def canopy(n,radius,eave,angle,rise,accent):
    """Radial clay-tile roof with curved hips, upturned corners and exposed
    rafters. Each tile roll follows the roof surface towards the finial."""
    under='623a2a'
    for i in range(n):
        a=angle+i*tau/n;b=a+tau/n
        def pt(t,u,z=0):
            x=((1-u)*cos(a)+u*cos(b))*radius*t
            y=((1-u)*sin(a)+u*sin(b))*radius*t
            h=eave+rise*(1-t)**2+.6*abs(2*u-1)**3*t**3.4-.076*sin(t*pi)
            return x,y,h+z
        rows=11;cols=18 if n==6 else 22
        for base,col,reverse in [(0,'9a4932',False),(-.14,under,True)]:
            pts=[pt(.036+.964*m/rows,j/cols,base) for m in range(rows+1) for j in range(cols+1)]
            fs=[];colors=[]
            for m in range(rows):
                for j in range(cols):
                    k=m*(cols+1)+j
                    f=(k,k+cols+1,k+cols+2,k+1)
                    fs.append(f[::-1] if reverse else f)
                    colors.append(col if reverse else ['90442f','974731','a34e33','a55334'][(m+j//2+i)%4])
            shape(pts,fs,colors)
        # A thin removable cap bridges the grooves. The ridge tiles remain
        # proud of the snow, as do the rolls along the scalloped eaves.
        with material('SnowCap'):
            points=[pt(.082+.919*k/rows,.024+.952*j/cols,.067+.01*sin(2.13*j+k)) for k in range(rows+1) for j in range(cols+1)]
            quads=[]
            for k in range(rows):
                for j in range(cols):
                    m=k*(cols+1)+j
                    quads.append((m,m+cols+1,m+cols+2,m+1))
            shape(points,quads,'e9edf4')
            for j in range(cols):
                p,q=points[-1-cols+j:-1-cols+j+2] if j<cols-1 else points[-2:]
                face([(p[0],p[1],p[2]-.091),(q[0],q[1],q[2]-.091),q,p],'eef1f4')
        with material('Timber'):
            for j in range(cols):
                u=j/cols;v=(j+1)/cols
                face([pt(1,u,-.147),pt(1,v,-.147),pt(1,v,.005),pt(1,u,.005)],'77331f')
                if j%2==0:
                    for k in range(6):
                        beam(pt(.15+.14*k,u,-.174),pt(.29+.14*k,u,-.174),.075,'643723')
        with material('Tile'):
            # Cap tiles, cylindrical ends, raised ridge blocks and finial.
            for j in range(1,cols):
                u=j/cols
                for k in range(8):
                    beam(pt(.14+.1075*k,u,.012),pt(.2475+.1075*k,u,.012),.054,'b35b39')
                oval(*pt(1.0,u,-.032),.064,.064,.065,'b45b3c',7,3)
            for k in range(1,10):
                for j in range(6):
                    beam(pt(.098*k+.036,j/6,.012),pt(.098*k+.036,(j+1)/6,.012),.021,'854129')
            for k in range(16):
                h=k/16
                beam(pt(h,0,.063),pt(h+.0625,0,.063),.164,'a44d33')
                beam(pt(h,0,.16),pt(h+.0625,0,.16),.095,'c16a44')
            tip=pt(1,0,.09)
            for k in range(4):
                t=(k+1)/4
                q=pt(1+.065*t,0,.09+.115*t*t)
                beam(tip,q,.133-.04*t,'a4462c')
                tip=q
            oval(*tip,.075,.075,.094,'b65439',8,4)
            for t in [.68,.76,.84]:
                oval(*pt(t,0,.241),.053,.053,.073,'b05133',6,3)
    with material('Tile'):
        turn(0,0,eave+rise,[(-.16,.25),(.08,.213),(.16,.105),(.22,.158),(.27,.095),(.36,.145),(.485,.13),(.56,.025)],'99402a',16)

def pavilion(n,angle,park=False):
    r=1.98 if n==6 else 2.27
    colour='694433' if park else '857666'
    contrast='247774' if park else 'af7834'
    cols=ring(0,0,r,n,off=angle)
    with material('Timber'):
        for i,(x,y) in enumerate(cols):
            a=angle+tau*i/n
            with material('Granite'):
                turn(x,y,0,[(0,.225),(.116,.225),(.17,.205),(.215,.163),(.251,.183)],'ada898')
            turn(x,y,.18,[(0,.156),(.29,.147),(2.45,.127),(2.54,.167)],colour)
            turn(x,y,.222,[(0,.168),(.047,.169),(.062,.145)],'c3b39d')
            bracket(x,y,2.57,a,1,contrast)
            q=cols[i-1]
            width=hypot(q[0]-x,q[1]-y)
            with frame(*toward(q,(x,y),.5),atan2(y-q[1],x-q[0])):
                for z,h,d,c in [(2.348,.147,.206,'754530'),(2.59,.31,.18,'5e3729'),(2.82,.142,.234,'8c4a2d')]:
                    box(0,0,z,width,d,h,c)
                for side in [-1,1]:
                    box(0,.098*side,2.58,width*.68,.023,.182,'234c4c')
                    for j in [-1,0,1]:
                        box(j*width*.29,.113*side,2.58,.122,.029,.097,contrast)
                    beam((side*(width*.5-.1),0,2.113),(side*(width*.5-.43),0,2.422),.127,'603624')
                if park and i!=1:
                    box(0,0,.435,width,.447,.1,'894c32')
                    box(0,-.28,.901,width,.093,.09,'7b462e')
                    for j in range(10):
                        u=width*(j/10-.45)
                        beam((u,-.17,.47),(u,-.28,.89),.049,'795038')
                    for j in [-1,1]:box(j*width*.31,0,.23,.095,.288,.46,'664431')
        beam((0,0,3.1),(0,0,4.38),.218,'643723')
        for s in [1,.69,.36]:
            q=ring(0,0,s*r,n,off=angle)
            for i,a in enumerate(q):
                beam((*a,2.95+(1-s)**2),(*q[i-1],2.95+(1-s)**2),.138,'714430')
        for x,y in cols:beam((x,y,2.83),(0,0,4.23),.102,'724736')
    with material('Tile'):
        canopy(n,3.14 if n==6 else 3.6,3.104,angle,1.54 if n==6 else 1.45,contrast)
