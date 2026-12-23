"""Exterior studies along the west campus path and by the east shore."""
from math import pi,sin,cos,hypot,atan2
from pathlib import Path
import json
from geom import group,material,placement,frame,box,beam,cyl,prism,ring,ccw,poly,line,letter
from modern import (rect,positions,parapet,roof_plant,steps,glass,tile,joints,student,
                    streetlight,rail,window,oval,bicycle)
from west_road import height,lane
from guoruan import outdoor_unit
import layout as L

def old_ground():
    group('西区街景 · 旧田径场')
    # The worn oval north of the dormitories, distinct from the red track at Zhuyuan.
    with placement(-950,-1015.5,10.19,.014):
        def oval_track(r):
            return [(r*cos(pi*j/40),s*36.45+r*sin(pi*j/40))
                    for s,i in [(1,0),(-1,40)] for j in range(i,i+41)]
        with material('Bitumen'):
            poly(oval_track(42.62),.073,'b49072')
            poly(oval_track(34.38),.085,'929059')
            for r in [34.37,42.35]:
                line(oval_track(r),.108,.192,'d3b68c',True)
            for j in range(1,6):
                line(oval_track(34.5+j*1.34),.1,.048,'ba9e7f',True)
        with material('Metalwork'):
            for s in (-1,1):
                for k in [-1,1]:
                    beam((k*3.66,s*48,.083),(k*3.66,s*48,2.51),.094,'dbdbd2')
                    beam((k*3.66,s*48,2.47),(k*3.66,s*49.8,.081),.05,'b5b2a8')
                beam((-3.66,s*48,2.51),(3.66,s*48,2.51),.088,'ddded8')
                for v in [-59,-24,11,57]:
                    x=42.92*s
                    cyl(x,v,5.48,.116,11.83,'919c9c',8)
                    box(x,v,11.26,.183,2.156,.147,'818e8b')
                    for i in [-.78,-.26,.26,.78]:
                        box(x,v+i,11.62,.256,.437,.627,'ccd1ca')
                for v in range(-50,64,25):
                    rail(s*42.93,v,0,s*42.93,v+24.84,0,1.06,'526760',bars=4)
    with placement(-872.19,-1059.66,11.82,.014):
        with material('Bitumen'):
            box(0,-2,-.194,34.26,37.57,.517,'617a72')
            for x in [-7.71,7.71]:
                tile(x,0,.087,15.21,28.21,'48847a')
                line([(x-7.126,-13.69),(x+7.126,-13.69),(x+7.126,13.69),(x-7.126,13.69)],.109,.082,'e8e2d0',True)
                line([(x-7.126,0),(x+7.126,0)],.116,.081,'e8e2d0')
                line(ring(x,0,1.766),.12,.064,'efe7d4',True)
                for s in [-1,1]:
                    tile(x,s*10.92,.107,4.593,5.47,'b97254')
                    line(ring(x,s*8.2,1.71),.138,.094,'faf2dd',True)
                    cyl(x,s*14.15,1.667,.113,3.29,'1d6656',9)
                    beam((x,14.15*s,3.26),(x,12.52*s,3.61),.12,'1c5a51')
                    box(x,12.49*s,3.61,1.747,.117,1.163,'dee0d6')
                    line(ring(x,s*12.17,.257,12),3.194,.05,'ad4b38',True)
            for s in [-1,1]:
                for y in [-19.5,-1.5]:
                    rail(s*16.81,y,.075,s*16.81,y+18,.075,2.68,'315e4e',bars=7)
            rail(-16.8,-20,.07,16.8,-20,.07,2.29,'3f6a57',bars=8)
        for x,y,a in [(-2,11,2.2),(4.8,9,1.1),(10.4,12,1.7),(5.5,-11,2.1),(-6,-7,.6)]:
            student(x,y,.086,a,sport=True)

