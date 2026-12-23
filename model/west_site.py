"""Grading of the west residence courts and the two connections to Xinghu.

All heights in scene metres. Knots fit the broad Terrarium gradients, then
allow for the level dormitory thresholds, the mapped steps and the existing
Xinghu and track decks. They are design estimates, not a topographic survey.
"""
import numpy as np
from math import cos,sin,hypot,ceil
from random import Random
import layout as L

# West to east, south to north. The hill is between the two lower roads.
xs=[-1046,-1028,-970,-959,-920,-895,-883,-857,-842,-821,-800,-783,-767,-753.27,-741.95,-723,-698,-674,-648,-640]
sections=[
 (-1212,[16,15.8,15.8,16,17,17.2,17.4,17.5,16.7,15.5,14.3,13.4,13,13,13,12.7,11.8,10.9,11.4,12.2]),
 (-1192,[15.6,15.1,15.1,15.2,15.7,16.5,16.9,17.3,17,16,15,14.2,13.5,13,12.5,11.8,10.9,10.6,11.7,12.6]),
 (-1186,[15.4,14.8,14.8,14.8,15.4,16.3,16.6,17.3,17.2,16.5,15.8,14.8,13.7,13.2,12.4,11.7,10.7,10.5,11.7,12.6]),
 (-1169,[15,14.1,14.1,14.1,14.1,15.4,16.1,17.5,17.6,17.6,17,15.8,14.4,13.5,12,11,10.9,11.2,13.9,15.9]),
 (-1158,[14.7,13.68,13.63,13.53,13.4,14.6,15.5,17.4,17.8,17.9,17.2,16.1,14.6,13.9,11.9,11.4,11.1,11.9,14.6,16]),
 (-1150,[14.5,13.25,13.25,13.17,12.9,13.9,14.9,17.1,17.8,18.1,17.5,16.2,14.8,14.1,12,11.5,11.4,12.3,14.8,16]),
 (-1133,[14,13.2,13.2,12.86,12.3,12.55,13.7,16.2,17.3,18.1,17.6,16.2,14.6,13.2,12.2,11.9,12,13.3,15.3,16]),
 (-1121,[13.6,12.61,12.26,12.05,11.58,11.85,12.9,15,16.1,17.6,17.4,16.2,14.8,13.3,12.3,12,12.2,13.8,15.6,16]),
 (-1101,[13,11.75,10.63,10.53,10.52,11.1,12.1,14.1,15.3,16.9,16.9,16.2,14.9,13.6,12.6,12.2,12.8,14.65,15.9,16]),
 (-1089,[12.7,11.5,10,9.8,10.2,11.02,11.65,13.4,14.6,16.13,16.6,15.9,14.7,13.8,13.1,12.8,13.6,15.2,15.98,16]),
 (-1062,[12.4,11.4,9.9,9.8,10,10.96,11.24,12.3,13.3,14.7,15,14.4,14,13.7,13.6,13.6,14.5,16,16.5,16.3]),
 (-1033,[12.4,11.4,9.7,9.7,10,11.2,11.4,11.8,12,12.4,12.5,12.7,12.8,12.9,12.9,13,14.1,15.7,16,16]),
]
def surface(x,y):
    """Bilinear interpolation, identical for individual props and terrain arrays."""
    yk=np.array([r[0] for r in sections])
    data=np.array([r[1] for r in sections])
    ix=np.clip(np.searchsorted(xs,x),1,len(xs)-1)
    iy=np.clip(np.searchsorted(yk,y),1,len(yk)-1)
    xx=np.array(xs)
    u=np.clip((x-xx[ix-1])/(xx[ix]-xx[ix-1]),0,1)
    v=np.clip((y-yk[iy-1])/(yk[iy]-yk[iy-1]),0,1)
    def row(j):return data[j,ix-1]*(1-u)+data[j,ix]*u
    h=row(iy-1)*(1-v)+row(iy)*v
    # The south side of the lake is an existing raised platform.
    return h+(16-h)*np.clip((x+667)/25,0,1)*np.clip((y+1224)/15,0,1)

def terrain(x,y,h):
    def blend(l,r,b,t,w,z):
        weight=np.clip(1-np.maximum(np.maximum(l-x,x-r),np.maximum(b-y,y-t))/w,0,1)
        return h+(z-h)*weight
    h=blend(-1040,-640,-1210,-1039,21,surface(x,y))
    h=blend(-993,-907,-1094,-937,9,10.19)
    h=blend(-889,-855,-1083,-1042,4,11.82)
    # Make room for an actual descent to the track. The old overlapping
    # terrace falloffs otherwise form a steep berm at the end of the street.
    h=blend(-491,-464,-1110,-1094,9,
            np.interp(x,[-491,-486,-477,-470,-464],[16,15.78,14.18,13.11,13]))
    return h

def local_z(u,v):
    x,y,z,a=L.c4
    return float(surface(x+u*cos(a)-v*sin(a),y+v*cos(a)+u*sin(a)))-z

