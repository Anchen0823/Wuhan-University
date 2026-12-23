"""A few high detail, reused broadleaf trees and nearby street context for the courtyard."""
import bpy, math, random,sys, json
import numpy as np
from mathutils import Vector
from pathlib import Path
from math import sin,cos,pi,tau,hypot,sqrt,atan2
import geom as G, architecture as A, modern as M, guoruan as U, layout as L
from west_site import local_z as grade
from geom import group,material as mat,frame,placement,box,beam,shape,prism,face,cyl
r=random.Random(171)
def leaf_patch(center,w,h,count,style):
    cols=[('49642b','789049','5c7b2c','6b863e','394f23','587436','486128','79933d'),('547344','5b803c','6b8e49','4e703a','637b35','879440','80954b','547b3d'),('586e27','486333','64843d','718f4c','88a34e','607c29','7d9132','677935')][style%3]
    vx=[];fs=[];cs=[]
    for i in range(count):
        t=r.random()*tau
        rnd=r.random()**.43
        dz=r.uniform(-.95,.97)
        base=rnd*w*math.sqrt(1-dz*dz)
        x=center[0]+base*cos(t);y=center[1]+base*sin(t);z=center[2]+dz*h*rnd
        yaw=t+r.uniform(-1.44,1.44)
        pitch=r.uniform(-1.13,.71)+dz*.41
        c,s=cos(yaw),sin(yaw)
        a=r.uniform(.095,.214)
        b=a*r.uniform(.21,.34)
        roll=r.uniform(-.83,.83)
        ax=a*cos(pitch)*c;ay=a*cos(pitch)*s;az=a*sin(pitch)
        u=-s*b*cos(roll);v=c*b*cos(roll);q=sin(roll)*b
        j=len(vx)
        for d,f,k in [(0,0,0),(.38,1,.24),(.58,0,.06),(1,0,-.45),(.48,-1,.21)]:
            vx.append((x+d*ax+f*u,y+d*ay+f*v,z+d*az+q*f+k*b))
        fs.extend([(j,j+1,j+2),(j+1,j+3,j+2),(j+2,j+3,j+4),(j,j+2,j+4)])
        cs.extend([r.choice(cols)]*4)
    with mat('Leaves'):shape(vx,fs,cs)
def design(n):
    group('香樟样树 '+str(n))
    def branch(a,b,r0,r1):A.tube(a,b,r0,r.choice(['695d49','72654d','736754','514c43']),7,r1)
    with mat('Bark'):
        x,y=r.uniform(-.15,.15),r.uniform(-.19,.19)
        branch((0,0,-.12),(x,y,1.81),.212,.146)
        for k in range(6):
            d=k*1.047
            branch((.335*cos(d),.335*sin(d),-.023),(x*.284,y*.284,.376),.071,.109)
        trunk=Vector((x,y,1.71))
        for i in range(12):
            a=i*2.399+1.27*n
            u=Vector((cos(a),sin(a),0))
            perp=Vector((-sin(a),cos(a),0))
            m=trunk+u*r.uniform(.41,1.16)+Vector((0,0,1.+i*.217))
            branch(trunk,m,.089,.056)
            top=m+u*r.uniform(.286,.814)+Vector((0,0,r.uniform(.42,1.34)))
            branch(m,top,.057,.034)
            for j in range(6):
                v=top.lerp(m,.46 if j<3 else .04)
                tip=v+u*r.uniform(.1,1.1)+perp*r.uniform(-.98,.98)+Vector((0,0,r.uniform(.09,1.28)))
                branch(v,tip,.029,.011)
                for t in range(4):
                    angle=t*1.57+r.uniform(-.66,.66)
                    end=tip+Vector((.484*cos(angle),.45*sin(angle),r.uniform(-.265,.44)))
                    branch(tip,end,.009,.003)
                    if t==0:leaf_patch(tip,.79,.724,95,n)
                    leaf_patch(end,.392,.36,41,n)
