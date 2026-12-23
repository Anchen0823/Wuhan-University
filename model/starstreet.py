"""Xinghu Road. Ground-floor shops, tree pits, parking bays and a café terrace.

Ground plans use the public outlines for dormitories 2 and 6. Shop widths,
the side terrace, outdoor furniture and shop-window displays are estimates.
"""
from math import pi,tau,cos,sin,hypot,atan2
from random import Random
from geom import (group,frame,placement,material,ccw,box,beam,face,prism,poly,shape,
                  ring,cyl,letter)
from modern import oval,limb,bicycle,student,positions,rect,tile,roof_plant
from star_detail import offset,ribbon,turn
from starpark import lamp,shrub
import layout as L
import cafe_craft as cafe_fit
import street_props as props

r=Random(242526)
white='fff9ea'
framecol='3b4142'
dark='292d2d'

def room_windows(w,main=False):
    pitch=w/max(1,round(w/3.42))
    count=round(w/pitch)
    for h in range(5):
        b=4.25+3.35*h
        box(0,-.062,b,w,.198,.122,'c9c4b8')
        for i,u in enumerate(positions(w,count)):
            lit=r.random()<.184
            ww=min(2.16,pitch*.68)
            rect(u,-.034,b+.66,ww+.15,1.98,'424248')
            with material('WindowLight' if lit else 'Glazing'):
                rect(u,-.065,b+.74,ww,1.83,r.choice(['f2c68e','e6ca96','e0b280']) if lit else r.choice(['527182','59727e','53646b','405965']))
            for q in [-.18,.18]:
                rect(u+ww*q,-.083,b+.75,.059,1.84,'c7cbc4')
            rect(u,-.095,b+2.14,ww,.054,'cecdc4')
            box(u,-.146,b+.624,ww+.302,.343,.13,'d4d0bf')
            if main and i%2==0:
                for k in range(5):box(u,-.326,b+.752+k*.157,ww+.31,.041,.045,framecol)
                for q in [-1,1]:box(u+q*ww*.5,-.326,b+1.005,.048,.051,.762,framecol)
            if main and i<count-1 and i%2==1:
                x=u+pitch*.5
                box(x,-.253,b+.99,.77,.46,.562,'acaeaa')
                rect(x,-.499,b+.89,.642,.262,'68685e')
                for k in range(3):rect(x,-.51,b+.94+k*.077,.668,.026,'babbae')
    box(0,-.102,21.12,w+.13,.38,.312,'e1dac7')

def sign(name,width,col,h=3.68):
    with material('Metalwork'):
        box(0,-.201,h,width,.53,1.028,col)
        box(0,-.25,h+.514,width+.08,.598,.067,'63574d')
    with material('SignLit'):
        box(0,-.487,h+.431,width-.082,.042,.026,'ffd28d')
    size=min(.671,(width-.36)/max(len(name),1))
    if 'coffee' in name:size=.828
    letter(name,0,-.51,h,size,white)

def shelf(x,y,z,w):
    box(x,y,z+.482,w,.409,.971,'795239')
    box(x,y,z+1.003,w+.062,.47,.066,'e8d3a5')
    for j in range(4):
        t=z+1.312+j*.39
        box(x,y+.5,t,w,.22,.047,'af8857')
        for i in range(7):
            u=x+(i-3)*w*.125
            b=r.uniform(.134,.276)
            box(u,y+.446,t+.023+b/2,w*.093,.112,b,r.choice(['ac623d','8d6749','eec383','c8ab91','c88e55','d6d1b8']))

