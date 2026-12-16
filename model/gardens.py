"""Intentional tree positions around the three new walks. Coordinates in local metres."""
from random import Random
import layout as L


def avenues():
    r=Random(1958)
    for side in (-1,1):
        for j in range(-10,11):
            if side==1 and abs(j)<=3:continue
            yield L.zhuyuan,side*54.3,j*8.6,r.uniform(12.8,17.5),0
        for i in range(6):
            yield L.zhuyuan,side*(10+i*7.7),94.4,r.uniform(10,14.5),0
            yield L.it_library,side*(12+i*7.9),-25.7,r.uniform(9.2,15),0
        for j in range(3):
            yield L.it_library,side*42,-7-j*6,r.uniform(7,9.6),1 if j==0 else 0
        for j in range(6):
            yield L.computing,side*(29+8.1*j),-16.8,r.uniform(9.3,13),0
        for j in range(5):
            yield L.computing,side*(18+j*12.3),-30.1,r.uniform(7.4,10.1),2 if j in (1,3) else 0
        for j in range(11):
            yield L.zall,side*55,-47+9*j,r.uniform(7.5,13.5),0
        for j in range(4):
            yield L.zall,side*(13+j*8.2),-60,r.uniform(6,9.7),0
    for j in range(9):
        yield L.zall,64.4,48+j*9.2,r.uniform(11.5,14.5),0
    for x in (-1,8.65,55.17):
        yield L.zall,x,119,7.4,0
    for y in (85,101,114):
        yield L.zall,-2.9,y,r.uniform(6,8.2),0
    for y in (-58,-49,-40,24,33,43,52,61):
        yield L.lei,40,y,r.uniform(8.5,12.6),0
    for i in range(9):
        yield L.lei,62+i*7.9,-2.1+i*.53,r.uniform(9.4,12.5),0
    for i in range(6):
        yield L.lei,49+i*10,-23+i*.66,r.uniform(6.6,9.4),0
    for x in (-45,-33,-25,24):
        for y in (-28,-40,-54):
            yield L.zhenhua,x,y,r.uniform(8.5,12),0
    for i in range(9):
        yield L.courts,-10.4,-59+i*14.86,r.uniform(6.87,9.4),0
    for i in (-1,1):
        for j in range(4):
            yield L.dorm18,i*(8+j*7.4),-16.2,r.uniform(7.2,11.3),0
