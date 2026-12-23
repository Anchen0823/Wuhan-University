"""Bamboo path, hillside pavilion, lake walks and stone furniture."""
from math import atan2,hypot,pi,cos,sin,tau
from random import Random
from geom import group,placement,frame,material,box,ring,cyl,beam,prism,shape,face,poly,sheet
from modern import oval,limb,student,tile
from star_detail import ribbon,turn,pavilion,offset,toward
import star_site as site
import layout as L
r=Random(200102)
sprigs=Random(71325)

def leaf_tuft(x,y,z,d,palette,n=14):
    """Asymmetric clusters along clipped edges, rising from the inner branch."""
    faces=[(0,2,1),(0,3,2),(2,4,1),(3,4,2)]
    for i in range(n):
        a=sprigs.random()+i*2.39996
        u,v=cos(a),sin(a)
        l=d*sprigs.uniform(.48,1.32)
        w=l*sprigs.uniform(.18,.42)
        h=d*sprigs.uniform(-.49,.81)
        p,q=x+.62*l*u,y+.62*l*v
        shape([(x,y,z),(p-w*v,q+w*u,z+.68*h),(p,q,z+.53*h+.2*w),
               (p+w*v,q-w*u,z+.55*h),(x+u*l,y+v*l,z+h)],
              faces,sprigs.choice(palette))

def lamp(x,y,h=3.05):
    with material('Metalwork'):
        turn(x,y,0,[(0,.154),(.16,.14),(.2,.094),(.45,.073),(.47,.052),(h-.29,.044),(h-.21,.124)],'3f4947',8)
        turn(x,y,h,[(-.016,.26),(.047,.237),(.095,.094)],'5a584d',8)
        for a,b in ring(0,0,1,4):
            beam((x+.107*a,y+.107*b,h-.247),(x+.227*a,y+.227*b,h),.021,'49463d')
    with material('Lantern'):
        turn(x,y,h,[(-.25,.086),(-.057,.203),(-.012,.209)],'ffde91',8)

def shrub(x,y,z,s=1,detail=False):
    with material('Foliage'):
        for j in range(6):
            a=j*2.39
            h=s*r.uniform(.69,1.15)
            u,v=x+.29*s*cos(a),y+.29*s*sin(a)
            oval(u,v,z+.325*h,s*.44,s*.428,h*.46,r.choice(['526a37','3f5634','678045','435c34']),7,4)
            for i in range(4):
                a=r.uniform(0,tau)
                oval(u+.32*s*cos(a),v+.32*s*sin(a),z+h*r.uniform(.58,.714),.172*s,.148*s,.132*s,r.choice(['4c7339','57763a','607b39']),5,3)
            if detail:
                for i in range(11):
                    a=i*2.4
                    t=sprigs.uniform(.29,.88)
                    leaf_tuft(u+.38*s*cos(a),v+.38*s*sin(a),z+t*h,.18*s,
                              ['35502d','47662b','5e7c3b','69864e','2d4926'],7)

def leaves(x,y,z,d,colour):
    for i in range(17):
        a=r.uniform(0,tau)
        s=r.uniform(.37,.92)*d
        t=r.uniform(.43,.75)
        q=(x+cos(a)*s*t,y+sin(a)*s*t,z+s*.75)
        tip=(x+cos(a)*s,y+sin(a)*s,z+s*r.uniform(.24,1.11))
        w=d*.063
        u,v=-w*sin(a),w*cos(a)
        pts=[(x,y,z),(q[0]+u,q[1]+v,q[2]),(q[0],q[1],q[2]+.033*d),(q[0]-u,q[1]-v,q[2]),tip]
        fs=[(0,1,2),(0,2,3),(1,4,2),(3,2,4)]
        sheet(pts,fs,colour)

