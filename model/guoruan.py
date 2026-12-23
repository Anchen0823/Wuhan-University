"""Guoruan C4 and its courtyard. +Y is north. All geometry in metres."""
from math import pi,tau,cos,sin,ceil
from random import Random
import layout as L
from west_site import local_z as ground
from geom import (frame,placement,group,material,box,beam,cyl,face,shape,letter)
from modern import (positions,rect,glass,joints,parapet,roof_plant,steps,
                    oval,student,bicycle,streetlight,limb)
from starstreet import scooter
from starpark import shrub

rng=Random(104218601)
slate='8998a5'
wall='d6d5ca'
frame_white='e8e8df'
hardware='a8b4b6'
coal='3c484f'
pitch=3.19
top=.29+7*pitch

def outdoor_unit(x,z):
    """Condenser on two little brackets. The rotor is a shallow dark recess."""
    with material('Metalwork'):
        for u in [-.31,.31]:
            box(x+u,-.234,z-.316,.061,.509,.072,'5c6567')
        box(x,-.275,z,.862,.369,.556,rng.choice(('cdd1cc','eeeee5','e0e4e2')))
        rect(x+.293,-.469,z+.084,.142,.06,'5c8495')
        a=x-.108
        for radius,depth,col in [(.236,.47,'828d91'),(.209,.485,'344049'),(.061,.51,'949c9e')]:
            face([(a+cos(i*tau/12)*radius,-depth,z+sin(i*tau/12)*radius) for i in range(12)],col)
        for i in range(-2,3):
            rect(a,-.502,z+i*.071,.37-abs(i)*.051,.014,'99a3a2')
        beam((x+.416,-.25,z+.083),(x+.584,-.087,z+.236),.043,'9c9e97')

def pane(x,b,w,h,n,barred=False):
    # Thin bevel, pale sliding sash, separate top light and shaded curtains.
    rect(x,-.02,b-.05,w+.17,h+.156,'596162')
    with material('Glazing'):
        rect(x,-.045,b,w,h,rng.choice(('405b6a','4f6569','62757c','374b54','405560','798789')))
        rect(x,-.058,b+h-.424,w,.417,rng.choice(('52666c','647377','879694')))
    if rng.random()<.55:
        width=w*rng.uniform(.17,.69)
        lit=rng.random()<.4
        with material('WindowLight' if lit else 'Paint'):
            rect(x+(w-width)*rng.choice((.5,-.5)),-.067,b+.01,width,h-.45,
                 rng.choice(('b4b1a0','c2c5c1','aaa798','93a3ab','c2b795')))
    with material('Metalwork'):
        for i in range(n+1):
            rect(x+w*(i/n-.5),-.084,b,.055 if i in (0,n) else .047,h,frame_white)
        for z in (b,b+h-.437,b+h):rect(x,-.095,z-.031,w+.053,.062,frame_white)
        box(x,-.09,b-.077,w+.183,.288,.09,'d1d3cd')
        if barred:
            for u in positions(w,max(3,int(w/.125))):rect(x+u,-.155,b,.022,h,'393f41')
            for z in (b+.35,b+h-.36):rect(x,-.161,z,w,.035,'b8b9ad')

def lobby(x,num):
    with frame(x,0):
        rect(0,-.013,.19,3.122,2.88,'47555a')
        glass(0,-.088,.27,2.708,2.55,4,1,rim='8c9b9e',deep=True)
        for s in (-1,1):
            box(s*1.613,-.25,1.593,.34,.61,3.1,'687782')
            box(s*.116,-.227,1.419,.04,.088,.612,'c5c9c0')
        box(0,-.83,3.096,4.213,2.079,.187,'88959a')
        box(0,-1.836,3.078,4.218,.097,.326,'4e6069')
        with material('Lantern'):
            box(0,-1.047,2.979,2.34,.112,.048,'ffedc5')
        box(0,-.428,.202,3.47,1.153,.19,'acafa9')
        box(0,-1.132,.149,3.706,.394,.13,'bbbdb8')
        box(1.662,-.592,2.247,.415,.067,.269,'274f76')
        letter(str(num),1.666,-.646,2.25,.218,'fbf9ed')

