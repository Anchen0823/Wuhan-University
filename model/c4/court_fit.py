"""Small fittings that can be resolved from the walkable C4 court.

The drawings use the shelter stations and finished grades of guoruan.py.
Fasteners, drains and patches are plausible construction details, not a survey.
"""
from math import cos, sin, tau
from random import Random

from geom import material, box, beam, cyl, face
from west_site import local_z as grade


def canopy(a,b,y,wire):
    h=grade(a,y)+2.83
    c=(a+b)*.5
    n=round((b-a)/1.4)
    spacing=(b-a)/n
    # The existing frame supports the glazing. Gaskets and cap profiles
    # catch separate, narrow highlights at the top and bottom of each bar.
    with material('Metalwork'):
        for j in range(n+1):
            x=a+j*spacing
            box(x,y,h+.065,.104,3.617,.013,'29383e')
            box(x,y,h+.075,.056,3.607,.011,'556268')
            if j>0:
                for k in (-1.789,-.591,.591,1.789):
                    box(x-spacing/2,y+k,h+.046,spacing-.069,.109,.021,'2a383d')
                    box(x-spacing/2,y+k,h+.071,spacing-.059,.061,.014,'58676a')
            if j%3 and j!=n:continue
            for sign in (-1,1):
                v=y+sign*1.479
                box(x,v,h-.108,.168,.231,.076,'37454a')
                box(x,v,h-.163,.144,.154,.034,'516069')
                # Gusset and through-bolts at the triangular knee.
                for s in (-1,1):
                    face([(x+.062*s,v,h-.1),(x+.062*s,v-.34*sign,h-.1),
                          (x+.062*s,v,h-.424)],'38454a')
                    for t in (.145,.343):
                        beam((x+.059*s,v,h-t),(x+.074*s,v,h-t),.026,'9aa6a4')
        # Folded channels drain towards the ends closest to the buildings.
        side=-1 if y< -20 else 1
        v=y+side*1.878
        box(c,v,h-.116,b-a+.21,.154,.015,'4b5559')
        box(c,v+side*.071,h-.046,b-a+.214,.018,.146,'5e6c6f')
        box(c,v+side*.082,h+.014,b-a+.218,.032,.023,'909c9c')
        for sign,x in [(-1,a),(1,b)]:
            box(x+sign*.098,v,h-.048,.019,.157,.149,'586769')
            u=x-sign*.132
            v0=y+side*1.479
            floor=grade(u,v0)+.093
            for z in [floor+.28,h-.58]:
                box(x-sign*.084,v0,z,.17,.026,.034,'707d7c')
                cyl(u,v0,z,.054,.049,'80918e',12)
            wire([(u,v,h-.112),(u,v,h-.284),(u,v0,h-.539),
                  (u,v0,floor+.207),(u,v0+side*.113,floor+.048)],.041,'515f63',10)
            cyl(u,v,h-.142,.065,.062,'758382',12)


def east_fence():
    # Dark green infill visible from the court, vertical seams, plinth and
    # the grey square uprights. Leave the entire drive opening unobstructed.
    with material('Metalwork'):
        for a,b in ((-29.68,-21.05),(-16.386,-9.4)):
            n=4 if b< -20 else 3
            span=(b-a)/n
            for i in range(n):
                u=a+i*span
                v=u+span
                h=grade(29.72,u)
                k=grade(29.72,v)
                beam((29.72,u,h+.166),(29.72,v,k+.166),.205,'77807e')
                # Lighter wire section adjoining each gate leaf.
                if (b< -20 and i==n-1) or (b> -20 and i==0):
                    for j in range(1,12):
                        q=.262+j*.137
                        beam((29.701,u,h+q),(29.701,v,k+q),.013,'9ea9a7')
                    continue
                for j in range(7):
                    p=u+(j+.5)*span/7
                    z=grade(29.72,p)
                    box(29.693,p,z+1.106,.043,span/7-.007,1.716,
                        ('406859','3c6253','426b57')[(i+j)%3])
                    box(29.658,p-span/14,z+1.116,.019,.024,1.705,'6c887a')
                for off in (.34,1.94):
                    beam((29.636,u,h+off),(29.636,v,k+off),.04,'799084')
                box(29.72,u,h+2.103,.158,.156,.04,'b6bcb7')
        for sign in (-1,1):
            y=-18.718+sign*2.302
            h=grade(29.72,y)+.056
            for z in (.28,1.73):
                box(29.462,y+sign*.129,h+z,.078,.154,.107,'5a6563')
                cyl(29.432,y+sign*.176,h+z,.035,.183,'a1aca6',10)
            for z in (.149,.23,2.158):
                box(29.72,y,h+z,.473,.469,.035,'606e70')
            box(29.431,y-sign*.025,h+1.326,.121,.147,.263,'505c61')
            box(29.367,y-sign*.025,h+1.359,.016,.106,.079,'232f36')