def shop(w,name,col,awning=False,cafe=False):
    box(0,1.64,2.08,w, .152,4.25,'966d4e')
    with material('WindowLight'):
        rect(0,1.54,.49,w-.1,2.54,'ffdfa6' if cafe else 'f5d8a3')
    box(0,.818,.074,w,1.64,.15,'bfa982')
    box(0,.74,3.207,w,1.68,.216,'a19782')
    for v in positions(w-.24,max(2,int(w/2.3))):
        with material('Lantern'):box(v,.392,3.049,.94,.145,.062,'ffd492')
    if w>4.5:
        shelf(.15*w,.741,.129,min(2.74,w*.51))
        with material('Timber'):
            for k in range(3):
                x=w*-.282+.4*k
                box(x,.896,1.81,.201,.221,1.446,'a1754d')
                box(x,.892,1.137,.292,.29,.096,'614832')
    with material('Showcase'):
        rect(0,-.055,.129,w-.13,2.969,'647e88')
    with material('Metalwork'):
        count=max(3,round(w/1.29))
        for j in range(count+1):
            u=w*(j/count-.5)
            box(u,-.115,1.57,.089,.128,3.142,framecol)
        for h in [.165,2.514,3.045]:box(0,-.136,h,w,.148,.101,framecol)
        for k in [-1,1]:
            box(k*(w*.5-.11),-.065,1.617,.213,.614,3.28,'8b7869')
            box(k*.119,-.264,1.38,.036,.043,.722,'d4c8b0')
    cafe_fit.counter(w,cafe)
    sign(name,w-.104,col)
    if awning:
        with material('Fabric'):
            for j,u in enumerate(positions(w,11)):
                c=col if j%2==0 else '9c4e36'
                l=u-w/22;h=u+w/22
                face([(l,-1.195,2.712),(h,-1.195,2.712),(h,-.19,3.24),(l,-.19,3.24)],c)
                face([(l,-.19,3.24),(h,-.19,3.24),(h,-1.195,2.712),(l,-1.195,2.712)],'744134')
                box(u,-1.177,2.63,w/11,.084,.184,c)
                box(u,-1.221,2.58,w/11,.052,.037,'ddbc8c')
    if cafe:
        # Rust-red return, illuminated fascia and a circular blue blade sign.
        x=.5*w-1.36
        cafe_fit.brick_return(x)
        rect(x-.188,-.577,.283,1.891,2.592,'203857')
        letter('LUCK IN HAND',x-.188,-.591,2.529,.239,'bccddd')
        letter('这一杯',x+.328,-.592,2.146,.109,'bac6d8')
        letter('幸运在握',x+.289,-.592,1.967,.107,'bac6d8')
        with frame(x-.215,-.602):
            def graphic(pts,c,d=0):face([(a,d,b) for a,b in ccw(pts)],c)
            graphic(ring(0,1.32,.562,28),'7794b3')
            graphic([(-.224,.909),(.224,.909),(.309,1.804),(-.309,1.804)],'162a4e',-.017)
            rect(0,-.598+.565,1.768,.714,.079,'d7d9dd')
            rect(0,-.042,1.816,.609,.073,'d7d9dd')
            graphic(ring(0,1.403,.129,18),'c5d5ef',-.033)
            for i in (-1,0,1):
                beam((i*.09,-.021,1.957),(i*.09+.031,-.021,2.132),.02,'9eaece')
        with material('Metalwork'):
            box(.522,-.63,2.891,.069,1.114,.062,'475561')
            box(.522,-1.031,2.739,.066,.065,.369,'535558')
        with frame(.522,-1.146,pi/2):
            def disk(y,radius,c):
                pts=ring(0,2.514,radius,32)
                face([(a,y,b) for a,b in pts],c)
            with material('SignLit'):
                for s in [-1,1]:
                    with frame(0,0,pi if s<0 else 0):
                        disk(-.077,.435,'2564bf')
                        disk(-.081,.36,'1641ae')
                        for k in [-1,0,1]:
                            beam((k*.084,-.103,2.544),(k*.084+.024,-.103,2.668),.021,white)
                        box(0,-.104,2.455,.265,.025,.137,white)
                        box(0,-.105,2.367,.365,.026,.021,white)
                        for k in range(7):
                            a,b=ring(.125,2.46,.078,7)[k-1:k+1] if k else ((.173,2.399),(.203,2.46))
                            beam((a[0],-.106,a[1]),(b[0],-.106,b[1]),.024,white)
            with material('Metalwork'):
                pts=ring(0,2.514,.435,32)
                for i,(u,z) in enumerate(pts):
                    v,b=pts[i-1]
                    face([(u,-.076,z),(v,-.076,b),(v,.076,b),(u,.076,z)],'385684')

