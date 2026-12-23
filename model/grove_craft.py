"""Small-scale planting, woodwork and masonry on the two garden walks."""
from math import sin,cos,tau,pi,hypot
from random import Random
from geom import frame,material,placement,beam,box,shape,prism,ring,cyl,world
from modern import oval,limb
from star_detail import turn

# Positions are captured in the same frame as the architectural mesh.
# Keep the distant massing in Blender, swap only the near crowns for the
# instanced plant meshes in the renderer.
crowns=[]

def plant(x,y,z,kind,h,spread):
    crowns.append([*(round(v,3) for v in world(x,y,z)),kind,round(h,3),round(spread,3)])


def stays():
    """Bark, a cloth wrap and three independent timber stakes and ties."""
    with material('Timber'):
        for i in range(3):
            a=tau*i/3
            u,v=cos(a),sin(a)
            p=(u,v,-.186)
            q=(.068*u,.068*v,1.763)
            limb(p,q,[(0,.053),(.168,.049),(.714,.043),(.954,.045),(1,.041)],'705638',10)
            limb(q,(.065*u,.065*v,1.772),[(0,.041),(1,.04)],'b09264',10)
            for j in range(4):
                h=1.376+.058*j
                k=(h+.186)/1.949
                c=1-.932*k
                beam((u*c-.057*v,v*c+.057*u,h),(-.089*u,-.089*v,h+.011),.018,'373931')
                beam((u*c+.057*v,v*c-.057*u,h),(-.081*u,-.081*v,h-.013),.018,'35302a')
    with material('Fabric'):
        for j in range(21):
            p=(j*.0012,-.001*j,j*.069)
            cyl(*p,.082-.0007*j,.075,'315e55' if j%2 else '2f5649',12)
        for h in (1.37,1.434,1.49,1.54):cyl(.02,-.016,h,.12,.039,'292d27',12)


def railing(width):
    """Timber benches with curved back slats on three closed sides."""
    brown='6e472e'
    for j in range(4):
        box(0,j*.123-.176,.445,width-.293,.114,.064,brown if j%2 else '7b5037')
    for s in (-1,1):
        u=width*.32*s
        box(u,0,.36,.132,.501,.095,'593b28')
        box(u,0,.19,.131,.297,.391,'6a432a')
        beam((u,.038,.138),(u,.184,.335),.061,brown)
        beam((u,-.104,.261),(u,-.332,.881),.062,brown)
    box(0,-.287,.891,width-.19,.135,.082,'663820')
    box(0,-.287,.933,width-.186,.117,.019,'81543d')
    box(0,-.209,.479,width-.212,.059,.058,brown)
    for i in range(14):
        x=(width-.388)*(i/13-.5)
        def p(t):return x,-.21-.097*t+.052*sin(t*pi),.492+.382*t
        for k in range(4):
            beam(p(k*.25),p((k+1)*.25),.038,'75482e' if i%2 else '63422c')


def stepping_stone(u,v,angle,tint,n):
    """Chamfered, irregular slabs with spaced parallel tool marks."""
    rng=Random(359+n)
    with frame(u,v,angle):
        w=.293+rng.uniform(-.016,.019)
        b=.574+rng.uniform(-.012,.048)
        contour=[(-w,-b+.054),(-w+.044,-b),(-.05,-b+.01),(w-.046,-b),(w,-b+.03),
                 (w-.007,.112),(w,b-.054),(w-.056,b),(-.096,b-.01),(-w+.064,b),(-w,b-.046)]
        points=[];quads=[];col=[]
        sides=len(contour)
        for i,(scale,h) in enumerate([(1.,-.036),(1.,.089),(.976,.106)]):
            for x,y in contour:
                points.append((x*scale,y*scale,h))
            if i:
                for j in range(sides):
                    a=(i-1)*sides+j
                    t=(i-1)*sides+(j+1)%sides
                    quads.append((a,t,t+sides,a+sides))
                    col.append(tint if i==1 else '7b7160')
        quads.extend([tuple(range(sides-1,-1,-1)),tuple(range(2*sides,3*sides))])
        shape(points,quads,col+[tint,tint])
        with material('Marking'):
            for _ in range(13):
                x=rng.uniform(-.252,.252)
                y=rng.uniform(-.319,.319)
                a=.17+rng.uniform(-.105,.169)
                beam((x,y-a*.62,.11),(x+rng.uniform(-.011,.011),y+a*.62,.11),
                     .006,rng.choice(['534f44','766754','675744']))
        # Small ochre and red leaves trapped at both shoulders.
        with material('Foliage'):
            for i in range(11):
                y=(1 if i%2 else -1)*rng.uniform(.56,1.32)
                x=rng.uniform(-.401,.411)
                z=.114 if abs(y)<b and abs(x)<w else .024
                with frame(x,y,rng.uniform(0,tau)):
                    shape([(-.046,0,z),(0,-.021,z+.008),(.011,.001,z+.014),(.072,.001,z+.018),(0,.024,z+.007)],
                          [(0,1,2),(1,3,2),(2,3,4),(0,2,4)],rng.choice(['824a2c','693821','83532a','b27444']))


def drum(x,y,i):
    with frame(x,y,i*.11):
        turn(0,0,0,[(0,.207),(.04,.222),(.064,.221),(.073,.187),(.119,.162),(.179,.186),
                    (.248,.201),(.338,.184),(.404,.159),(.436,.207),(.451,.214)],'aba89e',28)
        for h,r in [(.128,.173),(.39,.17)]:
            cyl(0,0,h,r,.019,'88847b',24)
            for u,v in ring(0,0,r,13):
                oval(u,v,h,.017,.017,.019,'b9b3a4',6,3)
        turn(0,0,.439,[(0,.212),(.018,.237),(.066,.237),(.081,.214)],'c0bbad',28)
        with material('SnowCap'):
            turn(0,0,.517,[(0,.219),(.031,.211),(.052,.166),(.064,.069)],'e3e9ec',22)


def round_table():
    turn(0,0,0,[(0,.237),(.044,.284),(.099,.271),(.128,.214),(.157,.213),(.183,.162),
                (.287,.13),(.334,.108),(.459,.109),(.484,.128),(.541,.153),
                (.606,.181),(.622,.217),(.658,.225),(.67,.263)],'a7a399',32)
    turn(0,0,.66,[(0,.514),(.021,.592),(.064,.657),(.088,.676),(.137,.676),
                 (.16,.662),(.175,.625)],'c5c0af',48)
    cyl(0,0,.837,.61,.012,'d0cbb9',48)
    with material('SnowCap'):
        turn(0,0,.841,[(0,.645),(.031,.607),(.061,.498),(.074,.251)],'e0e4e9',40)
        for i in range(4):
            oval(.24*sin(i*2.4),.189*cos(i*2.4),.898,.14,.153,.053,'e8ecef',12,5)
    for i,(x,y) in enumerate(ring(0,0,1.08,4,off=.474)):drum(x,y,i)
    cyl(0,0,.013,1.76,.125,'a39c8e',48)
    with material('Marking'):
        for u,v in ring(0,0,1.742,12):
            beam((u*.38,v*.38,.079),(u,v,.079),.009,'777368')
