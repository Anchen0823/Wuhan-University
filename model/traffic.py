"""Anonymous transport props for the west road. Locations are illustrative."""
from contextlib import contextmanager
from math import sin,cos,pi,tau,atan2
from random import Random
import geom
from geom import placement,material,shape,beam,box,face,group,cyl
from modern import limb,oval

trim='26292b'
brake='96221b'
alloy='a6a9a5'

@contextmanager
def on_grade(road,d,w,angle=0):
    """Fit tangent and crossfall at the car's centre to all tyre contacts."""
    x,y,z=road.at(d,w)
    p=road.at(d+1,w)
    q=road.at(d,w+1)
    t=atan2(p[1]-y,p[0]-x)
    a,b=p[2]-z,q[2]-z
    current=geom.current
    base={k:len(v[0]) for k,v in geom.meshes.items() if k[0]==current}
    with placement(x,y,z,t+angle):yield
    m=a*cos(t)-b*sin(t)
    n=b*cos(t)+a*sin(t)
    for key,(pts,_,__) in geom.meshes.items():
        if key[0]!=current:continue
        for j in range(base.get(key,0),len(pts)):
            u,v,h=pts[j]
            pts[j]=(u,v,h+(u-x)*m+(v-y)*n)


def tyre(x,s,c):
    y=s*.728
    def disk(y1,y2,r,c,n=18):
        limb((x,y+y1*s,.322),(x,y+y2*s,.322),[(0,r),(1,r)],c,n)
    limb((x,y-.095*s,.322),(x,y+.118*s,.322),
         [(0,.295),(.094,.326),(.842,.326),(1,.296)],'222224',24)
    disk(.116,.129,.241,alloy,24)
    disk(.129,.136,.213,'3b3e42')
    disk(.131,.14,.157,'6c6d6a')
    disk(.141,.168,.064,'b3b7ba')
    disk(.168,.175,.036,'3d4247',12)
    for i in range(6):
        t=i*tau/6
        def p(u,r,k):return x+r*cos(u),y+s*k,.322+r*sin(u)
        for a in (-1,1):
            beam(p(t,.043,.15),p(t+a*.178,.222,.14),.024,'bac1c5')
    # Trim over the curved opening; a shadowed wheelhouse behind it.
    pts=[]
    for i in range(15):
        t=i*pi/14
        for v,r in [(.845,.355),(.895,.355),(.886,.382)]:
            pts.append((x+r*cos(t),s*v,.331+r*sin(t)))
    faces=[(i,i+1,i+4,i+3) for i in range(42) if i%3!=2]
    shape(pts,[f[::s] for f in faces],[trim,c]*14)


def loft(rings,c,steps=4):
    # Horizontal cross sections, each with four independent rounded corners.
    pts=[]
    k=4*(steps+1)
    for z,l,r,w,a in rings:
        a=min(a,(r-l)*.475,w*.965)
        for j,(u,v) in enumerate([(r-a,w-a),(l+a,w-a),(l+a,a-w),(r-a,a-w)]):
            for i in range(steps+1):
                t=(j+i/steps)*pi/2
                pts.append((u+a*cos(t),v+a*sin(t),z))
    fs=[tuple(reversed(range(k))),tuple(range(len(pts)-k,len(pts)))]
    for b in range(0,len(pts)-k,k):
        for i in range(k):
            t=b+(i+1)%k
            fs.append((b+i,t,t+k,b+i+k))
    shape(pts,fs,c)