def gym():
    group('西区街景 · 星湖体育馆')
    with placement(-835.15,-1058.7,13.42,.014):
        box(0,0,3.018,36.83,49.82,13.44,'aa9886')
        box(0,0,10.894,36.93,49.974,3.124,'d2d2c3')
        for x,y,t,w,n in [(0,-24.91,0,36.83,8),(0,24.91,pi,36.83,8),
                          (-18.415,0,-pi/2,49.82,11),(18.415,0,pi/2,49.82,11)]:
            with frame(x,y,t):
                for j,u in enumerate(positions(w,n)):
                    glass(u,-.109,5.032,w/n-.46,6.597,4,4,rim='a3a89d',bar=.087)
                    box(u-w/n*.5,-.163,5.051,.321,.4,14.445,'d5d5c9')
                    if t==0 and j in (3,4):
                        glass(u,-.223,1.1,4.281,3.53,4,2,rim='adb7b2')
                        continue
                    glass(u,-.118,2.178,3.343,1.721,3,2,rim='6e7470')
                box(0,-.138,12.155,w+.31,.591,.391,'dddace')
                box(0,-.129,4.803,w,.473,.357,'cecbbf')
        with material('Metalwork'):
            box(0,0,12.608,37.95,50.78,.685,'717d80')
            for x in positions(37.47,37):box(x,0,13.021,.078,50.42,.154,'a4adad')
            for x in (-9.61,9.61):box(x,0,13.136,1.334,44.12,.376,'b0c0bc')
        box(-.06,-25.84,4.891,11.4,2.289,.36,'d2d2cd')
        box(0,-26.994,4.972,11.47,.155,.827,'314e5d')
        letter('星 湖 体 育 馆',0,-27.095,4.991,.689,'f7eddc')
        steps(0,-28.31,.553,9.437,3.43,.813,5)
        for u in [-6.574,7.071]:streetlight(u,-26.96,.027,5.418)

def wayside():
    group('西区街景 · 坡道与门厅')
    # Covered parking along the west buttress of the laboratory.
    with placement(*L.c4):
        with material('Metalwork'):
            for j in range(12):
                y=-43.817+j*2.583
                z=height(-954.3,-1138.8+y)-L.c4[2]+3.02
                for x in [42.33,46.44]:
                    box(x,y,z-1.702,.102,.105,3.46,'717e80')
                box(44.217,y,z,5.41,.114,.148,'a5adb0')
                if j==11:break
                for k in range(4):
                    box(44.217,y+.321+k*.643,z+.036,5.41,.637,.081,'a3b4b3')
    # Rounded northwest corner linking the two branches beside the old field.
    for a,b in [((-965.57,-1120.56),(-974.32,-1112.4)),((-974.32,-1112.4),(-984.89,-1102.56)),
                ((-984.89,-1102.56),(-1023,-1102.61))]:
        lane([a,b],4.548,'service',[a,b],.071)
    # Two storey dining hall, west frontage opposite the stair flight.
    with placement(-729.88,-1147.5,11.781,-pi/2):
        for x in [-15,-10,-5,5,10,15]:
            glass(x,-.167,.533,4.388,3.358,4,2,deep=True,rim='bcbeb8')
            box(x-2.43,-.263,2.357,.327,.44,5.66,'c7b6a4')
        box(0,-.834,4.469,40.25,2.06,.487,'d7d6c6')
        box(0,-1.937,4.574,11.239,.226,.938,'693c2c')
        letter('信息学部食堂',0,-2.086,4.561,.743,'efdcba')
        steps(0,-2.522,-.539,7.311,2.36,.948,6)
        for x in [-10,-6,6,10]:bicycle(x,-1.854,.176,pi/2)
    # Rails and side beds break up the long street. They follow the incline.
    for v in [-1,1]:
        for start,end in [(-733,-723),(-713,-704),(-701,-679),(-662,-643)]:
            y=-1101.23+v*4.842
            if v==1 and end<-676:continue
            for x in range(start,end):
                z=height(x,y)
                with material('Foliage'):
                    oval(x,y,z+.206,.453,.345,.296,'587440' if x%3 else '617642',6,3)
                beam((x,y-v*.48,z+.093),(x+1,y-v*.48,height(x+1,y)+.093),.159,'aeac9f')
    for x in [-736,-674,-665,-647]:
        for i in range(8):
            y=-1104.04+i*.775
            z=height(x,y)+.082
            beam((x-.811,y,z),(x+.811,y,z),.105,'f9eed5')
    # Along the descent to the stairs, planted verge and plain steel railing.
    for y in [-1142,-1137,-1132,-1127,-1122]:
        x=-786.1
        rail(x,y,height(x,y),x,y+5,height(x,y+5),.914,'748781',bars=4)
    for x in [-779,-775,-771,-767,-763,-759,-755]:
        for y in [-1147.98,-1151.735]:
            beam((x,y,height(x,y)+.119),(x+3.99,y,height(x+3.99,y)+.119),.188,'b0ac9e')
    # The shopping centre on the south edge is visible above the parked cars.
    group('西区街景 · 南侧街区')
    with placement(-863,-1232,29.684,.024):
        for x in [-50,-25,1,26]:
            box(x,0,.073,24.72,24.8,2.722,'b8b8b0')
            box(x,0,1.577,25.02,25.1,.376,'d4d4cd')
            roof_plant(x,-7.88,1.771,6)
        for x in [41,53]:
            box(x,-8,1.837,9.84,19.783,4.754,'aaa79d')
            parapet(x,-8,9.49,19.56,4.191,'bbc0b9')
        with material('Glazing'):
            oval(-61.333,-4.7,1.269,6.731,7.694,4.202,'91acba',19,8)

