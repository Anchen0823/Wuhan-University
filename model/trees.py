"""Linked tree assets. 1 m prototype height, scaled to each planting."""
from geom import *
import random
def templates():
    for k in range(3):
        for j in range(8):
            group('Grove_%d_%d'%(k,j))
            r=random.Random(441+k*273+j)
            treecolors=['557547','7b954d','4c7152','8da444','719555','628249','809857','446548']
            if k==1:treecolors=['3c6851','536f48','416243','55754a','547e54','557049','49705a','426148']
            if k==2:treecolors=['f8d9de','f0a9b5','fae2d7','edacbb','facad6','fddde4','f3b9c7','f7d4da']
            def tone(f):return ''.join('%02x'%min(255,int(u*f)) for u in bytes.fromhex(treecolors[j]))
            def canopy(x,y,z,w,h,n,count):
                pts=[(x,y,z-h)];faces=[];cols=[]
                for a in range(1,count+1):
                    v=-pi/2+pi*a/(count+1)
                    for i in range(n):
                        t=tau*(i+.36*(a%2))/n
                        s=w*cos(v)*r.uniform(.84,1.18)
                        pts.append((x+s*cos(t),y+s*sin(t),z+h*(sin(v)+r.uniform(-.14,.14))))
                pts.append((x,y,z+h))
                for i in range(n):
                    a=1+i;b=1+(i+1)%n
                    faces.append((0,b,a));cols.append(tone(.65))
                    for l in range(count-1):
                        faces.append((a,b,b+n,a+n));cols.append(tone((.8+.29*l/(count-1))*r.uniform(.93,1.09)))
                        a+=n;b+=n
                    faces.append((a,b,len(pts)-1));cols.append(tone(r.uniform(1.02,1.18)))
                shape(pts,faces,cols)
            box(0,0,.23,.037,.037,.51,'66513d')
            if k==1:
                for m in range(3):
                    prism(ring(0,0,.21-.044*m,7),.31+m*.18,.34+m*.18,tone(.76))
                    pts=[(*q,.33+m*.18) for q in ring(0,0,.215-.043*m,7)]+[(0,0,.72+m*.16)]
                    shape(pts,[(u,(u+1)%7,7) for u in range(7)],tone(.8+m*.15))
            if k==0:
                canopy(.015,0,.665,.345,.367,8,4)
                for m in range(3):
                    a=m*tau/3
                    canopy(.215*cos(a),.215*sin(a),r.uniform(.47,.68),r.uniform(.168,.246),r.uniform(.17,.263),5,2)
            if k==2:
                for m in range(7):
                    a=m*tau/7;z=r.uniform(.51,.74)
                    x,y=.29*cos(a),.29*sin(a)
                    beam((0,0,.24),(x,y,z),.023,'624139')
                    beam((x*.5,y*.5,.2+z*.42),(x*1.42,y*1.42,z-.05),.013,'634636')
                    canopy(x,y,z,.241,.19,8,3)
                    for g in range(5):
                        t=r.uniform(0,tau)
                        canopy(x+.199*cos(t),y+.199*sin(t),z+r.uniform(-.105,.112),r.uniform(.08,.156),.106,6,2)
                canopy(0,0,.77,.298,.237,8,4)
                for i in range(9):canopy(.248*cos(i),.247*sin(i),r.uniform(.75,.92),.119,.118,7,2)


                for i in range(255):
                    t=r.uniform(0,tau); u=r.uniform(-1.42,1.48)
                    s=.52*cos(u)**.67*r.uniform(.91,1.07)
                    x,y,z=s*cos(t),s*sin(t),.65+.293*sin(u)
                    scale=r.uniform(.012,.045)
                    q=[(a,b,z+r.uniform(-.015,.015)) for a,b in ring(x,y,scale,4,off=t)]
                    q+=[(x,y,z+scale),(x,y,z-scale)]
                    shape(q,[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(1,0,5),(2,1,5),(3,2,5),(0,3,5)],tone(r.uniform(.87,1.19)))
    streetscape()