def car(c,model):
    van=model=='van'
    saloon=model=='saloon'
    l,r,h=(-2.33,2.33,1.95) if van else (-2.24,2.19,1.447) if saloon else (-2.258,2.234,1.656)
    waist=.948 if van else .923
    rear=(-2.16 if van else -1.02 if saloon else -1.622)
    top=1.39 if van else .522
    foot=1.846 if van else 1.31
    back=-2.253 if van else -1.826 if saloon else -2.155
    mid=-.171 if not van else .512
    with material('CarPaint'):
        # The undertray, bumpers and narrow core leave open wheel housings.
        loft([(.211,l+.12,r-.16,.715,.235),(.314,l+.025,r-.029,.739,.216),
              (.723,l,r,.756,.184)],trim)
        loft([(.666,l+.02,r-.032,.866,.238),(.765,l+.039,r-.058,.867,.197),
              (waist,l+.089,r-.248,.817,.193)],c)
        wheelbase=1.434 if van else 1.351
        for a,b in [(l,-wheelbase-.361),(-wheelbase+.361,wheelbase-.361),(wheelbase+.361,r)]:
            loft([(.251,a+.048,b-.043,.764,.102),(.358,a+.014,b-.014,.831,.115),
                  (.66,a,b,.864,.1),(.724,a,b,.865,.098)],c)
            box((a+b)/2,0,.261,b-a-.06,1.593,.092,trim)
        for s in (-1,1):
            for u in (-wheelbase,wheelbase):tyre(u,s,c)
            box(0,s*.838,.332,1.984,.04,.09,trim)
            box(0,s*.864,.355,1.942,.023,.018,alloy)
            box(mid,s*.871,.629,.012,.008,.531,'454647')
            for u in (mid+.203,mid-.89):
                box(u,s*.862,.808,.182,.033,.038,alloy)
            for e,k in [(l,-1),(r,1)]:
                x=e-k*.056
                oval(x,s*.56,.707,.091,.218,.081,brake if k==-1 else 'ede9d9',13,5)
                box(x+.079*k,s*.551,.72,.028,.268,.025,'ea5034' if k==-1 else 'ffffff')
                box(e-k*.014,s*.601,.406,.045,.16,.046,'872422' if k<0 else trim)
            beam((foot-.262,s*.762,waist),(foot-.39,s*.995,waist+.099),.049,trim)
            oval(foot-.36,s*1.038,waist+.138,.094,.128,.055,c,10,4)
            oval(foot-.439,s*1.038,waist+.135,.025,.099,.041,'74848c',10,4)
        for v,k in [(l,-1),(r,1)]:
            if k>0:
                box(v-.016,0,.544,.066,1.093,.249,trim)
                for j in range(3):
                    box(v+.019,0,.483+j*.063,.021,1.075,.016,'7b8285')
            box(v+k*.034,0,.537,.032,.463,.154,'355581')
            box(v+k*.051,0,.448,.034,.531,.022,alloy)
            if k<0:
                for j in range(7):
                    box(v-.019,0,.238+j*.019,.024,.769-.007*j,.01,'383d3e')
                box(v-.016,0,.823,.032,.82,.012,alloy)
                box(v-.047,0,.756,.039,.099,.052,'b9b9b5')
                for s in (-1,1):
                    box(v-.033,.336*s,.298,.036,.116,.038,'ac3631')
        loft([(waist-.028,back-.033,foot+.049,.826,.125),
              (waist+.021,back,foot,.812,.124)],'303239')
        with material('Glazing'):
            loft([(waist,back,foot,.805,.126),(h-.076,rear,top,.692,.153)],'3c505b')
        loft([(h-.084,rear-.023,top+.034,.702,.167),
              (h-.037,rear+.057,top-.054,.685,.212),(h,rear+.3,top-.246,.568,.178)],c)
        for s in (-1,1):
            # Follow the window taper at each station, including the
            # quarter lights. A thin seal catches the skylight.
            for x1,x2 in ((back+.122,rear+.141),(mid,mid-.017),(foot-.122,top-.141)):
                beam((x1,s*.813,waist+.008),(x2,s*.694,h-.073),.053,trim)
            for z,q,a,b in [(waist+.027,.814,back+.11,foot-.103),
                            (h-.092,.698,rear+.134,top-.132)]:
                beam((a,s*q,z),(b,s*q,z),.027,'282b2f')
            beam((back+.142,s*.825,waist-.011),(foot-.134,s*.825,waist-.011),.023,alloy)
            for i,(u,v) in enumerate([(back+.086,rear+.11),(mid,mid-.017),(foot-.086,top-.077)]):
                beam((u,s*.779,waist),(v,s*.675,h-.054),
                     [.143,.085,.098][i],c if i!=1 else trim)
            if van:
                beam((-1.01,s*.795,waist),(-1.01,s*.678,h-.056),.068,trim)
                box(-.122,s*.87,.596,1.553,.013,.026,'686f71')
                for u in [-1.11,.752]:
                    box(u,s*.872,.64,.014,.007,.536,'4b5054')
            if not saloon:
                beam((rear+.174,s*.61,h-.061),(rear+.296,s*.61,h+.043),.052,trim)
                beam((top-.17,s*.61,h-.061),(top-.268,s*.61,h+.043),.052,trim)
                box((top+rear)/2,s*.61,h+.044,top-rear-.531,.052,.042,'525a5e')
        for s in (-1,1):
            t=.077/(h-.076-waist)
            p=foot*(1.-t)+top*t+.017
            beam((p,s*.29-.228,waist+.077),(p,s*.29+.238,waist+.077),.024,trim)
            beam((foot-.013,s*.29+.126,waist+.012),(p,s*.29-.008,waist+.079),.018,trim)
        for y in (-.68,.68):
            beam((foot-.11,y,waist+.03),(r-.241,y*.91,.818),.015,'54555a')
        # Back-light heater strips are attached to the slope of the glass.
        for i in range(1,9):
            t=i/10
            u=back*(1-t)+rear*t-.003
            z=waist+(h-.076-waist)*t
            beam((u,-.505,z),(u,.505,z),.005,'635d56')
        with material('SnowCap'):
            # A second, shallower layer gathers on bonnet, boot and mirrors.
            if foot<r-.29:
                loft([(.818,foot+.017,r-.131,.729,.114),
                      (.909,foot+.022,r-.185,.693,.123),
                      (.964,foot+.044,r-.237,.619,.15)],'d6dce0',7)
            if saloon:
                loft([(.857,l+.151,back+.13,.749,.062),(.94,l+.184,back+.07,.701,.072),
                      (.974,l+.232,back+.032,.559,.077)],'dce0e2',6)
            for s in (-1,1):
                oval(foot-.36,s*1.038,waist+.186,.107,.126,.036,'d5dbe0',11,4)
            loft([(h-.038,rear+.028,top-.037,.668,.226),
                  (h+.054,rear+.187,top-.127,.606,.222),
                  (h+.068,rear+.414,top-.286,.546,.187)],'e2e9ee',6)


