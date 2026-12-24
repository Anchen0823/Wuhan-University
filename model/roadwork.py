"""Road, kerb and planting geometry in the campus frame, in metres.

All markings and drain fixtures use the finished road's two triangular
facets. Lengths are measured along the mapped centreline, not along X.
"""
from bisect import bisect_right
from math import ceil, cos, hypot, sin, tau
from random import Random
from geom import material, shape, face, beam, box, cyl
from modern import limb


def mix(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))


class Road:
    def __init__(self,path,width,level,layer,junctions):
        self.half=width*.5
        self.frame=path
        self.lengths=[0.]
        self.spans=[]
        self.nodes=[]
        for x,y,nx,ny in path:
            section=[]
            for side in (-self.half,0.,self.half):
                u,v=x+nx*side,y+ny*side
                section.append((u,v,level(u,v)+layer))
            self.nodes.append(section)
        for a,b in zip(path,path[1:]):
            d=hypot(a[0]-b[0],a[1]-b[1])
            p=self.lengths[-1]
            self.lengths.append(p+d)
            if any((c[0]-u)**2+(c[1]-v)**2<3.27**2 for u,v in junctions for c in (a,b)):
                continue
            if self.spans and self.spans[-1][1]==p:self.spans[-1][1]=p+d
            else:self.spans.append([p,p+d])

    def at(self,d,w,z=0):
        i=max(0,min(len(self.frame)-2,bisect_right(self.lengths,d)-1))
        t=(d-self.lengths[i])/(self.lengths[i+1]-self.lengths[i])
        j=int(w>=0)
        s=w/self.half+1-j
        a,b=self.nodes[i][j:j+2]
        c,e=self.nodes[i+1][j:j+2]
        # Split along a-e just like the actual road triangles.
        u=min(s,t)
        pts=[k+t*(q-k)+s*(l-k)+u*(r-q-l+k) for k,l,q,r in zip(a,b,c,e)]
        pts[2]+=z
        return tuple(pts)

    def uv(self,d,w):
        # One metre frame shared by asphalt, dashes and drains. A V band
        # identifies the cross section. glTF flips Blender's V coordinate.
        assert -.5<d<191.5 and abs(w)<4
        return (w+4.)/8.,1.-(d+.5+192*self.band)/768.

    def ribbon(self,d1,d2,left,right,col,lift=.013):
        if d2<=d1:return
        if left>right:left,right=right,left
        # Include stations on the inside of a bend. A long single quad
        # could disappear inside the convex parts of the hill.
        cuts=[d1]+self.lengths[bisect_right(self.lengths,d1):bisect_right(self.lengths,d2-1e-5)]+[d2]
        for p,q in zip(cuts,cuts[1:]):
            if q-p<.001:continue
            s=[(p,left),(q,left),(q,right),(p,right)]
            shape([self.at(x,y,lift) for x,y in s],[(0,1,2),(0,2,3)],col,
                  uv=[self.uv(x,y) for x,y in s])

    def kerb(self,start,end,side,foot,rng):
        n=max(1,round((end-start)/(.84 if foot else .975)))
        # Vertical outer face, eased two-stage top, shallow hinge at each bay.
        h=.071 if foot else .128
        u=.058 if foot else .083
        profile=[(-u,-.098),(u,-.098),(u,h-.013),(u-.013,h),(-u+.022,h),(-u,h-.022)]
        faces=[tuple(range(5,-1,-1)),tuple(range(6,12))]
        faces.extend((i,(i+1)%6,(i+1)%6+6,i+6) for i in range(6))
        for k in range(n):
            a=start+k*(end-start)/n+.008
            b=start+(k+1)*(end-start)/n-.008
            if b<=a:continue
            pts=[self.at(d,self.half*side+v,w) for d in (a,b) for v,w in profile]
            tone=rng.choice(('9d9e99','a4a5a0','adaea7','989c97','9d9d98'))
            shape(pts,faces,[tone,tone,'666b67',tone,'c0c0b6','b8b8ae','c4c3b8',tone])

    def berm(self,start,end,side):
        """Low, broken ridges against the kerb, clear of drain mouths."""
        if end-start<1.1:return
        rng=Random(round((self.nodes[0][1][0]+start)*701)+side)
        samples=ceil((end-start)/.197)
        drains=[start+4.7+j*18 for j in range(ceil((end-start-5)/18))
                if (-1)**j==side and start+4.7+j*18<end-.45]
        emit=[];faces=[];tones=[]
        profile=[(1.0,-.015),(.797,.177),(.43,.775),(.179,1.),(.0,.76)]
        previous=False
        for i in range(samples+1):
            d=start+(end-start)*i/samples
            gap=min(d-start,end-d,min((abs(d-q)-.539 for q in drains),default=1.))
            edge=max(0.,min(1.,gap/.43))
            pile=.613+.243*cos(2.7*d+side)+.235*sin(1.277*d)-.132*sin(7.3*d+side)
            size=max(0.,pile+rng.uniform(-.165,.12))
            w=(.085+.289*size)*edge
            height=(.014+.105*size)*edge
            for f,z in profile:
                u=self.half-.057-w*f
                dz=-.015 if f==1 else max(-.014,height*z+rng.uniform(-.009,.009)-.004)
                emit.append(self.at(d,u*side,dz))
            if i and (previous or edge>.05):
                for q in range(4):
                    k=(i-1)*5+q
                    faces.append((k,k+5,k+6,k+1)[::side])
                    tones.append(('aaa8a2','c9caca','dde0df','e3e6e5')[q])
            previous=edge>.05
        with material('SnowCap'):
            shape(emit,faces,tones)

    def grate(self,d,w):
        # Cast-iron rectangular grate, slot floors, shoulder and lifting eyes.
        with material('Drain'):
            for a,b,z,c in [(.444,.212,.021,'666660'),(.409,.191,.027,'313430')]:
                self.ribbon(d-a,d+a,w-b,w+b,c,z)
            for x in (-.396,-.033,.033,.396):
                self.ribbon(d+x-.016,d+x+.016,w-.18,w+.18,'797975',.038)
            for i in range(9):
                t=w+(i-4)*.041
                self.ribbon(d-.385,d+.385,t-.008,t+.008,'83847b',.036)

    def lid(self,d,w,ring=True):
        # The painted annulus, iron dish and ribs all conform to crossfall.
        def point(r,i,z):
            a=i*tau/32
            return self.at(d+r*cos(a),w+r*sin(a),z)
        def coord(r,i):
            a=i*tau/32
            return self.uv(d+r*cos(a),w+r*sin(a))
        with material('Drain'):
            for a,b,h,col in [(.331,.402,.018,'424342'),(.293,.36,.028,'c9ad70' if ring else '8c8b82'),
                              (.268,.295,.022,'383a38')]:
                pts=[point(r,i,h) for r in (a,b) for i in range(32)]
                shape(pts,[(k,k+32,32+(k+1)%32,(k+1)%32) for k in range(32)],col,
                      uv=[coord(r,i) for r in (a,b) for i in range(32)])
            shape([self.at(d,w,.022)]+[point(.272,i,.022) for i in range(32)],
                  [(0,k+1,(k+1)%32+1) for k in range(32)],'5d605b',
                  uv=[self.uv(d,w)]+[coord(.272,i) for i in range(32)])
            for i in range(-5,6):
                t=w+i*.04
                b=max(0,.241**2-(i*.04)**2)**.5
                self.ribbon(d-b,d+b,t-.007,t+.007,'818278',.036)
                self.ribbon(d+i*.04-.007,d+i*.04+.007,w-b,w+b,'72756e',.033)
            for s in [-1,1]:
                self.ribbon(d-.052,d+.052,w+.241*s-.018,w+.241*s+.018,'202629',.042)

    def lay(self,foot,mark,parking):
        self.band=3 if foot else 2 if parking else 1 if mark else 0
        rng=Random(round(self.nodes[0][0][0]*127+self.nodes[0][0][1]*312))
        with material('FootSlab' if foot else 'Bitumen'):
            for i,(a,b) in enumerate(zip(self.nodes,self.nodes[1:])):
                for j in (0,1):
                    col=rng.choice(('aea99f','aba79d','afaaa0')) if foot else ('716f6a' if mark else '777776')
                    shape([a[j],b[j],b[j+1],a[j+1]],[(0,1,2),(0,2,3)],col,
                          uv=[self.uv(self.lengths[k],self.half*s) for k,s in
                              [(i,j-1),(i+1,j-1),(i+1,j),(i,j)]])
        for start,end in self.spans:
            if end-start<.15:continue
            with material('Stone'):
                for s in (-1,1):self.kerb(start,end,s,foot,rng)
            if not foot:
                for s in (-1,1):self.berm(start,end,s)
            with material('Marking'):
                if foot:
                    for j in (-1,1):
                        c=j*self.half/3
                        self.ribbon(start,end,c-.009,c+.009,'838177')
                    for j in range(3):
                        left=-self.half+2*j*self.half/3
                        d=start+.24+.627*(j%2)
                        while d<end-.02:
                            self.ribbon(d,d+.018,left,left+2*self.half/3,'847e74')
                            d+=1.254
                elif mark:
                    # Station the paint in metres so a small geometry edit
                    # cannot double the length of a dash at a polyline node.
                    d=start+.44
                    while d<end-.5:
                        self.ribbon(d,min(end,d+1.87),-.062,.062,
                                    rng.choice(('dfb159','d8a556','e2b766')))
                        d+=4.52
                if not foot:
                    for s in (-1,1):
                        v=s*(self.half-.148)
                        self.ribbon(start,end,v-.026,v+.026,'565450')
                    if parking:
                        for s in (-1,1):
                            v=1.47*s
                            self.ribbon(start,end,v-.052,v+.052,'e1dfce')
                            for d in (start+.016,end-.146):
                                self.ribbon(d,d+.116,v,self.half*s,'e5e1cd')
            if foot:continue
            length=end-start
            for j in range(ceil((length-5)/18)):
                d=start+4.7+j*18
                if d<end-.45:self.grate(d,(-1)**j*(self.half-.35))
            if length<13:continue
            d=start+min(length*.61,13.84)
            self.lid(d,.64 if mark else -.48,mark)
            if mark and end-d>4.12:self.lid(d+2.744,-.776)
            if length>43:self.lid(end-12.3,.534,mark)


