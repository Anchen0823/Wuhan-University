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
extent=(-1800,-1590,1440,2250)
def size(k,n):
 if n in ['自强大道','弘毅大道','樱花大道','求是大道']:return 9.4
 return {'steps':2.6,'footway':2.5,'cycleway':3,'path':2,'trunk':14,'primary':12,'secondary':10,'tertiary':9,'residential':6.7,'pedestrian':5.2,'service':4.4}.get(k,3.8)

