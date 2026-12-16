"""Shared survey lines for the relief, planting, bridge and promenade.

Coordinates come from the same local OSM extract used for the campus.
The datum is a design grade. Dimensions below are estimates in metres.
"""
import json
from pathlib import Path
from random import Random
from math import hypot,ceil
from layout import grove,xinghu

data=json.loads(Path(__file__).with_name('map.json').read_text('utf8'))
roads={i:p for i,_,_,p in data['roads']}
shore=next(p for i,_,_,p in data['areas'] if i==295111844)
if shore[0]==shore[-1]:shore=shore[:-1]
# Both halves start at the column landing and run out to a bank.
arms=(list(reversed(roads[1495928519])),roads[122625902])
water=-1.18
deck=.12
crest=1.8

def mound(x,y):
    u,v=x-grove[0],y-grove[1]
    r=hypot(u/9.65,v/10.2)
    f=max(0,min(1,(1-r)/.66))
    return crest*f*f*(3-2*f)

def sample(path,spacing,closed=False):
    p=list(path)
    if closed:p.append(p[0])
    for (a,b),(c,d) in zip(p,p[1:]):
        n=max(1,ceil(hypot(c-a,d-b)/spacing))
        for j in range(n):yield a+(c-a)*j/n,b+(d-b)*j/n
    if not closed:yield p[-1]

def planting():
    r=Random(1156)
    # The paths beside the steps and the bridge mouths remain clear.
    for x,y in [
        (-635,-1204),(-627.2,-1201.4),(-630,-1192),(-632,-1176),
        (-627,-1163),(-631,-1144),(-629,-1136),(-626,-1122),
        (-618,-1205),(-606.6,-1198.6),(-593,-1197),(-585,-1204),
        (-631,-1186),(-636,-1195),(-635,-1171),(-625,-1159),
        (-621,-1150),(-613,-1159),(-617,-1144),(-619,-1121),
        (-609.8,-1141),(-608,-1146),(-585,-1121),(-578,-1123),
        (-562,-1121),(-554,-1120),(-542,-1126),(-533,-1131),
        (-589,-1186),(-575,-1189),(-565,-1191),(-554,-1190),
        (-546,-1186),(-529.8,-1187),(-535,-1174),(-541,-1177),
        (-526,-1134),(-514,-1142),(-515,-1152),(-519,-1167),
        (-510,-1134),(-517,-1128),(-512,-1119),(-525,-1116),
        (-538,-1117),(-550,-1115),(-627,-1115),(-600,-1186),
        (-594,-1204),(-572,-1204),(-559,-1202),(-545,-1203),
        (-522,-1203),(-514,-1207),(-503,-1207),(-493,-1206)]:
        yield x,y,round(r.uniform(8.7,14.2),2),6 if (x+y)%3 else 7
    for i in range(5):
        yield -636+i*4.25,-1120-r.uniform(3,12),r.uniform(8,13),6
    for i in range(9):
        yield -552+5.1*i,-1111-r.uniform(1,5),r.uniform(9.6,14.4),7
    for x in [-609,-606,-599,-581,-575.4,-563,-553,-550,-531,-523]:
        yield x,-1110.3+r.uniform(-.68,.68),r.uniform(9.7,15.7),7
    for x in [-637,-632,-625,-616,-605,-595,-585,-579,-562,-555,-544,-535,-521,-512,-503,-494]:
        yield x,-1105.37,r.uniform(11.7,16.8),4 if x%2 else 6
    for x in [-635,-620,-609,-600,-593,-586,-578,-547,-539,-520,-503,-496]:
        if -613<x<-511 and x not in (-547,-578):yield x,-1097.67,r.uniform(10,14),7
    for x,y in [(-609.4,-1190.4),(-621,-1180),(-615,-1177),(-621,-1167),(-606.4,-1160.4),(-621,-1174),(-618,-1161)]:
        yield x,y,r.uniform(10.3,14.4),6
    for x,y,h in [(-594,-1123.23,9.7),(-604.8,-1126.54,10.5),(-588.8,-1123.6,11.7),(-554,-1132.05,12.3),(-578,-1183.14,10.3),(-531,-1173.8,9.3)]:
        yield x,y,h,5
    for x,y in [(-585.6,-1123.8),(-583,-1124.15),(-573,-1125.73),(-565,-1127.1),(-563,-1127.4),(-548,-1133.29),(-539,-1135.58),(-529,-1138.9)]:
        yield x,y,r.uniform(12.3,16.5),4
    for i in range(5):
        yield -575.8,-1196.7-i*2,r.uniform(4.1,6.8),1
    # Above the cafe terrace, in the planter under the west wall of dorm 2.
    yield -561.51,-1079.91,12.9,7
    yield -556.89,-1079.57,11.2,6