def long_wall(num,side):
    # Identical structural spacing on both sides. Court entries are tied to
    # the mapped cross paths. The opposite elevation has enclosed end bays.
    inside=(num==20)==(side==1)
    entries=[-17.84*side,11.39*side]
    joints(0,-.007,4.18,58.77,top-4.19,16,6,'b4b6af',.021)
    joints(0,-.007,.24,58.77,3.86,16,2,'727f89',.022)
    for x in (-28.88,-22.88,-8.13,6.6,21.29,28.89):
        with material('Metalwork'):
            cyl(x,-.128,top/2+.05,.069,top+.184,'b6bdbb',7)
            for j in range(7):box(x,-.115,.469+pitch*j,.189,.197,.069,'9ea4a0')
    for i,x in enumerate(positions(58.8,16)):
        stair=any(abs(x-v)<1.425 for v in entries)
        if inside and stair:lobby(min(entries,key=lambda a:abs(a-x)),num)
        if not inside and (i%4==2 or i==1):
            box(x,-.217,12.095,3.087,.47,20.802,'c9cabe')
            offset=-.463
        else:offset=0
        with frame(x,offset):
            for j in range(7):
                if inside and stair and not j:continue
                b=.29+j*pitch
                if i in (0,15):
                    pane(0,b+(.825 if j else 1.51),1.27 if j else 1.13,
                         1.79 if j else .59,2,not j)
                elif stair:
                    pane(0,b+.49,1.46,2.19,2,j==0)
                else:
                    pane(.127,b+.834,2.486,1.826,3,not j)
                    if j or i%2==0:outdoor_unit(-.802,b+.423)
                    if j and (i+j)%4==1:
                        beam((-1.21,-.44,b+.99),(1.36,-.44,b+.99),.031,hardware)
                        for s in [-1.21,1.36]:
                            beam((s,-.14,b+.832),(s,-.44,b+.988),.029,hardware)
        if i in (0,15):
            u=x+(2.049 if i==0 else -2.049)
            # Pale projecting utility riser with six narrow borrowed lights.
            box(u,-.302,12.766,1.245,.65,19.807,'d6d7d0')
            box(u,-.347,3.56,1.286,.741,1.362,slate)
            with frame(u,-.638):
                for j in range(1,7):pane(0,.31+j*pitch+.76,.727,1.707,1)
            cyl(u,-.305,1.492,.083,2.99,'687b83',8)

def residence(num,cy,z,half):
    group('国软 C4 · 信息学部20舍' if num==20 else '国软 · 信息学部19舍')
    with placement(0,cy,z):
        box(0,0,1.302,58.78,2*half,5.76,slate)
        box(0,0,(top+4.18)/2,58.78,2*half,top-4.18,wall)
        box(0,0,.244,58.83,2*half+.052,.358,'71818a')
        for side in (-1,1):
            with frame(0,-side*half,0 if side==1 else pi):long_wall(num,side)
            with frame(29.39*side,0,side*pi/2):
                joints(0,-.012,4.19,half*2,top-4.19,5,6,'b4b6af',.025)
                for x in (-half+.819,half-.819):
                    cyl(x,-.142,top/2,.079,top,'b5bcb6',8)
                for x in (-5.07,5.07):
                    for j in range(7):
                        pane(x,1.355+j*pitch,1.199,1.482,2,not j)
                box(0,-.065,7.931,2.625,.142,2.262,'f1efe5')
                box(0,-.152,7.931,2.459,.072,2.103,'345474')
                letter(str(num)+'舍',0,-.22,7.964,.98,'fffcf2')
        with material('Granite'):
            box(0,0,top+.032,58.42,2*half-.292,.06,'adaea3')
            for x in positions(58,15):box(x,0,top+.071,.032,2*half-.528,.027,'96998e')
            for y in (-4.2,0,4.2):box(0,y,top+.071,58.46,.042,.027,'929689')
        parapet(0,0,58.47,2*half-.31,top,rise=.49)
        for x in [-17.8,11.4]:
            box(x,0,top+.47,4.98,3.4,.82,'c2c1b7')
            box(x,0,top+.94,5.23,3.57,.154,'e4e4d7')
        for x in [-24.7,23.7]:roof_plant(x,half-2.48,top+.08,2)
        with material('SnowCap'):
            box(0,0,top+.108,58.38,2*half-.427,.072,'ebeef0')