def planting():
    r=Random(202612)
    x,y,_,a=L.c4
    for u,ys in [(38.7,[-45,-39,-33,-26,-18,-11,-3,11]),
                 (-33,range(-47,12,8)),(25.5,[-51,13]),
                 (44.3,[-37,-32,-20]),(98.5,[-38,-30,-24,5,12]),
                 (8,[-51]),(-12,[-51]),(-21,[-51])]:
        for v in ys:
            yield x+u*cos(a)-v*sin(a),y+v*cos(a)+u*sin(a),r.uniform(5.4,8.6),6
    for a,b in [(-952,-1113.4),(-940,-1112.2),(-928,-1115.6),(-917,-1115.6),(-906,-1115.6)]:
        yield a,b,r.uniform(6,9),6
    for a in [-880,-866,-855,-840,-826,-814,-804]:
        yield a,-1086.35,r.uniform(6.4,9.7),6
    for a in [-731,-724,-713,-701,-689,-680,-662,-651,-644]:
        for b in [-1106.25,-1096.75]:
            if b<-1100 or not -731<a<-682:
                yield a,b,r.uniform(7.3,10.7),6 if r.random()<.82 else 7
    for a in [-903,-899]:
        for b in range(-1091,-928,11):
            yield a+r.uniform(-1,1),b+r.uniform(-1,1),r.uniform(7.3,12.2),6 if r.random()<.87 else 7
    for b in range(-1172,-1102,8):
        yield -734.85,b,r.uniform(7.4,11.8),6
    for b in [-1181,-1172,-1161,-1140,-1132,-1123,-1114,-1107]:
        # The former northern three stems lay within the dorm footprint.
        x=-746.2 if b>-1147 else -754.6
        if b>-1126:x,b={-1123:(-751,-1132),-1114:(-751,-1142),-1107:(-746,-1157)}[b]
        yield x,b,r.uniform(7,10.2),6
    for b in [-1145,-1135,-1125,-1116,-1108]:
        yield -786.75,b,r.uniform(6.7,9.2),6
    for a in range(-882,-794,9):
        if -854<a<-846:continue
        yield a,-1093.15,r.uniform(6.5,9.8),6
    for a in range(-1041,-973,7):
        yield a,-1220+r.uniform(-1.7,1.7),r.uniform(7,9.7),6 if r.random()<.7 else 7
    for a in range(-1024,-973,8):
        yield a,-1124.91+r.uniform(-.71,.71),r.uniform(6.7,10.4),6
    for a in [-1036,-1033,-1042]:
        for b in [-1157,-1153,-1161]:yield a,b,r.uniform(6,9),6
    for a in [-942,-933,-922,-911,-904]:
        yield a,-1174.52,r.uniform(4.6,7.8),6
    # Soft edge beyond the curve; keep the footway and the oval open.
    for a in range(-979,-922,7):
        yield a+r.uniform(-.61,.61),-1101.43+r.uniform(-.78,.78),r.uniform(8.6,12.5),6
    for a in [-972,-963,-947,-932]:
        yield a,-1108.65+r.uniform(-.76,.8),r.uniform(6.9,9.43),7
    for a in [-991,-985,-977,-971,-963,-955,-948,-939,-930,-922,-913]:
        yield a,-930.6+r.uniform(-1.2,1.2),r.uniform(9.67,14.7),6
    for a,b in [(-988,-1097.5),(-982,-1096),(-973,-1098),(-920,-1094.75),(-914,-1093.55)]:
        yield a,b,r.uniform(7,10.7),6

# The route follows the mapped centre lines, rounding tight corners before
# sampling. Store the actual triangulated ground under the camera in the web app.
def walk(height):
    path=[(-986.5,-1158),(-964.67,-1157.54),(-965.57,-1120.56),(-919.13,-1119.53),
          (-894.65,-1119.07),(-894.69,-1089.64),(-849.81,-1089.28),(-794.92,-1088.57),
          (-783.26,-1104.74),(-782.45,-1149.96),(-753.27,-1149.22),(-741.18,-1148.91),
          (-740,-1123),(-740.15,-1101),(-670.28,-1101.26),(-639.64,-1101.32),
          (-568.69,-1101.53),(-491.5,-1101.55),(-472.5,-1101.6)]
    pts=[path[0]]
    for a,b,c in zip(path,path[1:],path[2:]):
        def near(p):
            dx,dy=p[0]-b[0],p[1]-b[1]
            # Finish the stair flight before turning north. Cutting this
            # corner at the road bend radius would cross the last handrail.
            d=min(.24,(2.21 if b==(-741.18,-1148.91) else 3.2)/hypot(dx,dy))
            return b[0]+dx*d,b[1]+dy*d
        left,right=near(a),near(c)
        for t in (0,.33,.67,1):
            pts.append(tuple((1-t)**2*s+2*t*(1-t)*m+t*t*e for s,m,e in zip(left,b,right)))
    pts.append(path[-1])
    res=[]
    for (x,y),(a,b) in zip(pts,pts[1:]):
        steps=ceil(hypot(x-a,y-b)/2)
        for j in range(steps):
            u,v=x+(a-x)*j/steps,y+(b-y)*j/steps
            res.append([round(u,2),round(v,2),round(height(u,v),2)])
    u,v=pts[-1]
    return res+[[u,v,round(height(u,v),2)]]