def national_lab():
    # Four-storey outline by the east bank. The institution's public photograph
    # supplies the pale portico, blue lettering and glazed return.
    data=json.loads(Path(__file__).with_name('map.json').read_text('utf8'))
    outline=ccw(next(p for i,p,holes,t in data['buildings'] if i==306407524))
    group('测绘遥感实验室 · 湖东大楼')
    z=16.14
    prism(outline,z-3.4,z+16.46,'e2e1dd','adaea2')
    for (x,y),(a,b) in zip(outline,outline[1:]+outline[:1]):
        w=hypot(a-x,b-y)
        with placement(x,y,z,atan2(b-y,a-x)):
            box(w/2,0,16.617,w+.229,.306,.614,'eeeae1')
            box(w/2,-.076,.091,w,.25,1.162,'aaa69c')
            if w<2:continue
            count=max(1,round(w/3.52))
            joints(w/2,-.016,.654,w,15.56,count,4,'c7c7be')
            for i in range(count):
                u=w*(i+.5)/count
                for j in range(4):
                    window(u,0,1.03+4.01*j,w/count*.612,2.669,2,trim='dbdedc',rim='9ba6a3')
                    if j and i%2:
                        with placement(u,0,.65+4.01*j):outdoor_unit(0,0)
    for x in [-508.3,-498.2]:
        roof_plant(x,-1165,z+16.49,3)
    with placement(-502.17,-1139.97,z,pi):
        with material('Paving'):
            box(0,-7.72,-.216,14.047,5.527,.287,'aaa89f')
            for x in positions(13.82,11):
                for y in positions(5.488,6):tile(x,y-7.72,-.064,1.228,.891,'bfbbb2')
        steps(0,-5.27,-.08,11.322,2.1,.697,4,c='c2c3bf')
        box(0,-1.48,.256,11.866,3.354,.719,'b8b5ad')
        glass(0,-.336,.611,8.134,3.638,6,2,rim='475359',deep=True)
        for s in [-1,1]:
            with material('Glazing'):
                box(s*5.29,-1.632,2.37,1.21,2.772,3.55,'91b4b1')
            for x in [s*2.84,s*4.994]:
                box(x,-2.787,2.387,.691,.693,3.602,'a9a69d')
        box(0,-1.826,5.128,13.037,3.88,2.104,'cfcfc8')
        box(0,-3.528,6.223,13.208,.651,.148,'eae9df')
        letter('测绘遥感信息工程全国重点实验室',0,-3.819,5.365,.595,'194d91')
        letter('L I E S M A R S',0,-3.819,4.709,.351,'194d91')
        for s in [-1,1]:
            box(s*5.631,-3.812,5.084,.721,.1,.699,'2b5687')
            for k in [-1,0,1]:
                rect(s*5.627,-3.882,5.023+k*.139,.459,.054,'f5f0de')
        rail(-5.35,-3.51,6.249,5.35,-3.51,6.249,.747,'999d9c')
        for x in [-4.01,3.65]:
            with material('Lantern'):box(x,-2.22,4.053,1.978,.136,.057,'fff5dc')

def build():
    old_ground()
    gym()
    wayside()
    national_lab()