def stair_rail(length,y,rise):
    """Bent handrail ends, separate intermediate bars and bolted shoes."""
    n=ceil(length/1.46)
    def tube(p,q,r,c='5c6866',sides=9):
        limb(p,q,[(0,r),(1,r)],c,sides)
    with material('Metalwork'):
        tube((0,y,1.071),(length,y,rise+1.071),.038,'909a98',14)
        tube((0,y,.365),(length,y,rise+.365),.022,'62706d')
        for end,z in [(0,0),(length,rise)]:
            s=1 if end else -1
            line=[(end,y,z+1.071),(end+.114*s,y,z+1.071),
                  (end+.164*s,y,z+1.047),(end+.178*s,y,z+.989),
                  (end+.165*s,y,z+.937),(end+.105*s,y,z+.908),(end,y,z+.902)]
            for p,q in zip(line,line[1:]):tube(p,q,.036,'879491',12)
        for i in range(n+1):
            d=length*i/n
            z=rise*i/n
            cyl(d,y,z+.626,.037,.873,'67736e',10)
            for h in (.269,.994):cyl(d,y,z+h,.044,.051,'929e98',10)
            box(d,y,z+.212,.139,.142,.046,'5f6d68')
            for s in (-1,1):cyl(d,y+s*.057,z+.243,.013,.017,'a3aba4',6)
            if i==n:continue
            for j in range(1,9):
                t=(i+j/9)/n
                cyl(length*t,y,rise*t+.71,.014,.698,'6b7771',6)