def grade_patch(x1,x2,y1,y2,d,offset,col):
    m,n=max(1,ceil((x2-x1)/d)),max(1,ceil((y2-y1)/d))
    def at(i,j):
        x,y=x1+i*(x2-x1)/m,y1+j*(y2-y1)/n
        return x,y,ground(x,y)+offset
    pts=[at(i,j) for j in range(n+1) for i in range(m+1)]
    for j in range(n):
        for i in range(m):
            k=j*(m+1)+i
            a,b,c,e=[pts[t] for t in (k,k+1,k+m+2,k+m+1)]
            shape([a,b,c,e],[(0,1,2),(2,3,0)],rng.choice(col))

covers=((-27.4,-20.65,-13.594),(-14.72,7.73,-13.57),
        (15.98,23.18,-13.92),(-14.71,6.352,-24.895))

def cover(x1,x2,y):
    """Steel posts and translucent-looking blue-green roof lights."""
    span=x2-x1
    z=ground(x1,y)+2.83
    n=round(span/1.4)
    for i in range(n+1):
        x=x1+span*i/n
        with material('Metalwork'):
            box(x,y,z,.084,3.654,.127,'36464b')
            if i%3==0 or i==n:
                for k in [-1,1]:
                    h=ground(x,y+1.479*k)
                    box(x,y+1.479*k,(z+h)/2,.119,.129,z-h,'35434b')
                    beam((x,y+1.479*k,z-.51),(x,y+.916*k,z),.092,coal)
        if i==n:continue
        for j in [-1,0,1]:
            with material('Showcase'):
                box(x+span/n/2,y+1.18*j,z,span/n-.069,1.132,.063,
                    rng.choice(('7c9c9d','859f9d','688b91','769399')))
    with material('Metalwork'):
        for k in (-1.789,-.591,.591,1.789):
            box((x1+x2)/2,y+k,z,span+.093,.081,.135,'3a484b')
    with material('SnowCap'):
        box((x1+x2)/2,y,z+.094,span+.142,3.675,.09,'eff2f3')
    for k in range(int(span/1.087)):
        x=x1+.54+k*1.07
        v=y+rng.uniform(-.313,.32)
        bicycle(x,v,ground(x,v)+.082,pi/2+rng.uniform(-.346,.33))

def east_rack():
    """Narrow glazed return beside the fence. Leave the central drive clear."""
    x1,x2=27.49,29.49
    y1,y2=-16.35,-11.63
    top=ground(28.5,y1)+2.83
    width=(x2-x1)/3
    bay=(y2-y1)/6
    with material('Metalwork'):
        for i in range(4):
            x=x1+i*width
            box(x,(y1+y2)/2,top,.046,y2-y1+.054,.094,'34464f')
            box(x,(y1+y2)/2,top+.052,.051,y2-y1+.083,.016,'435864')
            if i==3:continue
            for j in range(6):
                with material('Showcase'):
                    box(x+width/2,y1+(j+.5)*bay,top,width-.019,bay-.039,.029,
                        ('73989f','76939e','83a2a5')[(i+j)%3])
        for j in range(7):
            y=y1+j*bay
            box(28.49,y,top,2.065,.055,.098,'364a53')
            box(28.49,y,top+.054,2.067,.04,.016,'4d6068')
            if j%3:continue
            for sign in (-1,1):
                x=28.49+sign*.928
                z=ground(x,y)+.075
                box(x,y,(z+top)/2,.094,.101,top-z,'314049')
                box(x,y,z+.053,.153,.164,.121,'47555a')
                beam((x,y,top-.47),(x-sign*.426,y,top-.079),.066,'374749')
        # The inner spine carries small weatherproof fittings and their rail.
        box(29.213,-13.99,1.311,.086,4.77,.177,'52616a')
        for j in range(6):
            y=y1+(j+.5)*bay
            box(29.141,y,1.326,.162,.436,.262,'ced2c9')
            for k in (-1,1):
                box(29.051,y+.087*k,1.345,.023,.094,.098,'485052')
                box(29.042,y+.087*k,1.405,.043,.11,.018,'9baba6')
    with material('SnowCap'):
        box(28.49,-13.99,top+.088,2.068,4.807,.078,'eef2f4')
    for j in range(4):
        x=28.31
        y=-15.82+j*1.099
        bicycle(x,y,ground(x,y)+.085,.162-j*.075)

