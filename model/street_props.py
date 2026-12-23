"""Street fixtures modelled in local metres. No number plates or photo textures."""
from math import pi,tau,cos,sin
from random import Random
from geom import box,prism,placement,sheet,material,shape,beam,cyl,ring
from modern import limb,oval
from cafe_craft import drift
from traffic import loft

dark='282c2c'
rubber='242628'

def saddle(seed,paint,tail):
    loft([(.559,-.72,.018,.152,.12),(.641,-.725,-.023,.194,.126),
          (.684,-.694,.031,.191,.123)],paint,3)
    loft([(.668,-.709,.035,.192,.137),(.727,-.731,.062,.209,.155),
          (.793,-.663,.037,.195,.124),(.806,-.624,.018,.139,.092)],'373433',4)
    for s in (-1,1):
        box(-.387,s*.208,.736,.298,.012,.009,'998a79')
        beam((-.522,s*.138,.421),(-.715,s*.16,.779),.022,'757a78')
    with material('SnowCap'):
        if seed%3!=1:
            with placement(-.354,0,.805,pi/2):
                drift(0,0,.001,.394,.679,.083,seed,seat=True)
    if tail:
        loft([(.743,-.891,-.561,.137,.083),(.799,-.931,-.562,.19,.079),
              (.992,-.93,-.552,.194,.076)],paint,3)
        loft([(.957,-.939,-.547,.201,.071),(.997,-.947,-.548,.204,.089),
              (1.085,-.879,-.579,.174,.071)],dark,3)
        box(-.939,0,.929,.029,.236,.036,'a52b22')
        with material('SnowCap'):
            oval(-.751,0,1.082,.184,.169,.061,'e3e7ed',13,6)
    else:
        beam((-.673,0,.611),(-.756,0,.876),.048,'525456')
        oval(-.734,0,.883,.086,.183,.094,dark,10,5)
    box(-.735,0,.54,.061,.265,.081,'84251b')
    box(-.773,0,.558,.019,.16,.017,'d8634c')
    box(-.748,0,.417,.019,.178,.106,'516761')


def hood(seed,colour):
    # A quilt wrapped around the handlebar, folded forward over the saddle.
    v=[];f=[];col=[]
    sections=[(.333,.279,.221),(.359,.521,.286),(.39,.743,.317),(.402,.931,.342),
              (.351,1.013,.339),(.266,1.041,.343),(.117,.946,.302),
              (.017,.812,.277),(-.104,.688,.264),(-.191,.559,.194)]
    for i,(x,h,w) in enumerate(sections):
        for k in range(13):
            t=(k-6)/6
            crease=.016*cos(19*t+.67*i)+.009*sin(11*t-i)
            v.append((x+crease-.137*t*t,w*t,h+.014*cos(t*15+i)-.068*t*t))
            if i and k:
                p=i*13+k
                f.append((p-14,p-13,p,p-1))
                col.append(dark if k in (1,12) or i==9 else colour)
    with material('Fabric'):
        sheet(v,f,col)
        for s in [-1,1]:
            limb((.328,s*.24,1.019),(.197,s*.382,.941),
                 [(0,.091),(.7,.137),(1,.098)],colour,9)
            oval(.176,s*.388,.934,.091,.06,.082,dark,8,4)
    with material('SnowCap'):
        oval(.239,0,1.019,.201,.317,.119,'dbe2eb',15,7)
        if seed%3:
            for s in (-1,1):
                oval(.258,.307*s,1.058,.092,.128,.057,'e8edf1',10,5)


def basket(seed):
    with material('Metalwork'):
        box(.67,0,.587,.289,.384,.037,dark)
        for s in (-1,1):
            box(.665,s*.213,.812,.338,.019,.025,dark)
            box(.672+s*.161,0,.812,.023,.451,.025,dark)
            for j in range(7):
                t=j/6-.5
                beam((.67+t*.274,.177*s,.596),(.672+t*.315,.212*s,.814),.012,dark)
                beam((.67+.137*s,t*.382,.596),(.668+.161*s,t*.426,.814),.013,dark)
            box(.664,.193*s,.713,.301,.019,.013,dark)
            box(.671+.145*s,0,.713,.016,.397,.013,dark)
    if seed%4==0:
        oval(.669,0,.771,.138,.184,.176,'596475',11,5)
        with material('SnowCap'):oval(.669,0,.929,.114,.139,.053,'dde3ea',9,5)
    else:
        with material('SnowCap'):oval(.659,0,.613,.138,.193,.051,'d6dfe4',9,4)


def fork(c,seed):
    for s in (-1,1):
        limb((.527,s*.061,.241),(.386,s*.066,.783),[(0,.029),(.49,.029),(.5,.021),(1,.021)],'8c9694',8)
        beam((.391,.216*s,1.012),(.471,s*.325,.986),.016,'9aa3a2')
        limb((.372,s*.191,1.014),(.363,s*.358,1.001),[(0,.032),(.093,.035),(.96,.029),(1,.025)],dark,8)
    oval(.51,0,.452,.207,.097,.072,c,12,4)
    oval(.424,0,1.03,.14,.156,.104,c,12,5)
    with material('Glazing'):
        oval(.554,0,1.03,.03,.106,.07,'dfdec5',12,5)
    for j in range(4):box(.585,0,1.002+.018*j,.009,.129,.006,'c8ced2')
    for s in (-1,1):
        oval(.461,.146*s,1.022,.056,.023,.028,'d1a149',8,4)
    if seed%5:
        with material('SnowCap'):
            oval(.397,0,1.123,.124,.15,.046,'e4e9f0',12,5)


def powder_edges():
    # Small ridges are local accumulations from a cleared path.
    rng=Random(763541)
    for s in (-1,1):
        for x in range(-632,-500,4):
            if abs(x+569)<5 or rng.random()<.29:continue
            with placement(x,-1101.5+s*3.287,.064,pi/2):
                drift(0,0,0,rng.uniform(.24,.477),rng.uniform(1.54,4.47),
                      rng.uniform(.089,.181),abs(x+s))
    for x in [-637,-632,-625,-616,-605,-595,-585,-579,-562,-555,-544,-535,-521,-512,-503,-494]:
        with placement(x,-1105.477,.135):
            for i in range(9):
                a=tau*i/9
                with material('SnowCap'):
                    oval(.404*sin(a),.403*cos(a),.054,.205,.146,.099,'d7dfe5',8,4)


def crates(x,y):
    with placement(x,y,.122):
        r=Random(round(x*459))
        for i in range(r.randrange(2,4)):
            with placement(r.uniform(-.068,.076),0,.178+i*.327,r.uniform(-.21,.21)):
                box(0,0,0,.598,.389,.319,r.choice(['b58e6c','b2997a','aa815c']))
                box(0,0,0,.043,.395,.324,'c5a97f')
                box(.136,-.203,.047,.092,.011,.079,'e2dac3')
                for t in (-1,1):box(.3*t,0,.125,.009,.397,.029,'cbb595')
