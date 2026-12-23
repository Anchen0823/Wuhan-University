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
        box(x,-.234,1.602,2.596,.53,3.201,'8f5541')
        for j in range(29):
            rect(x,-.505,j*.106,2.587,.011,'c58a69')
            for i in range(8):rect(x+(i-3.72+.5*(j%2))*.319,-.508,j*.106,.012,.106,'b88069')
        rect(x-.215,-.526,.295,1.782,2.519,'253f62')
        letter('LUCK IN HAND',x-.215,-.548,2.40,.223,'c8d3e2')
        letter('星 湖 路',x-.215,-.55,.561,.129,'bac6d8')
        with frame(x-.215,-.565):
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

def rounded(x,y,z,w,d,h,c,R=.229):
    p=[]
    for j in range(4):
        angle=j*pi/2
        u=x+(w/2-R)*(1 if j in (0,3) else -1)
        v=y+(d/2-R)*(1 if j in (0,1) else -1)
        for k in range(6):
            a=angle+pi*.1*k
            p.append((u+cos(a)*R,v+sin(a)*R))
    prism(p,z,z+h,c)

def terrace():
    group('星湖路咖啡店 · 景观台阶和店外坐凳')
    with placement(*L.coffee[:2],0):
        with material('Paving'):
            box(-9.77,4.79,.044,11.19,15.44,.176,'8d908b')
            for j in range(16):
                box(-9.69,j*.934-2.68,.132,11.0,.011,.009,'676662')
            for j in range(11):
                box(-14.89+j*1.063,4.87,.132,.014,15.27,.009,'73736c')
            # Drainage channel alongside shop windows.
            box(-4.93,4.801,.139,.222,15.59,.025,'484b4c')
            for j in range(157):
                box(-4.93,-2.948+.098*j,.154,.188,.028,.017,'727577')
            box(-5.49,4.91,.208,1.02,9.592,.148,'a19989')
            box(-6.024,4.87,.24,.064,9.66,.106,'d0b893')
            for j in range(4):
                box(-10.049,8.61+.372*j,.19+j*.079,7.82,.385,.19+j*.157,'b0a692')
                box(-10.049,8.416+.372*j,.268+j*.157,7.84,.049,.048,'f0deb5')
            box(-10.36,12.34,.35,8.44,4.976,.81,'978978')
        with material('Granite'):
            box(-13.87,3.191,.281,1.73,11.94,.465,'8d8575')
            box(-13.87,3.191,.51,1.931,12.16,.115,'bab4a2')
            box(-10.1,14.42,.913,8.093,.632,.731,'9a9484')
        for x,y in [(-13.85,-2.262),(-13.97,1.43),(-13.811,6.94)]:
            cyl(x,y,3.77,.226,7.511,'605346',9)
            with material('Foliage'):
                for j in range(8):
                    a=j*2.4
                    p=(x+1.67*cos(a),y+1.67*sin(a),5.218+.44*j)
                    beam((x,y,3.34+j*.22),p,.144,'584b3c')
                    oval(*p,1.45,1.27,1.275,r.choice(['6c703a','585e31','78502b','465338']),8,4)
        for j in range(7):
            shrub(-13+j*1.093,14.631,1.137,r.uniform(.961,1.734),True)
        for n,(x,y,size) in enumerate([(-8.04,.74,1.36),(-8.65,3.158,1.221),(-8.446,5.816,1.299),
                                      (-10.84,1.916,1.902),(-11.455,5.236,1.691)]):
            with material('Metalwork'):rounded(x,y,.153,.582,size-.134,.106,'404340')
            with material('Granite'):
                rounded(x,y,.256,.71,size,.349,'d58a65',.31)
                rounded(x,y,.599,.703,size-.02,.035,'e2a079',.31)
                for s in (-1,1):box(x+s*.359,y,.424,.012,.014,.31,'be7856')
            with material('SnowCap'):
                snow=Random(1363+n)
                for j in range(25):
                    oval(x+snow.uniform(-.21,.21),y+snow.uniform(-.5,.5)*(size-.387),.656,
                         .141,.151,snow.uniform(.04,.148),'e6ebf1',7,4)
        with material('Timber'):
            for x,y in [(-11.047,7.176),(-12.137,6.616),(-7.264,11.661)]:
                z=.752 if y>8 else .135
                cyl(x,y,z+.066,.346,.126,'514c42',12)
                cyl(x,y,z+1.38,.039,2.73,'76624d',9)
                with material('Fabric'):
                    turn(x,y,z,[(.636,.211),(.721,.32),(1.346,.167),(1.76,.223),(2.616,.057)],'846445',10)
                    for j in range(10):
                        a=j*tau/10
                        beam((x+.33*cos(a),y+.33*sin(a),z+.681),(x+.034*cos(a),y+.034*sin(a),z+2.677),.025,'694833')
                    cyl(x,y,z+1.494,.212,.091,'443d31',9)
        for x,y in [(-12.25,10.877),(-9.141,11.785),(-7.069,7.623)]:
            z=.75 if y>10 else .15
            cyl(x,y,z+.417,.052,.801,'3b4241',8)
            cyl(x,y,z+.831,.409,.066,'b4875e')
            for s in [-1,1]:
                u=x+.66*s
                cyl(u,y,z+.48,.212,.076,'835838',10)
                for g in [-1,1]:
                    beam((u+s*.173,y+.122*g,z),(u+s*.17,y+.121*g,z+.845),.036,'554635')
                    beam((u-s*.173,y+.122*g,z),(u-s*.14,y+.121*g,z+.463),.036,'554635')
                box(u+s*.173,y,z+.833,.04,.303,.121,'b99465')
        with material('Metalwork'):
            for s in [-1,1]:
                box(-10.41+s*4.03,11.473,1.027,.101,4.834,.563,'6f6150')
        lamp(-12.74,10.41,4.09)
        with material('Paving'):
            for x,y in [(-6.71,2.21),(-11.95,3.31),(-7.3,6.3),(-10.53,-.177)]:
                cyl(x,y,.144,.233,.02,'494840',24)
                for i in range(7):
                    box(x,y+.048*(i-3),.158,.324,.016,.008,'333431')
        # Leftover banks where the cleared walk meets the shop and the steps.
        with material('SnowCap'):
            snow=Random(824)
            for x,y,span in [(-5.144,-.078,1.68),(-5.239,1.32,1.14),(-11.682,8.038,1.051),
                             (-12.965,2.134,2.608),(-13.019,6.916,1.37)]:
                for j in range(35):
                    u=snow.uniform(-.236,.236)
                    v=snow.uniform(-.5,.5)*span
                    h=(1.-abs(u)*2.46-abs(v)*.24/span)*snow.uniform(.155,.394)
                    oval(x+u,y+v,.164,.176,.175,h,'e1e4e7',7,4)