def reed(x,y,z,scale=1):
    with material('Foliage'):
        for j in range(8):
            h=r.uniform(1.97,4.63)*scale
            a=r.uniform(0,tau)
            b=r.uniform(.28,.94)
            def p(t):return (x+b*cos(a)*(.48+t*t*.9),y+b*sin(a)*(.48+t*t*.9),z+h*t)
            for k in range(7):
                limb(p(k/7),p((k+1)/7),[(0,.027),(1,.021)],'838548',5)
                if k<3:continue
                ang=a+2.4*k
                q=p(k/7)
                end=(q[0]+.45*cos(ang),q[1]+.45*sin(ang),q[2]+.15)
                beam(q,end,.016,'586338')
                leaves(*end,r.uniform(.224,.43),r.choice(['36532c','456135','485f30','66813c']))

def sapling(x,y,z,heading):
    with frame(x,y,heading):
        with material('Timber'):
            limb((0,0,z-.1),(.046,-.039,z+3.37),[(0,.065),(1,.033)],'605044',8)
            for i in range(3):
                u,v=cos(tau*i/3),sin(tau*i/3)
                limb((.997*u,.997*v,z-.36),(.047*u,.047*v,z+1.64),[(0,.046),(1,.038)],'846440')
            cyl(0,0,z+.68,.074,1.5,'315f55',8)
            for k in range(3):cyl(0,0,z+1.41+k*.065,.106,.045,'383f37',9)
        with material('Foliage'):
            for j in range(9):
                u,v=cos(j*2.4),sin(j*2.4)
                h=z+2.38+.18*j
                limb((.02,-.02,z+1.66+j*.179),(u*.78,v*.78,h),[(0,.024),(1,.007)],'554637')
                for i in [-1,0,1]:
                    oval(.71*u+i*.26*v,.71*v-i*.26*u,h+.15*i,.414,.33,.316,r.choice(['54753d','698146','415532']),7,4)

def paths():
    group('星湖 · 环湖步道')
    with material('Paving'):
        ids=[122625898,122625899,122625900,1268358749,1268358750,1268358751,
             1442936170,1495928506,1495928507,1495928516,1495928517,1495928518,307265572]
        for j,i in enumerate(ids):
            path=site.roads[i]
            w=2.38 if i!=122625898 else 1.97
            z=.056+j*.002
            edges=ribbon(path,w,z,.12,'9a8c75','aa9d86' if i==122625898 else 'abaca1')
            for edge in edges:ribbon(edge,.101,z+.019,.098,'b9b6a9')
            for a,b in zip(path,path[1:]):
                length=hypot(a[0]-b[0],a[1]-b[1])
                n=max(1,round(length/1.41))
                with frame(*a,atan2(b[1]-a[1],b[0]-a[0])):
                    for k in range(1,n+1):
                        box(k*length/n,0,z,.023,w-.146,.014,'867e6d')
        cyl(-569,-1113,.024,5.76,.142,'a7a397',34)
        cyl(-569,-1113,.081,3.22,.08,'807e70',34)
        cyl(-569,-1113,.139,2.81,.122,'697d42',34)
    with material('Stone'):
        oval(-569,-1113,1.27,1.84,1.16,1.62,'867864',10,6)
        oval(-569.27,-1112.88,1.715,1.436,.986,1.539,'9d8d73',8,6)
        oval(-570.42,-1112.68,.68,.97,.76,.68,'746a58',7,4)
    for x,y in [(-608.4,-1144),(-607,-1159),(-600.5,-1176),(-590,-1184),
                (-574,-1185),(-555,-1184),(-530,-1176),(-522,-1167),(-517,-1151),
                (-535,-1135.81),(-555,-1133),(-584,-1125.15),(-600,-1126.39),
                (-612,-1122),(-622,-1194),(-563.2,-1111.3),(-573.9,-1115.3)]:
        lamp(x,y)
    # Narrow clumps at the waterline; gaps keep the boat and bridge clear.
    with material('Foliage'):
        for i,(x,y) in enumerate(site.sample(offset(site.shore,.59,True),.69,True)):
            if sin(i*.37)*cos(i*.085)<.185 or -593<x<-566 and -1167<y<-1132:continue
            for k in range(2):
                leaves(x+r.uniform(-.135,.135),y+r.uniform(-.19,.19),site.water-.08,
                       r.uniform(.39,.884),r.choice(['91844f','628052','8c8e55','82915d']))
    for x,y in [(-600,-1122),(-580,-1121),(-543,-1127),(-535,-1131),(-524,-1139),(-560,-1189),
                (-603,-1176),(-619,-1144),(-615,-1131),(-590,-1187),(-551,-1188),(-553,-1129),
                (-607,-1141),(-608,-1138),(-607,-1133),(-562,-1126)]:
        for k in range(3):shrub(x+1.25*k,y+r.uniform(-.72,.72),0,r.uniform(.91,1.59))
    # A set of palms breaks the skyline above the near bank.
    for x,y,h in [(-593,-1126.47,6.4),(-588,-1123.59,7.07),(-578,-1128.17,6.1),(-599,-1126.75,4.9)]:
        with material('Timber'):
            turn(x,y,0,[(0,.186),(h*.39,.144),(h-.63,.195),(h,.379)],'655440',9)
            for i in range(12):cyl(x,y,h-.178*i,.241,.104,'66503c',7)
        with material('Foliage'):
            for i in range(21):
                a=i*2.39996
                u,v=cos(a),sin(a);d=r.uniform(1.2,1.96);b=r.uniform(-.82,1.095)
                def point(t):return x+u*d*t,y+v*d*t,h+.62*sin(t*3.1)+b*t
                for k in range(7):
                    s=point(k/7);e=point((k+1)/7)
                    beam(s,e,.044,'526138')
                    for sign in [-1,1]:
                        l=(.336*sin((k+.5)*pi/7)+.04)*sign
                        q=(e[0]-l*v,e[1]+l*u,e[2]-.167)
                        sheet([s,e,q],[(0,1,2)],'435e3e')