def beds(height):
    """Retaining faces and tree surrounds. Coordinates match west_site.planting."""
    rng=Random(5414)
    def edge(x,y,u,v,h=.32):
        n=ceil(hypot(x-u,y-v)/1.03)
        for k in range(n):
            a,b=mix((x,y),(u,v),k/n)
            c,d=mix((x,y),(u,v),(k+1)/n)
            p,q=height(a,b),height(c,d)
            with material('Stone'):
                beam((a,b,p+h/2-.037),(c,d,q+h/2-.037),h+.076,'676867')
                beam((a,b,p+h+.009),(c,d,q+h+.009),.102,rng.choice(('9c9c97','969691','a4a49e')))

    def surround(x,y,support=False):
        z=height(x,y)
        with material('Stone'):
            for a,b in [(.637,.087),(.536,.042)]:
                for s in (-1,1):
                    for u,v in [((x-a,y+s*a),(x+a,y+s*a)),((x+s*a,y-a),(x+s*a,y+a))]:
                        beam((*u,height(*u)+.167),(*v,height(*v)+.167),b,'93948f' if a>.6 else '494b46')
        with material('Foliage'):
            cyl(x,y,z+.066,.546,.196,'564f40',14)
            for j in range(19):
                a=j*2.4
                r=rng.uniform(.213,.495)
                box(x+r*cos(a),y+r*sin(a),z+.171,rng.uniform(.038,.081),.023,.009,
                    rng.choice(('837555','978563','696443')),a)
        if not support:return
        with material('Timber'):
            for j in range(3):
                a=tau*j/3+.334
                u,v=cos(a),sin(a)
                p=(x+u*.879,y+v*.879)
                limb((*p,height(*p)),(x+u*.124,y+v*.124,z+1.882),
                     [(0,.042),(1,.038)],'746041',8)
            cyl(x,y,z+1.695,.239,.112,'38392d',12)
            cyl(x,y,z+1.798,.218,.036,'68523e',12)

    def walk(x,y,u,v,w):
        n=ceil(hypot(x-u,y-v)/.729)
        dx,dy=(u-x)/n,(v-y)/n
        k=w/(2*hypot(dx,dy))
        with material('FootSlab'):
            for j in range(n):
                p,q=x+j*dx,y+j*dy
                for side in range(3):
                    xy=[(p+t*dx-k*s*dy,q+t*dy+k*s*dx) for t,s in
                        [(0,side/1.5-1),(.989,side/1.5-1),(.989,(side+.989)/1.5-1),(0,(side+.989)/1.5-1)]]
                    shape([(*a,height(*a)+.193) for a in xy],[(0,1,2),(0,2,3)],
                          rng.choice(('a7a69f','a39f97','a8a7a0','a2a39e')))
    for x in [-880,-866,-855,-840,-826,-814,-804]:
        surround(x,-1086.35,x in (-880,-855,-826))
    for x in range(-882,-794,9):
        if not -854<x<-846:surround(x,-1093.15,x in (-873,-837,-810))
    for a,b in [(-890,-877),(-871,-853.5),(-845,-838.5),(-832,-818),(-813,-800)]:
        edge(a,-1092.04+(a+895)*.011,b,-1092.04+(b+895)*.011,.21)
    for a,b in [(-1143,-1136.1),(-1133,-1120),(-1117.7,-1105.8)]:
        edge(-733.32,a,-733.33,b,.325)
    walk(-735.37,-1144,-735.64,-1105.83,2.075)
    edge(-736.39,-1144,-736.71,-1105.83,.148)
    for y in range(-1140,-1102,8):surround(-734.85,y,y in (-1132,-1108))
    for x in [-731,-724,-713,-701,-689,-680,-662,-651,-644]:
        surround(x,-1106.25,x in (-724,-689,-662))
        if x>=-680:surround(x,-1096.75)
    for a,b in [(-979,-965),(-962,-947),(-945,-925)]:
        edge(a,-1102.57,b,-1102.61,.224)
    for p in [(-952,-1113.4),(-940,-1112.2),(-928,-1115.6),(-917,-1115.6),(-906,-1115.6)]:
        surround(*p,True)
    for x in (-971,-965,-959):
        for s in (-1,1):
            y=-1103.05+s*.161
            box(x,y,height(x,y)+.047,1.671,.336,.137,'858581')