def block(number,points):
    p=ccw(points)
    group('星湖路 · '+str(number)+'舍楼体')
    with material('Cladding'):
        prism(p,4.147,21.,'b8b2a2' if number==6 else 'b8b6a9','948e7f')
        prism(offset(p,1.717,True),-.31,4.18,'706655')
        ribbon(p,.26,21.37,.45,'bfb9a9',closed=True)
    for i,a in enumerate(p):
        b=p[(i+1)%len(p)]
        w=hypot(b[0]-a[0],b[1]-a[1])
        if w<1:continue
        x=(a[0]+b[0])*.5;y=(a[1]+b[1])*.5
        with frame(x,y,atan2(b[1]-a[1],b[0]-a[0])):
            group('星湖路 · '+str(number)+'舍立面')
            facing=b[0]-a[0]>6
            west=number==2 and x< -553 and w>16
            room_windows(w,facing or west)
            if facing or west:
                group('星湖路咖啡店 · 砖墙和店招' if west else '星湖路 · 沿街店面')
                if number==6:
                    names=['快递服务中心','菜鸟驿站'] if x< -615 else ['中通快递','图文快印','文具','珞珈山综合商店','生活服务']
                elif west:names=['茶饮','中百罗森','luckin coffee']
                else:names=['瑞幸咖啡','KFC','古茗','茶颜悦色','便利店'] if x< -515 else ['初汀','便民服务']
                for j,(u,name) in enumerate(zip(positions(w,len(names)),names)):
                    c=['80513a','364c60','843e2c','37443d','50423b'][j]
                    if '咖啡' in name or 'coffee' in name:c='284471'
                    if name=='KFC':c='9a392e'
                    with frame(u,0):
                        shop(w/len(names),name,c,number==6 and j in [0,2],name=='luckin coffee')
            else:
                box(0,.895,2.047,w,1.787,4.29,'a09d93')
                for u in positions(w,max(1,int(w/3.9))):
                    rect(u,-.019,.73,min(2.25,w-.27),2.34,'44545b')
                    rect(u,-.038,.73,.078,2.35,'a4adac')
                    rect(u,-.034,2.53,min(2.25,w-.27),.078,'a4adac')
    for u in [-16,-8,8,15]:
        roof_plant((-604 if number==6 else -522)+u,-1080,21.03,2)

def terrace():
    group('星湖路咖啡店 · 景观台阶和店外坐凳')
    with placement(*L.coffee[:2],0):
        cafe_fit.apron()
        with material('Granite'):
            box(-13.87,3.191,.281,1.73,11.94,.465,'8d8575')
            box(-13.87,3.191,.51,1.931,12.16,.115,'bab4a2')
            box(-10.1,14.42,.913,8.093,.632,.731,'9a9484')
            for y in [-2.262,1.43,6.94]:
                box(-13.87,y,.559,1.071,1.14,.063,'514b40')
        for j in range(7):
            shrub(-13+j*1.093,14.631,1.137,.794,True)
        for n,(x,y,size) in enumerate([(-8.04,.74,1.36),(-8.65,3.158,1.221),(-8.446,5.816,1.299),
                                      (-10.84,1.916,1.902),(-11.455,5.236,1.691)]):
            cafe_fit.bench(x,y,size,n)
        for i,(x,y) in enumerate([(-11.047,7.176),(-12.137,6.616),(-7.264,11.661)]):
            cafe_fit.umbrella(x,y,.756 if y>8 else .135,i)
        for x,y in [(-12.25,10.877),(-9.141,11.785),(-7.32,7.623)]:
            cafe_fit.metal_table(x,y,.756 if y>10 else .134)
        lamp(-12.74,10.41,4.09)


def wheel(x):
    # Wheel axis along the local Y axis.
    q=[(x+rho*cos(i*tau/18),t,.238+rho*sin(i*tau/18)) for i in range(18)
       for t,rho in [(-.048,.236),(.048,.236),(.048,.159),(-.048,.159)]]
    shape(q,[(4*i+k,4*((i+1)%18)+k,4*((i+1)%18)+(k+1)%4,4*i+(k+1)%4)
             for i in range(18) for k in range(4)],'252828')
    for j in range(3):
        u=.175*cos(j*pi/3);v=.175*sin(j*pi/3)
        beam((x+u,0,.238+v),(x-u,0,.238-v),.026,'6e7a7d')
    oval(x,0,.238,.113,.061,.113,'657276',8,3)