def grove():
    group('竹园坡亭 · 山坡与木亭')
    x,y=L.grove[:2]
    with placement(x,y,site.crest+.126,.55):
        with material('Granite'):
            box(0,0,-.199,4.82,4.82,.391,'978876')
            box(0,0,-.047,4.96,4.96,.092,'c8b9a0')
            for k in range(-2,3):
                box(k*.846,0,.003,.016,4.6,.01,'917e69')
        pavilion(4,-pi*.75,True)
        with material('Granite'):
            # Split the tall bottom riser above the foot of the mound.
            bounds=[-9.78,-9.25,-8.51,-7.95,-7.54,-7.11,-6.71,-6.26,-5.9,-5.48,-5.1,-4.66,-4.29,-3.84,-3.35,-2.43]
            for n,(a,b) in enumerate(zip(bounds,bounds[1:])):
                # Match the profile used in the height mesh.
                h=site.mound(x-b*sin(.55),y+b*cos(.55))+.118-site.crest-.126
                if n==len(bounds)-2:h=0
                box(0,(a+b)/2,h-.229,1.66,b-a+.006,.458,'938678')
                box(0,a+.023,h-.011,1.69,.076,.032,'c5beae')
                with material('Marking'):
                    for j in range(3):box(0,a+.088+j*.024,h+.005,1.606,.011,.011,'625d54')
                for sign in [-1,1]:
                    box(.912*sign,(a+b)/2,h-.158,.166,b-a+.021,.534,'9a9686')
    for x,y in [(-611.52,-1174.8),(-609.82,-1174.2),(-606.38,-1167.84),
                (-616,-1172),(-616,-1174.47),(-615.4,-1166.7),(-615.15,-1176.75),
                (-609.46,-1163.49),(-607.21,-1161.97),(-614.38,-1162.46)]:
        h=site.mound(x,y)
        shrub(x,y,h-.159,.748)
    for x,y in [(-610.54,-1176.1),(-616.77,-1172.17),(-607.47,-1169.83),
                (-625.55,-1197.5),(-619.4,-1196.68),(-620.64,-1190.75),(-615.63,-1192)]:
        sapling(x,y,site.mound(x,y),r.uniform(0,pi))
    for x,y in [(-627.5,-1198),(-625.76,-1195),(-622.93,-1192),(-620.74,-1189),
                (-619.2,-1186),(-623.09,-1203),(-618.2,-1195),(-614.59,-1190),(-612.03,-1186.69),
                (-619.12,-1175),(-618.9,-1179),(-621.23,-1168.43)]:
        reed(x,y,site.mound(x,y),r.uniform(.87,1.38))
    with material('Granite'):
        for x,y in [(-605.93,-1176.6),(-619.6,-1195.56)]:
            with frame(x,y,1.05):
                box(0,0,.034,.86,.463,.074,'263435')
                for i in range(11):box((i-5)*.075,0,.076,.019,.462,.028,'56625d')
    with material('Foliage'):
        for j in range(104):
            a=j*2.4;d=r.uniform(3.84,9.58)
            x=L.grove[0]+d*cos(a);y=L.grove[1]+d*sin(a)
            if abs((a+1.02+pi)%tau-pi)<.25:continue
            leaves(x,y,site.mound(x,y)-.068,r.uniform(.228,.549),r.choice(['708b45','52693b','637640','7b904e']))