def fence(x,a,b):
    with material('Metalwork'):
        n=ceil((b-a)/2.61)
        for i in range(n+1):
            y=a+i*(b-a)/n
            h=ground(x,y)
            box(x,y,h+1.041,.12,.126,2.095,'899492')
            if i==n:break
            t=y+(b-a)/n
            v=ground(x,t)
            for off in (.21,1.96):beam((x,y,h+off),(x,t,v+off),.063,hardware)
            for k in range(1,19):
                u=y+(t-y)*k/19
                box(x,u,h+(v-h)*k/19+1.079,.021,.024,1.736,'a6b0ab')

def courtyard():
    group('国软 C4 · 院门与车棚')
    with material('Paving'):
        grade_patch(-30.5,30.96,-29.58,-9.43,3.55,.079,('989b98','a3a39f','a0a09c','9e9f9e'))
        for u in [-17.87,11.39]:
            grade_patch(u-1.37,u+1.37,-29.52,-9.47,1.15,.106,('b5b3ae','b4b1aa'))
        grade_patch(-30.7,-29,-46.9,10.37,2,.052,('9e9f97',))
        grade_patch(29.29,31.18,-48.2,11.39,2,.067,('a2a29c',))
        for x in [-24,-13.6,-6.3,1.8,7.5,19.2,25.2]:
            box(x,-27.53,ground(x,-27.53)+.091,.103,.36,.044,'40494d')
        for i in range(2):
            x,y=(20.49,-21.19) if i else (-5.13,-24.3)
            h=ground(x,y)+.082
            cyl(x,y,h,.348,.036,'5d6363',16)
            cyl(x,y,h+.022,.303,.018,'7b7f78',16)
            for j in range(-2,3):box(x,y+.069*j,h+.035,.428,.021,.011,'565b5a')
    for x1,x2,y in covers:
        cover(x1,x2,y)
    east_rack()
    fence(29.72,-29.68,-21.05)
    fence(29.72,-16.386,-9.4)
    for s in (-1,1):
        y=-18.718+s*2.302
        z=ground(29.72,y)+.056
        box(29.72,y,z+1.128,.46,.463,2.313,'7c8885')
        box(29.72,y,z+2.269,.547,.558,.106,'b5baba')
        if s>0:box(29.72,y+s*1.31,z+.983,.07,2.147,1.873,'3f6256')
        else:
            for i in range(9):
                box(29.756,y+s*1.31,z+.24+.184*i,.027,2.147,.019,'81918d')
            beam((29.776,y-.295,z+1.742),(29.776,y-2.31,z+2.041),.051,'82908e')
        for j in range(13):
            box(29.782,y+s*(.298+j*.166),z+.976,.038,.021,1.829,'71907f')
    for k in range(8):
        x=14.85+k*1.118
        bicycle(x,-28.155,ground(x,-28.155)+.071,1.25+rng.uniform(-.38,.51))
    for x,y,a in [(-9,-17,-.3),(7.8,-19,-1.44),(12.69,-23.35,.8),(31.8,-26,-.9),
                  (9.5,-13.2,1.84),(34.19,-9.34,-.6),(34.37,-12.74,-.44)]:
        student(x,y,ground(x,y)+.09,a)
    for i in (0,1):scooter(30.41,-23.68-i*2.43,ground(30.41,-23.68-i*2.43)+.07,-1.555)
    for x,y in [(30.62,-32.76),(36.03,1.79),(36.14,-42.91),(45.4,-50.74),(91,-49.9)]:
        streetlight(x,y,ground(x,y),5.792,-1.362 if x>32 else 1.516)
    with material('Foliage'):
        for i in range(114):
            v=rng.uniform(-48.2,12.9)
            if 1.84<v<8.75:continue
            for x in [36.98,40.4]:
                oval(x,v,ground(x,v)+.336,.619,.694,rng.uniform(.298,.513),
                     rng.choice(('4a6a37','6c803e','3f633e','566a35')),6,3)
    for v in range(-48,13,2):
        if 1.5<v<9:continue
        shrub(36.992,v,ground(36.992,v),.78)
    # Drain gratings at the low edge of the drive and paver joints on the apron.
    with material('Metalwork'):
        for v in [-44,-32,-23,-8,1,12]:
            x=35.332-.005*v
            z=ground(x,v)+.102
            box(x,v,z,.316,.728,.034,'344249')
            for i in range(8):box(x,v-.32+i*.09,z+.021,.275,.029,.019,'9ba09c')
        for u in [-17.87,11.39]:
            for i in range(16):
                v=-28.598+i*1.159
                beam((u-1.32,v,ground(u-1.32,v)+.108),(u+1.32,v,ground(u+1.32,v)+.108),.012,'737873')
    for x in [36.42,40.86]:
        for v in range(-49,13,2):
            if 1<=v<9:continue
            beam((x,v,ground(x,v)+.094),(x,v+2,ground(x,v+2)+.094),.19,'a8aba1')