def apron():
    # Joints follow the sloping surface in short lengths. These are grout,
    # not a raised grid or a flat quad floating above the pavement.
    rng=Random(361)
    def h(x,y):
        strip=min(abs(x+17.87),abs(x-11.39))<1.37
        return grade(x,y)+(.106 if strip else .079)
    with material('Chisel'):
        for y in (-26.73,-21.29,-16.23,-11.61):
            for j in range(55):
                x=-28.68+j*1.055
                if min(abs(x+17.87),abs(x-11.39))<1.42:continue
                t=x+1.047
                beam((x,y,h(x,y)),(t,y,h(t,y)),.012,'736f68')
        # Throat of the south drainage trench, narrow bars and recessed slots.
        for i in range(18):
            x=7.2+i*1.201
            y=-27.53
            if abs(x-11.39)<1.6:continue
            for side in (-1,1):
                beam((x-.596,y+.204*side,h(x-.596,y+.204*side)+.003),
                     (x+.596,y+.204*side,h(x+.596,y+.204*side)+.003),.016,'77756c')
            beam((x,y-.203,h(x,y-.203)+.002),(x,y+.203,h(x,y+.203)+.002),.021,'65645c')
            beam((x+.158,y-.144,h(x+.158,y-.144)+.006),
                 (x+.158,y+.144,h(x+.158,y+.144)+.006),.04,'383c39')
        # Faint irregular mortar joints radiate from a pair of service repairs.
        for x,y in [(26.85,-21.61),(-7.7,-17.24)]:
            points=[]
            for i in range(47):
                angle=tau*i/47
                r=1.115+rng.uniform(-.053,.046)
                p=x+cos(angle)*r
                q=y+sin(angle)*r
                points.append((p,q,h(p,q)+.002))
            for a,b in zip(points,points[1:]+points[:1]):
                beam(a,b,.012,'898577')
                with material('Paving'):
                    face([(x,y,h(x,y)+.007),(a[0],a[1],a[2]+.006),
                          (b[0],b[1],b[2]+.006)],'817e6c')
            for i in (3,19,29):
                a=points[i]
                for j in range(8):
                    v=tau*i/47+rng.uniform(-.53,.53)
                    p=a[0]+cos(v)*.123
                    q=a[1]+sin(v)*.123
                    b=(p,q,h(p,q)+.002)
                    beam(a,b,.008,'706c62')
                    a=b
    with material('Enamel'):
        for x,y in [(20.49,-21.19),(-5.13,-24.3)]:
            z=grade(x,y)+.12
            for j in range(16):
                a=tau*j/16
                box(x+.275*cos(a),y+.275*sin(a),z,.031,.051,.013,'666b65',a)
            for j in (-1,1):
                box(x+.226*j,y,z+.006,.032,.104,.021,'313634')
                cyl(x,y+.223*j,z+.009,.018,.017,'999f99',8)


def pipes(x,top):
    with material('Pipe'):
        # Offset clips, couplings and access caps for the visible soil stacks.
        for j in range(7):
            z=1.918+j*3.19
            cyl(x,-.111,z,.072,.052,'8f9e9e',12)
            for side in (-1,1):
                box(x+side*.065,-.062,z,.038,.112,.031,'87918d')
        for z in (.235,.765):
            cyl(x,-.111,z,.073,.038,'7a898b',12)
        box(x,-.183,.543,.119,.041,.146,'9daba8')
        cyl(x,-.111,top-.106,.088,.171,'8d9997',12)