def garden():
    group('星湖石径 · 林下汀步和石凳')
    with frame(*L.stonegarden[:2]):
        with material('Granite'):
            for j in range(14):
                u=-8.85+j*.701
                v=.54+.666*u+.329*sin(.64*u)
                with material('Paving'):
                    box(u,v,.046,.593,1.114,.121,r.choice(['524e45','5d574e','6c6354']),.567+.151*cos(.64*u))
            # Seat the whole round pad above the edge of the crossing footpath.
            with placement(2.8,1.03,.056,.18):
                turn(0,0,0,[(0,.245),(.085,.271),(.15,.186),(.297,.106),(.498,.107),(.614,.209),(.67,.258)],'999989',14)
                turn(0,0,.661,[(0,.572),(.062,.664),(.147,.664),(.163,.632)],'c9c4ac',24)
                cyl(0,0,.829,.607,.016,'dcd3bc',24)
                for x,y in ring(0,0,1.08,4,off=.474):
                    turn(x,y,0,[(0,.205),(.048,.22),(.129,.169),(.253,.192),(.341,.153),(.398,.197),(.445,.204)],'aaa79b',14)
                    cyl(x,y,.474,.233,.065,'d0cebf',14)
                cyl(0,0,.014,1.76,.125,'aaa28e',36)
                with material('SnowCap'):
                    oval(0,0,.847,.626,.626,.046,'e2e7eb',20,5)
                    for u,v in ring(0,0,1.08,4,off=.474):
                        oval(u,v,.508,.23,.227,.042,'e6eaee',10,4)
        for u,v in [(-5.54,-.31),(-4.33,.18),(-2.11,2.53),(.37,3.72),(1.47,-1.49),
                    (4.6,-1.63),(5.69,1.91),(-.369,-2.73),(-4.75,-4.95),(6.54,-4.88),
                    (4.96,3.97),(-8.6,.021),(-6.51,2.99),(-10.75,4.1),(-2.58,5.88)]:
            shrub(u,v,0,r.uniform(.774,1.511),True)
        with material('Foliage'):
            for u,v in [(-2.6,1.46),(-1.41,5.08),(2.11,5.892),(5.53,4.97),(6.65,4.81),(7.52,1.11)]:
                cyl(u,v,.42,.088,.888,'584a38',7)
                for j in range(5):
                    oval(u,v,.63+j*.34,.539-.085*j,.49-.076*j,.534,'365738',7,4)
                for i in range(91):
                    a=i*2.4
                    t=i/91
                    d=.444*(1.-t)**.6
                    leaf_tuft(u+d*cos(a),v+d*sin(a),.4+1.96*t,.163,
                              ['334828','234731','436037','4b703c'],6)
            # Rust-coloured leaves at the path's outer bend.
            for u,v in [(1.88,-1.9),(-6.68,.053),(7.38,.919)]:
                cyl(u,v,1.46,.106,2.93,'56473c',8)
                for i in range(13):
                    a=2.39996*i
                    x,y=u+cos(a)*1.178,v+sin(a)*1.178
                    h=2.68+i*.135
                    beam((u,v,1.55+i*.092),(x,y,h),.066,'4c3830')
                    for j in range(4):
                        oval(x+.472*cos(j*1.63),y+.465*sin(j*1.63),h+.29*j,.46,.417,.302,
                             r.choice(['8f4527','985124','a9592c','973729','76352a']),6,3)
                        for b in range(8):
                            angle=b*2.4
                            leaf_tuft(x+.472*cos(j*1.63)+.37*cos(angle),y+.465*sin(j*1.63)+.37*sin(angle),
                                      h+.29*j+sprigs.uniform(-.253,.125),.192,
                                      ['86311a','7f3428','9e4227','a95624','b95036','753829'],8)
        # Ragged snow at the ends of the wet stepping stones, with scattered
        # leaves and small openings in the two snow banks.
        with material('SnowCap'):
            for j in range(14):
                u=-8.85+j*.701
                v=.54+.666*u+.329*sin(.64*u)
                with frame(u,v,.567+.151*cos(.64*u)):
                    for sign in (-1,1):
                        for i in range(8):
                            x=sprigs.uniform(-.35,.35)
                            y=sign*sprigs.uniform(.52,.94)
                            oval(x,y,.038,sprigs.uniform(.119,.246),.164,
                                 sprigs.uniform(.048,.119),'edf1f5',7,4)
                        for i in range(6):
                            leaf_tuft(sprigs.uniform(-.44,.44),sign*sprigs.uniform(.68,1.27),
                                      .033,.112,['46602e','5c6533','7a412a','55442c'],4)
        for x,y in [(-6,3.99),(5.13,5.281),(-6.41,-6.626),(8.27,-2.3)]:lamp(x,y,3.76)