def tower_wall(w,n,screen=False):
    # The laboratory's lower granite courses continue behind the vertical glass.
    with material('Granite'):
        rect(0,-.016,-.82,w,8.96,'8e7e71')
        joints(0,-.025,-.78,w,8.87,n*2,7,'6c625c',.039)
    for x in positions(w,n):
        with frame(x,0):
            bay=w/n
            if not screen:
                box(-bay*.38,-.267,27.831,bay*.294,.621,40.11,'c9b69e')
            bw=bay if screen else bay*.664
            u=0 if screen else bay*.127
            with material('Glazing'):
                for j in range(10):
                    h=8.138+j*3.985
                    rect(u,-.069,h,bw,3.941,rng.choice(('3c5968','536d78','527380','43616f')))
                    rect(u,-.08,h,bw,1.119,'526374')
                    if j%4==1:
                        rect(u-.14*bw,-.102,h+1.339,.44*bw,1.46,'87999d')
            with material('Metalwork'):
                for j in range(11):
                    rect(u,-.13,8.131+j*3.984,bw,.068,'80939a')
                for q in positions(bw,6 if screen else 3):
                    box(u+q,-.239,28.012,.071 if screen else .086,.346,39.946,
                        'c1cacc' if screen else '8e9ca0')
    with material('Cladding'):
        box(0,-.186,48.045,w+.263,.563,.842,'d9d3c5')
        box(0,-.252,48.48,w+.44,.736,.147,'e4e0cf')