def streetscape():
    """Linked higher detail trees for the walking cameras, about one metre tall."""
    for j in range(8):
        r=random.Random(841+j*37)
        group('Grove_3_%d'%j)
        green=['648244','607c3c','6d883f','50723f','597b43','7a9348','56743e','70904d'][j]
        def shade(f):
            return ''.join('%02x'%min(255,int(v*f)) for v in bytes.fromhex(green))
        def stem(a,b,start,end):
            # Tapered branches, with cross sections perpendicular to the centreline.
            dx,dy,dz=[q-p for p,q in zip(a,b)]
            u=hypot(dx,dy)
            length=hypot(u,dz)
            i=(dy/u,-dx/u,0) if u>1.e-6 else (0,1,0)
            k=(-i[1]*dz/length,i[0]*dz/length,(i[1]*dx-i[0]*dy)/length)
            pts=[tuple(p[n]+size*(i[n]*cos(t*tau/6)+k[n]*sin(t*tau/6)) for n in range(3))
                 for p,size in ((a,start),(b,end)) for t in range(6)]
            shape(pts,[(t,(t+1)%6,(t+1)%6+6,t+6) for t in range(6)],'655d47')
        def leaves(x,y,z,w,h,tone):
            count=7
            pts=[(x,y,z-h)]
            faces=[];colors=[]
            for level in (-.65,-.07,.59):
                for i in range(count):
                    a=(i+.35*level)*tau/count
                    b=w*r.uniform(.79,1.16)*sqrt(1-level**2)
                    pts.append((x+cos(a)*b,y+sin(a)*b,z+h*(level+r.uniform(-.2,.2))))
            pts.append((x,y,z+h))
            for i in range(count):
                a=1+i;b=1+(i+1)%count
                faces.append((0,b,a));colors.append(shade(tone*.59))
                for layer in (0,1):
                    faces.extend([(a,b,a+count),(a+count,b,b+count)])
                    colors.extend([shade(tone*r.uniform(.7,.91)*(1+.26*layer)) for _ in range(2)])
                    a+=count;b+=count
                faces.append((a,b,len(pts)-1));colors.append(shade(tone*r.uniform(1.,1.24)))
            shape(pts,faces,colors)
            # Short sprigs soften the outer contour without alpha textures.
            for i in range(12):
                angle=r.uniform(0,tau)
                zeta=r.uniform(-.8,.99)
                offset=sqrt(1-zeta**2)
                cx=x+w*cos(angle)*offset;cy=y+w*sin(angle)*offset;cz=z+zeta*h
                s=r.uniform(.013,.033)
                q=[(u,v,cz+r.uniform(-.46,.46)*s) for u,v in ring(cx,cy,s,4,off=angle)]
                q.extend([(cx,cy,cz+s*.68),(cx,cy,cz-s*.58)])
                shape(q,[(k,(k+1)%4,4) for k in range(4)]+[((k+1)%4,k,5) for k in range(4)],
                      [shade(tone*(1.11+.17*zeta))]*4+[shade(tone*.84)]*4)

        trunk=(r.uniform(-.014,.014),r.uniform(-.01,.012),.28)
        stem((0,0,-.036),trunk,.023,.014)
        width=r.uniform(.81,1.02)
        for i in range(10):
            a=i*2.39996+j*.3
            x,y=cos(a)*width,sin(a)*width
            b=r.uniform(.09,.168)
            mid=(x*b,y*b,.411+.039*i+r.uniform(-.032,.033))
            stem(trunk,mid,.0115,.0052)
            for k in range(4):
                u=a+(k-1.5)*.52+r.uniform(-.2,.2)
                spread=(.165-.011*i)*width
                tip=(mid[0]+cos(u)*spread,mid[1]+sin(u)*spread,mid[2]+r.uniform(.04,.137))
                stem(mid,tip,.0056,.0019)
                leaves(*tip,r.uniform(.085,.129),r.uniform(.093,.15),r.uniform(.87,1.04)*(.93+.014*i))