def scooter(x,y,z,a):
    c=r.choice(['486362','bb5545','c6bc9f','d1dadd','393f4a','393c45','556069','272c2e','8f9baf'])
    with placement(x,y,z,a):
        for u in [-.527,.527]:wheel(u)
        box(-.033,0,.228,1.07,.35,.092,c)
        box(-.275,0,.436,.634,.362,.362,c)
        oval(-.341,0,.536,.437,.227,.168,c,10,4)
        seed=abs(round(x*553+y*101))
        props.saddle(seed,c,r.random()<.478)
        beam((.54,0,.235),(.361,0,.954),.069,'798282')
        beam((.4,0,.26),(.392,0,.79),.17,c)
        oval(.401,0,.728,.099,.229,.297,c,8,4)
        box(.385,0,1.012,.059,.675,.049,dark)
        props.fork(c,seed)
        for s in [-1,1]:
            beam((.39,s*.207,.992),(.427,s*.366,1.267),.027,'535c62')
            oval(.419,s*.366,1.283,.041,.086,.059,dark,7,4)
            oval(.392,s*.366,1.283,.014,.062,.049,'a5b6bd',7,3)
        if r.random()<.71:props.basket(seed)
        if r.random()<.412:
            props.hood(seed,r.choice(['969799','b5bcc3','61767c','a59987']))
        beam((-.201,-.103,.287),(-.26,-.255,-.01),.022,dark)

def parcel_cart(x,y,a):
    with frame(x,y,a):
        c=r.choice(['b24a32','d2a443','ac7947'])
        for s in [-1,1]:
            for d in [-1,1]:
                box(s*.452,d*.355,.986,.046,.046,1.688,c)
                oval(s*.422,d*.331,.192,.083,.038,.083,'303739',6,4)
            for j in range(5):
                box(s*.455,0,.291+j*.36,.026,.714,.024,c)
                box(0,s*.355,.291+j*.36,.921,.027,.027,c)
            for j in range(9):box(-.36+.09*j,s*.355,1.02,.014,.015,1.484,c)
        box(0,0,.317,.921,.773,.069,'796750')
        for j in range(r.randrange(2,6)):
            box(r.uniform(-.158,.156),r.uniform(-.12,.12),.478+j*.25,.497,.346,.244,'b78b5b')