def laboratory():
    group('国软 · 星湖综合实验大楼')
    # L-shaped high north wing and stepped garden podium to the south.
    box(70.845,2.798,22.803,48.012,17.823,50.2,'baa794')
    box(67.68,-8.174,22.804,41.681,4.173,50.18,'b7a58d')
    for x,y,a,w,n,screen in [(70.845,11.712,pi,48.01,12,False),
                              (94.851,2.798,pi/2,17.82,4,False),
                              (46.839,.738,-pi/2,21.947,6,True),
                              (67.68,-10.261,0,41.68,10,False),
                              (91.686,-6.116,0,6.292,2,True),
                              (88.526,-8.167,pi/2,4.135,1,True)]:
        with frame(x,y,a):tower_wall(w,n,screen)
    with material('Granite'):
        box(70.85,2.841,47.926,47.812,17.628,.184,'a4a298')
        box(67.68,-8.071,47.941,41.289,4.327,.159,'9a9c98')
        box(83.86,6.09,49.16,15.31,9.06,2.536,'b4b1a7')
        box(83.86,6.09,50.48,15.57,9.327,.139,'dad6cb')
        box(53.516,5.897,49.003,10.713,8.591,2.067,'c1b9aa')
    for x in [65.88,84.42]:roof_plant(x,.04,47.986,5)
    for x in [60.03,69.21]:roof_plant(x,8.39,48.016,3)
    box(65.267,-21.962,3.01,36.912,15.936,10.26,'8b7e73')
    box(69.035,-12.121,3.01,29.431,3.941,10.26,'aea293')
    with material('Granite'):
        for x,y,a,w in [(65.26,-29.931,0,36.91),(46.809,-21.967,-pi/2,15.94),
                        (83.731,-21.967,pi/2,15.94)]:
            with frame(x,y,a):
                joints(0,-.036,0,w,8.09,round(w/1.48),7,'665b56',.047)
                for u in positions(w,int(w/4)):
                    glass(u,-.061,3.76,2.639,2.384,3,2,rim='767975')
        box(65.25,-21.96,8.148,37.32,16.229,.263,'cac5b7')
        parapet(65.25,-21.96,36.92,15.987,8.272,rise=.87)
        for x in [58,62.7,67.4,72.1,76.8]:
            box(x,-21.84,8.347,4.566,13.21,.154,'acaa9e')
    roof_plant(50.72,-21.8,8.32,2)
    # Three stair connections mapped around the podium.
    for x,y,a,w,run,rise in [(41.93,5.06,-pi/2,6.32,4.917,1.44),
                             (79.5,14.31,pi,5.064,2.68,1.06),
                             (100.44,-16.24,pi/2,7.544,5.6,1.94)]:
        z=ground(x,y)+.103
        with placement(x,y,z,a):
            steps(0,0,0,w,run,rise,round(rise/.16))
            box(0,run+1.154,rise-.364,w+.596,2.54,.727,'b8b2a6')
            if a==pi/2:
                box(0,run+5.464,rise-1.746,w+.24,11.137,3.467,'ab9f92')
                y0=run+9.61
            else:y0=run-.114
            glass(0,y0,rise,w-.28,4.61,6,2,deep=True)
            box(0,y0-.928,rise+4.62,w+.517,2.202,.267,'e3e0d6')
            with material('Metalwork'):
                for k in [-1,1]:cyl(k*(w/2-.147),y0-.965,rise+2.34,.117,4.642,'bdc2bf',9)
    with material('Paving'):
        grade_patch(41,46.94,-39,16,2,.062,('a29f96','a29f99','a4a198'))
        grade_patch(47,101,-50.8,-40.82,2.62,.056,('878984','838784'))
        grade_patch(45,98,11.68,15.89,1.9,.069,('aca999','afac9e'))
        grade_patch(94.6,101.928,-40.84,11.76,2.24,.068,('a8a8a1','a5a79e'))

def sedan(x,y,a):
    """Low-poly saloons with raked glass, arches and one-piece body panels."""
    z=ground(x,y)+.061
    c=rng.choice(('eeeee8','ececea','849199','424c55','8b3931','faf8ee'))
    with placement(x,y,z,a):
        sections=[(-2.238,.74,.68),(-2.024,.928,.915),(-1.382,.937,.926),
                  (-.785,.782,1.5),(.471,.767,1.521),(1.246,.91,.913),
                  (2.067,.874,.84),(2.21,.788,.647)]
        for i,((u,l,t),(v,m,w)) in enumerate(zip(sections,sections[1:])):
            with material('Glazing' if i in (2,4) else 'Metalwork'):
                face([(u,-l,t),(v,-m,w),(v,m,w),(u,l,t)],'41545b' if i in (2,4) else c)
            for s in [-1,1]:
                lo=min(t,.885)
                hi=min(w,.885)
                pts=[(u,s*min(.92,l+.04),.221),(v,s*min(.92,m+.04),.221),
                     (v,s*.923,hi),(u,s*.923,lo)]
                face(pts if s<0 else pts[::-1],c)
                if i in (2,3,4):
                    with material('Glazing'):
                        pts=[(u,s*.923,lo),(v,s*.923,hi),(v,s*m,w),(u,s*l,t)]
                        face(pts if s<0 else pts[::-1],'324754')
                    beam((u,s*l,t),(v,s*m,w),.061,c)
        for s in [-1,1]:
            box(s*2.178,0,.429,.142,1.604,.462,c)
            box(s*2.256,0,.452,.048,.563,.154,'284464')
            for t in [-1,1]:
                box(s*2.222,.621*t,.661,.077,.352,.145,'b12f2c' if s<0 else 'edf1e7')
                limb((s*1.396,t*.747,.339),(s*1.396,t*.96,.339),[(0,.319),(1,.319)],'252d32',12)
                limb((s*1.396,t*.957,.339),(s*1.396,t*.971,.339),[(0,.214),(1,.214)],'a7aeae',10)
            beam((-.202,s*.938,.877),(-.202,s*.78,1.506),.08,coal)
        with material('SnowCap'):box(-.139,0,1.532,1.328,1.624,.077,'f2f1ec')