def context():
    # Use the original mapped footprints for small buildings at the west end.
    rows=json.loads((Path(__file__).resolve().parents[2]/'model/map.json').read_text('utf8'))['buildings']
    x,y,z,a=L.c4
    def local(p):
        u,v=p[0]-x,p[1]-y
        return (u*cos(a)+v*sin(a),-u*sin(a)+v*cos(a))
    group('西侧楼群 · 外轮廓')
    for key,p,holes,meta in rows:
        if key not in (104218574,1047817723,1480944408,104450742):continue
        outline=G.ccw([local(t) for t in p])
        height={104218574:14.26,1047817723:14.3,1480944408:19.14,104450742:25.15}[key]
        levels=round(height/3.54)
        with mat('Back Plaster'):
            prism(outline,-2.7,height,'c2bfb4','8f918c')
        for i,v0 in enumerate(outline):
            v1=outline[(i+1)%len(outline)]
            l=hypot(v1[0]-v0[0],v1[1]-v0[1]);n=max(1,round(l/3.15))
            if l<1.5:continue
            with frame((v0[0]+v1[0])/2,(v0[1]+v1[1])/2,atan2(v1[1]-v0[1],v1[0]-v0[0])):
                box(0,-.109,height,l+.275,.326,.24,'dedacf')
                for j in range(levels):
                    z=height*(j+.23)/levels
                    box(0,-.081,z-.716,l,.156,.09,'c6c2b7')
                    for u in M.positions(l,n):
                        M.glass(u,-.016,z,l/n*.63,1.875,3,2,bar=.043,rim='cecbc1',deep=True)
                        if r.random()<.32:box(u+.52,-.201,z-.41,.77,.376,.51,'c5c7c6')
                        box(u,-.06,z-.078,l/n*.65,.19,.086,'ccc9bf')
    group('院外人行道')
    with mat('Bitumen'):U.grade_patch(-37.95,-30.5,-35,9,2,.084,('747a79',))
    for x in [-31.23,-36.8,39.62]:
        for y in range(-29,1,3):
            beam((x,y,grade(x,y)+.131),(x,y+2.998,grade(x,y+2.998)+.131),.181,'a8a7a3')
    for x in (-35.99,-31.18,37.03,40.25):
        ys=range(-31,1,1) if x<0 else range(-52,4,1)
        for j in ys:
            if x<0 and -27<j<-15:continue
            h=grade(x,j)
            with mat('Bark'):
                A.tube((x,j,h),(x,j,h+.46),.032,'71675a')
            for i in range(4):
                leaf_patch((x+r.uniform(-.24,.25),j+r.uniform(-.39,.36),h+r.uniform(.308,.538)),.367,.314,55,0)
    # Small shadow-catching flecks along the verge, built as individual blades.
    vs=[];fs=[];cs=[]
    with mat('Leaves'):
        for i in range(1830):
            x=r.choice([r.uniform(-54,-38),r.uniform(-31.65,-30.7),r.uniform(36.8,42.72)])
            y=r.uniform(-36,1.1)
            h=grade(x,y)+.065
            if x<-36 and y<-22.5:continue
            for j in range(8):
                a=r.random()*tau
                rr=r.random()*.16;u=x+cos(a)*rr;v=y+sin(a)*rr
                b=r.uniform(.045,.199)
                k=len(vs)
                vs.extend(((u-.011,v,h),(u+.013,v+.006,h),(u+b*.536*cos(a),v+b*.55*sin(a),h+b)))
                fs.append((k,k+1,k+2));cs.append(r.choice(('728f40','7f893d','556c29','61653f')))
        shape(vs,fs,cs)
def generate():
    for i in range(3):design(i)
    context()
    beyond()
    G.realize()
    for k in range(3):
        source=[o for o in bpy.context.scene.objects if o.name.startswith('香樟样树 '+str(k)+' / ')]
        pts=[(-33,y,r.uniform(.91,1.28)) for y in range(-47,12,8) if y>=-21]
        pts.extend([(38.7,y,r.uniform(.68,.91)) for y in [-45,-39,-33,-26,-18,-11,-3,11]])
        pts.extend([(-39.1,y,r.uniform(1.2,1.72)) for y in [-21,-15,-9,-4]])
        pts.extend([(-51.2,y,r.uniform(1.19,2.16)) for y in [-21,-15,-9]])
        pts.extend([(-60.2,y,r.uniform(1.21,2.36)) for y in [-22,-16,-9]])
        pts.extend([(-43.6,y,r.uniform(.91,1.326)) for y in [-18,-11]])
        pts.extend([(44.3,y,r.uniform(.78,.93)) for y in [-38,-32,-20]])
        pts.extend([(-54.6,y,r.uniform(.61,.87)) for y in [-22,-18,-15,-11,-8]])
        pts.extend([(x,-56.12,r.uniform(.91,1.97)) for x in [32.8,38.1,42.76,46.9,55.1,62.4,69.66,73.1]])
        pts.extend([(38.11,y,r.uniform(.62,.81)) for y in [-48.88,-42.66,-29.4]])
        pts.extend([(37.25,y,.65) for y in [-23,-30.5]])
        pts.extend([(x,-42+r.uniform(-3,3),r.uniform(.91,1.67)) for x in [47.29,52.2,56.46,62.24,67.26,72.34,77.9,82.22,89.3]])
        pts.extend([(94.32,y,r.uniform(1.3,1.89)) for y in [-45,-39,-34,-29,-24,-19,-15,-9]])
        for j,(x,y,sc) in enumerate(pts):
            if j%3!=k:continue
            a=r.uniform(0,tau)
            xy=r.uniform(.88,1.12)*sc
            for src in source:
                ob=src.copy();src.users_collection[0].objects.link(ob)
                ob.location=(x,y,grade(x,y)+.065);ob.scale=(xy,xy,sc)
                ob.rotation_euler[2]=a
        for src in source:bpy.data.objects.remove(src,do_unlink=True)


