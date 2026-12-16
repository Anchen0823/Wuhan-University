"""Shared local frames. East, north, height above lake, heading in radians."""
from math import pi
cherry=(-176,280.6,40,.217)
admin=(89,-33,32,pi+.115)
science=(54,265,29,.115)
gym=(-365,64,31,pi/2+.13)
gate=(-700.815,-477.46,12,-.879)
fields=[(-469,36,22,.16,1), (238,647,8,.11,1),(-411,-1108,13,0,.92),(-1195,1961,11,pi/2,1)]
wings=[(-88.5,277,40,.217),(-244.4,243,40,.08)]
museum=(-231,-118,23,0)
# Measured axes of the newer sites. Both sides of the Guiyuan square
# share one datum. The Lei Jun building's main forecourt faces east.
computing=(-771,84,5.25,.168)
zall=(-782,-78,5.25,.178)
lei=(-794,-338,8.9,-.179)
zhenhua=(-633,-324,8.9,-.096)
zhuyuan=(-411,-1107,13,0)
it_library=(-412.5,-967.6,14.35,-.002)
courts=(-332,-1075,14.86,0)
dorm18=(-522.14,-912.75,16.65,-.0054)
# The paths, deck and shopping street share one local datum.
xinghu=(-577.45,-1147.45,16.,0)
grove=(-612.,-1169.,16.,0)
stonegarden=(-595.,-1116.,16.,0)
lake_road=(-569.,-1101.5,16.,0)
coffee=(-549.,-1094.5,16.,0)
c4=(-998.24,-1139.51,13.2,.0206)
west_road=(-894.,-1120.,12.,0)
liesmars=(-502.17,-1139.97,16.14,0)
lake_blocks={1495976334:21.0,1495976335:21.0,1495928504:3.85}
special_blocks={**lake_blocks,104218601:23.16,104218615:23.16,505746697:48.8,
                104218575:13.44,306407524:16.9}
custom={-19172631,869323037,869323038,-20242739,1337114127,104108001,664756697,1491524638,953298307}
custom.update({1444077815,1444077816,1444077821,*special_blocks})
terraces=[
 (computing,-82,82,-49,125,23),
 (zall,-57,67,-78,140,24),
 (lei,-43,83,-74,80,22),
 (lei,65,156,-28,13,20),
 (zhenhua,-64,25,-66,26,18),
 (zhuyuan,-59,60,-100,96,20),
 (it_library,-51,51,-26,45,15),
 (courts,-12.45,49,-69,71,7),
 (dorm18,-37,37,-15,14,15),
 (xinghu,-64,88,-62,89,15),
]
extent=(-1800,-1590,1440,2250)
def size(k,n):
 if n in ['自强大道','弘毅大道','樱花大道','求是大道']:return 9.4
 return {'steps':2.6,'footway':2.5,'cycleway':3,'path':2,'trunk':14,'primary':12,'secondary':10,'tertiary':9,'residential':6.7,'pedestrian':5.2,'service':4.4}.get(k,3.8)