def shared_bike(x,y,a):
    """Short step-through frame and a covered rear wheel, in fleet colours."""
    c=rng.choice(('ee6a35','e79b23','edb12b','a2bc53','d9dcda','e76d2d'))
    with placement(x,y,ground(x,y)+.086,a):
        for u in (-.525,.525):
            limb((u,-.069,.226),(u,.069,.226),[(0,.229),(1,.229)],'2c3438',10)
            for s in (-1,1):
                limb((u,.067*s,.226),(u,.078*s,.226),[(0,.138),(1,.137)],'939999',7)
        box(-.011,0,.224,1.024,.317,.094,'4b5457')
        oval(-.431,0,.457,.349,.186,.22,c,9,4)
        oval(-.342,0,.623,.341,.207,.132,c,7,3)
        oval(-.344,0,.753,.311,.191,.089,'363638',8,3)
        limb((.49,0,.249),(.322,0,.955),[(0,.068),(.21,.122),(.71,.156),(1,.087)],c,8)
        oval(.326,0,.978,.137,.178,.113,c,8,4)
        for side in [-1,1]:
            beam((.339,0,1.004),(.267,.34*side,1.035),.057,'393e3e')
            beam((-.715,.123*side,.653),(-.721,.123*side,.878),.031,'303836')
        beam((-.721,-.134,.878),(-.721,.135,.878),.037,'333e3d')
        oval(.444,0,.981,.037,.104,.067,'eff0df',7,3)
        oval(-.584,0,.547,.15,.217,.067,'e6ebda',7,3)
        with material('Metalwork'):
            box(.315,0,.273,.466,.378,.06,'465251')
            box(-.747,0,.538,.03,.125,.048,'a9332d')
        with material('SnowCap'):
            oval(-.344,0,.826,.343,.194,.083,'f3f3f2',7,3)
            oval(.343,0,1.07,.135,.329,.075,'ebefef',7,3)

def parking():
    group('国软 · 楼南停车场')
    with material('Bitumen'):
        grade_patch(-16.78,24.87,-78.9,-58.42,2.6,.069,('797b7a','7b7c7b','797b79'))
    for j,y in enumerate([-60.66,-63.35,-68.14,-71.2,-76.17]):
        for u in [-13.66,4.27]:
            for i in range(15 if u<0 else 18):
                if rng.random()<.073:continue
                x=u+i*.995
                v=y+rng.uniform(-.135,.135)
                shared_bike(x,v,pi/2+.214+rng.uniform(-.078,.092)+pi*(j%2))
            for s in [-1,1]:
                r=u+(-.73 if s==-1 else 14.95 if u<0 else 17.86)
                beam((r,y-1.112,ground(r,y-1.112)+.083),(r,y+1.111,ground(r,y+1.111)+.083),.039,'e6cf98')
    x,y=3.912,-67.57
    z=ground(x,y)
    cyl(x,y,z+1.321,.048,2.73,'737f87',8)
    with frame(x,y,pi):
        box(0,0,z+2.362,.761,.068,.812,'23496d')
        letter('P',0,-.051,z+2.413,.727,'f8f5e8')
    for i in range(18):
        x=49.194+2.868*i
        if i not in (3,4,8,15):sedan(x,-47.888,pi/2*rng.choice([1,-1]))
        u=x-1.44
        beam((u,-50.731,ground(u,-50.731)+.083),(u,-45.341,ground(u,-45.341)+.083),.052,'dcd8c7')
    for y in [-36,-33.2,-28,-25,-22,-8,-5.28,-2.39,2.65,5.54,8.46]:
        sedan(98.87,y,rng.choice((0,pi)))

def build():
    with placement(*L.c4):
        residence(20,0,0,9.61)
        residence(19,-38.67,.94,9.2)
        courtyard()
        laboratory()
        parking()