def beyond():
    # Backdrop hedges within the study's limits. These distant silhouettes
    # close the short view behind the trees; their locations aren't surveyed.
    # The south street is visible between the houses. This backdrop stays
    # in the courtyard pass. Campus mode uses the original mapped footprint.
    group('远景 · 南侧街口')
    with mat('Bitumen'):
        U.grade_patch(24,83,-55.6,-50.81,2,.082,('777a79','858480'))
        U.grade_patch(40.9,46.86,-50.81,-43.56,1.8,.074,('858581',))
        U.grade_patch(30,78,-60.72,-55.6,1.7,.075,('777777',))
    for x in [43.18,47.39,49.94,52.68,55.72,62.92,66.32]:
        U.sedan(x,-48.43,pi/2)
    # A distant vertical screen follows the two northwestern edges of
    # OSM 306407533. Only the visible silhouette and column rhythm are
    # inferred. The conflicting storey and height tags are not a survey.
    for a,b in [((29.27,-103.78),(42.46,-67.9)),((42.46,-67.9),(67.52,-69.04)),
                ((67.52,-69.04),(97.49,-71.96))]:
        dx=b[0]-a[0];dy=b[1]-a[1]
        width=hypot(dx,dy)
        with frame(*a,atan2(dy,dx)):
            with mat('Back Plaster'):
                box(width/2,-2.51,8.36,width,5,14.7,'a08e7d')
                for j in range(8):
                    box(width/2,.036,3.71+1.47*j,width,.062,.039,'70645b')
                for j in range(round(width/1.8)):
                    box(1.8*j,.053,9,.055,.045,12.56,'7b6a61')
                for j in range(5):
                    box(width/2,-1.11,16.52+4.1*j,width,2.23,1.32,'777a79')
                for j in range(3):
                    box(width*(j+.5)/3,.125,18.88,.71,.66,31.05,'b6ac9a')
                box(width/2,.141,8.43,width,.44,.332,'afaa9c')
                for j in range(round(width/.86)+1):
                    box(.86*j,.111,23.52,.115,.287,17.78,'d3d5d4')
            with mat('Glazing'):
                box(width/2,-.25,23.55,width,.424,17.97,'385365')
            with mat('Back Plaster'):
                box(width/2,.303,32.553,width,.45,.247,'bebcb5')
    group('远景 · 边界植被')
    with mat('Back Plaster'):
        for j in range(12):
            y=-43+4*j
            box(-61.55,y,1.65,.47,4.013,7.14,'74746b')
            box(-61.48,y,5.27,.68,4.1,.123,'9a9a83')
            box(-61.28,y+2,1.66,.25,.27,7.19,'999b86')
        for j in range(20):
            box(95.5,-60.2+j*3.95,1.87,.56,3.97,9.03,'727768')
        for j in range(20):
            x=25+3.66*j
            box(x,-60.5,1.11,3.69,.35,3.4,'898776')
            box(x,-60.53,2.81,3.68,.46,.068,'a1a289')
    with mat('Leaves'):
        for i in range(33):
            y=r.uniform(-29,-4)
            x=r.uniform(-54,-48)
            M.oval(x,y,grade(x,y)+.82,2.2,1.7,1.44,r.choice(['2d4720','374726','3f5028']),9,5)
            for j in range(5):
                leaf_patch((x+r.uniform(-2.25,2.25),y+r.uniform(-2.1,2.1),grade(x,y)+r.uniform(1.08,2.33)),.73,.685,118,r.randrange(3))
    group('墙脚 · 青苔与野草')
    with mat('Leaves'):
        for x,y in [(27.1,-29.27),(28,-29.18),(-27.9,-29.15),(23.17,-9.88),(29.41,-16.18),(29.61,-11.02),(29.68,-21.64),(-23.4,-9.83),(8.7,-9.81),(20.4,-9.815),(28.94,-9.954),(29.26,-26.84),(-29.47,-10.13)]:
            for j in range(r.randint(12,32)):
                u=x+r.uniform(-.231,.224);v=y+r.uniform(-.088,.058)
                z=grade(u,v)+.079
                a=r.random()*tau
                t=r.uniform(.028,.128)
                face([(u-.011,v,z),(u+.012,v-.01,z),(u+cos(a)*t,v+sin(a)*t,z+t*r.uniform(.64,1.7))],r.choice(['87763e','897e32','576337','566239']))
    # A few larger leaves in shade. The north half is drained to the grates.
    with mat('Litter'):
        for i in range(375):
            x=r.uniform(-27.6,30.1)
            y=r.choice((r.uniform(-28.9,-10.4),r.gauss(-15.7,.658),r.gauss(-23.2,.43),r.uniform(-28.9,-10.4)))
            z=grade(x,y)+(.119 if min(abs(x+17.87),abs(x-11.39))<1.37 else .091)
            a=r.random()*tau;w=r.uniform(.026,.071)
            u=cos(a)*w;v=sin(a)*w
            shape([(x+u,y+v,z+.011),(x+.17*u-.54*v,y+.17*v+.54*u,z+.007),(x,y,z+.001),(x-.92*u,y-.92*v,z+.004),(x+.31*v,y-.31*u,z+.006)],[(0,1,2),(2,1,3),(2,3,4),(0,2,4)],r.choice(['816A36','945622','845325','c4934b','685332','685228']))