def wheel(x):
    # Wheel axis along the local Y axis.
    q=[(x+rho*cos(i*tau/14),t,.238+rho*sin(i*tau/14)) for i in range(14)
       for t,rho in [(-.048,.236),(.048,.236),(.048,.159),(-.048,.159)]]
    shape(q,[(4*i+k,4*((i+1)%14)+k,4*((i+1)%14)+(k+1)%4,4*i+(k+1)%4)
             for i in range(14) for k in range(4)],'252828')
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
        oval(-.306,0,.724,.391,.21,.081,'393432',10,4)
        box(-.521,0,.813,.453,.367,.021,dark)
        if sin(x*3.06+y)>.016:
            with material('SnowCap'):
                oval(-.381,0,.817,.359,.187,.052,'d6dce3',10,4)
                oval(.4,0,1.127,.117,.128,.051,'e4e9f0',7,4)
        if r.random()<.61:
            box(-.74,0,.717,.109,.263,.202,c)
            oval(-.694,0,.826,.078,.157,.059,dark,7,3)
        box(-.734,0,.546,.053,.243,.081,'932620')
        beam((.54,0,.235),(.361,0,.954),.069,'798282')
        beam((.4,0,.26),(.392,0,.79),.17,c)
        oval(.401,0,.728,.099,.229,.297,c,8,4)
        box(.385,0,1.012,.059,.675,.049,dark)
        oval(.424,0,1.03,.14,.139,.104,c,8,3)
        oval(.537,0,1.03,.038,.109,.071,'e9e3c5',8,3)
        for s in [-1,1]:
            beam((.39,s*.207,.992),(.427,s*.366,1.267),.027,'535c62')
            oval(.419,s*.366,1.283,.041,.086,.059,dark,7,4)
            oval(.392,s*.366,1.283,.014,.062,.049,'a5b6bd',7,3)
        if r.random()<.71:
            box(.67,0,.596,.273,.407,.056,dark)
            for s in [-1,1]:
                box(.668,s*.213,.798,.302,.024,.027,dark)
                box(.67+s*.146,0,.798,.021,.444,.027,dark)
                for i in range(4):
                    t=i/3
                    beam((.55+.24*t,.203*s,.596),(.533+.29*t,.212*s,.8),.017,dark)
                    beam((.677+.116*s,-.2+.4*t,.596),(.668+.152*s,-.216+.432*t,.8),.014,dark)
        if r.random()<.412:
            with material('Fabric'):
                hood=r.choice(['969799','b5bcc3','61767c','a59987'])
                oval(.093,0,.732,.36,.326,.273,hood,8,4)
                oval(.178,0,.908,.294,.334,.174,hood,8,4)
            with material('SnowCap'):
                oval(.179,0,1.032,.267,.292,.113,'e1e6ed',9,4)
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
        with material('Paint'):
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