def gallery():
    group('星湖 · 流芳廊')
    # Open timber corridor along the stepped south bank.
    with frame(-583.95,-1191.95,-.008):
        for x,y,d,a in [(0,0,16.87,0),(16.87,0,5.12,-pi/2),(16.87,-5.12,33.98,0),(50.85,-5.12,5.15,pi/2)]:
            with frame(x,y,a):
                with material('Granite'):box(d/2,0,.097,d+.02,4.35,.228,'baaf9c')
                with material('Timber'):
                    n=round(d/3)
                    for s in [-1,1]:
                        box(d*.5,s*1.65,2.783,d+.27,.218,.317,'773e2a')
                        box(d*.5,s*1.65,.562,d,.417,.123,'733724')
                        for j in range(n+1):
                            cyl(d*j/n,s*1.65,1.5,.123,2.875,'81442d',9)
                            cyl(d*j/n,s*1.65,.297,.21,.397,'bdb3a2',9)
                with material('Tile'):
                    for side in [-1,1]:
                        u=0
                        for j in range(4):
                            v=(j+1)*.591
                            def h(k):return 2.946+.904*(1-k/2.371)**2
                            face([(-1.23,side*u,h(u)),(d+1.23,side*u,h(u)),(d+1.23,side*v,h(v)),(-1.23,side*v,h(v))][::side],'68594c')
                            for k in range(round((d+2.46)/.222)):
                                x1=k*.222-1.141
                                beam((x1,side*u,h(u)),(x1,side*v,h(v)),.052,'776c62')
                            u=v
                        box(d*.5,side*2.34,2.916,d+2.46,.211,.202,'794127')
                    box(d*.5,0,3.86,d+2.68,.196,.13,'635a54')
def build():
    with placement(0,0,L.xinghu[2]):
        paths()
        for x,y in [(-617.06,-1189.18),(-615.93,-1189.26),(-586.23,-1124.65)]:
            student(x,y,.076,2.65)
        grove()
        garden()
        gallery()