def shared_bike(c,boxy=False):
    """Small, short-wheelbase e-bike with a step-through footwell."""
    for x in [-.49,.548]:
        limb((x,-.056,.213),(x,.056,.213),[(0,.186),(.13,.214),(.86,.214),(1,.186)],trim,14)
        limb((x,-.063,.213),(x,.063,.213),[(0,.14),(1,.14)],'40504c',12)
        limb((x,-.067,.213),(x,.067,.213),[(0,.091),(1,.091)],'878782',10)
        for s in [-1,1]:
            beam((x,.073*s,.201),(x*.737,.073*s,.481),.044,alloy)
    box(-.01,0,.211,.741,.341,.093,c)
    box(-.003,0,.271,.731,.288,.029,'353c3f')
    beam((.396,0,.234),(.266,0,.891),.073,trim)
    oval(.336,0,.649,.078,.209,.288,c,14,7)
    box(.259,0,.731,.022,.181,.084,'373e38')
    box(.24,0,.731,.016,.106,.054,'687471')
    oval(.507,0,.448,.223,.088,.063,c,9,4)
    box(-.32,0,.451,.416,.334,.344,c)
    oval(-.45,0,.462,.288,.189,.16,c,10,4)
    oval(-.341,0,.715,.328,.212,.081,'282d2d',10,4)
    box(-.647,0,.494,.076,.191,.074,brake)
    box(-.63,0,.39,.013,.135,.087,'669675')
    box(.252,0,.958,.071,.631,.044,trim)
    oval(.261,0,.976,.126,.132,.102,c,14,7)
    for s in (-1,1):
        limb((.25,.186*s,.96),(.25,.337*s,.96),[(0,.023),(.12,.028),(.88,.021),(1,.029)],'303536',8)
        beam((.3,s*.193,.966),(.312,s*.296,.932),.013,'a6a5a1')
    oval(.371,0,.982,.036,.099,.067,'f1eadb',9,3)
    for s in [-1,1]:
        box(.453,s*.189,.762,.328,.022,.024,trim)
        box(.449+s*.168,0,.762,.018,.394,.024,trim)
        for j in range(4):
            beam((.342+j*.076,s*.163,.592),(.302+j*.097,s*.191,.773),.016,trim)
            beam((.443+s*.121,.095*j-.145,.592),(.446+s*.167,.116*j-.173,.763),.013,trim)
        if boxy:
            beam((.26,s*.195,.972),(.34,s*.339,1.213),.024,trim)
            oval(.34,s*.339,1.245,.04,.077,.055,trim,7,3)
    if boxy:
        loft([(.564,-.812,-.542,.158,.051),(.636,-.85,-.526,.178,.055),
              (.872,-.865,-.508,.19,.065)],c)
        loft([(.845,-.872,-.496,.193,.069),(.876,-.872,-.496,.193,.067)],trim)
        loft([(.876,-.875,-.494,.195,.067),(.902,-.865,-.504,.19,.068),
              (.924,-.781,-.545,.166,.063)],c)
        box(-.869,0,.823,.034,.081,.083,'4c5456')
        box(-.893,0,.826,.027,.05,.048,'9a9b95')
        for s in (-1,1):
            box(-.853,s*.107,.77,.022,.085,.027,'bb3626')
            box(-.67,s*.19,.789,.206,.021,.034,'dfe3bd')
    else:
        beam((-.668,0,.511),(-.68,0,.875),.047,alloy)
        box(-.676,0,.882,.109,.262,.142,c)
        box(-.737,0,.89,.021,.206,.051,'e5d86a')
    box(.448,0,.596,.267,.334,.034,trim)
    with material('SnowCap'):
        oval(-.341,0,.773,.316,.203,.067,'e1e5e7',10,4)
        if boxy:oval(-.686,0,.917,.194,.204,.047,'e0e4ea',9,4)


def parking(road):
    group('西区街景 · 星湖三路停车带')
    def station(y):return y-road.frame[0][1]
    for y,shade,model in [(-1137.34,'e1e0d9','saloon'),(-1131.7,'acb7bc','van'),
                          (-1126.2,'39434e','suv'),(-1118.97,'e3e1d8','suv'),(-1113.48,'dddcd8','saloon')]:
        with on_grade(road,station(y),-2.345,.016*cos(y)):
            car(shade,model)
    r=Random(4028)
    with material('Paint'):
        for y0,n in [(-1142.5,6),(-1133.6,8),(-1125.61,9),(-1115.83,9)]:
            for j in range(n):
                y=y0+j*.861+r.uniform(-.065,.065)
                c=r.choice(['c6cfba','43464b','a2cc29','9dc529','2fa582','d7ad33','4b534d'])
                with on_grade(road,station(y),r.uniform(2.232,2.441),pi*.5+r.uniform(-.2,.15)):
                    shared_bike(c,r.random()<.354)
    with material('Marking'):
        for y in [-1140.12,-1134.58,-1128.93,-1123.41,-1121.71,-1116.21,-1110.61]:
            d=station(y)
            road.ribbon(d,d+.089,-3.205,-1.48,'dfdecf',.018)