def street():
    group('星湖路 · 车行道与步行铺装')
    with material('Bitumen'):
        box(-566,-1101.5,-.055,147,6.813,.221,'545755')
        box(-568.87,-1081.37,-.062,6.72,35.613,.216,'656866')
        with material('Marking'):
            for x in range(-634,-497,6):
                if abs(x+569)>3:box(x,-1101.496,.066,3.079,.119,.025,'d8a446')
            for x in [-574.7,-562.37]:
                for i in range(7):box(x,-1104.12+i*.862,.068,1.815,.29,.018,'ecebe4')
    with material('Paving'):
        for x1,x2 in [(-614,-572.24),(-565.48,-511.16)]:
            x=(x1+x2)/2
            w=x2-x1
            box(x,-1096.228,.023,w,3.886,.197,'b5aca0')
            box(x,-1098.112,.087,w,.197,.141,'c3bdae')
            for j in range(round(w/.941)):
                box(x1+j*.941,-1096.254,.122,.015,3.715,.015,'726f65')
        box(-565,-1106.361,.021,148,3.008,.185,'65655f')
        box(-565,-1104.94,.087,148,.156,.126,'c1baab')
        for j in range(214):
            box(-639+j*.691,-1106.3,.115,.011,2.881,.009,'414a49')
        for j in range(5):
            box(-565,-1107.567+j*.57,.116,147,.01,.01,'464a46')
        for x in [-637,-632,-625,-616,-605,-595,-585,-579,-562,-555,-544,-535,-521,-512,-503,-494]:
            box(x,-1105.477,.119,.976,.933,.024,'463e2c')
            for k in [-1,1]:
                box(x+.504*k,-1105.493,.16,.09,1.083,.119,'9b9586')
                box(x,-1105.493+.495*k,.16,1.04,.09,.119,'9b9586')
        for x in [-606.17,-586.92,-578.53,-557.45,-541.63,-515.22]:
            box(x,-1104.612,.068,.736,.283,.023,'303534')
            for j in range(9):box(x+.079*(j-4),-1104.613,.083,.018,.277,.025,'797766')
    group('星湖路 · 路灯与停车带')
    props.powder_edges()
    with material('SnowCap'):
        snow=Random(22223)
        for j in range(280):
            x=snow.uniform(-636,-503)
            if abs(x+569)<4.32 or sin(x*.87)<-.26:continue
            oval(x,snow.uniform(-1108.11,-1107.74),.033,snow.uniform(.16,.51),
                 snow.uniform(.094,.28),snow.uniform(.06,.152),'e4e8ed',7,4)
    for x,y,sign in [(-617,-1105.2,1),(-604,-1097.93,-1),(-588,-1105.26,1),(-576,-1097.86,-1),
                     (-555,-1105.28,1),(-533,-1097.96,-1),(-520,-1105.51,1),(-498,-1105.38,1)]:
        with material('Metalwork'):
            turn(x,y,.08,[(0,.134),(.47,.134),(.535,.083),(5.26,.059)],'707c7c',9)
            beam((x,y,5.26),(x,y+.312*sign,5.612),.096,'b8b8b0')
            beam((x,y+.31*sign,5.61),(x,y+1.124*sign,5.63),.103,'bec0b9')
            box(x,y+sign*1.446,5.635,.338,.767,.134,'a2a8a4')
            with material('Lantern'):box(x,y+sign*1.446,5.561,.31,.701,.056,'ffedc9')
    for sign,bays in [(-1,[(-630,10),(-619,5),(-609,11),(-596,11),(-581,5),(-560,5),(-546,5),(-528,7)]),
                      (1,[(-610,5),(-601,4),(-592,3),(-585,8),(-549,4),(-538,6),(-515,4)])]:
        for j,(u,n) in enumerate(bays):
            for k in range(n):
                x=u+.925*k+r.uniform(-.084,.084)
                y=-1101.5+sign*r.uniform(2.334,2.49)
                a=-pi/2*sign+r.uniform(-.52,.35)+(pi if (k+j)%4==1 else 0)
                if r.random()<.207:bicycle(x,y,.058,a)
                else:scooter(x,y,.061,a)
    group('星湖路 · 沿街配景')
    for x in [-610.51,-604.61,-594.11,-593.39]:props.crates(x,-1097.04)
    for x in [-612.94,-611.71,-603.51,-602.34,-601.18,-598.11,-595]:
        parcel_cart(x,-1097.35,r.uniform(-.32,.32))
    for x,y in [(-606.21,-1096.384),(-597.91,-1096.6),(-594.91,-1100.72),(-594.42,-1100.14),
                (-588.827,-1102.48),(-585,-1096.72),(-580.46,-1096.93),(-582.17,-1102.473),
                (-562,-1096.23),(-545.46,-1097.4),(-543.51,-1097.33),(-530.71,-1106.41)]:
        student(x,y,.129 if y>-1098.1 or y< -1105 else .064,r.choice([-1.59,1.36,1.62,-1.347]))

def build():
    with placement(0,0,L.xinghu[2]):
        block(6,[(-633.46,-1097.79),(-613.85,-1097.89),(-613.83,-1094.18),(-574.02,-1094.39),
                 (-573.91,-1071.11),(-633.33,-1070.81)])
        block(2,[(-553.15,-1094.48),(-511.22,-1094.65),(-511.23,-1097.75),(-490.93,-1097.85),
                 (-490.76,-1058.92),(-503.94,-1058.87),(-503.99,-1070.76),(-553.08,-1070.55)])
        street()
        terrace()
