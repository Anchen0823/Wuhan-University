"""Validate the campus and west route against the offline client resources."""
from pathlib import Path
import json
from math import dist
from struct import unpack
from collections import Counter
from PIL import Image
from shapely.geometry import LineString, Polygon, Point

root=Path(__file__).resolve().parents[1]
def read(path):return json.loads((root/path).read_text('utf8'))

def glb(path):
    with path.open('rb') as fh:
        sig,version,size,n,chunk=unpack('<4sIII4s',fh.read(20))
        assert (sig,version,size,chunk)==(b'glTF',2,path.stat().st_size,b'JSON'),path
        return json.loads(fh.read(n))

packs=[root/'public/campus.glb',*sorted((root/'public/zones').glob('*.glb'))]
names=[]
for file in packs:
    data=glb(file)
    assert 'EXT_meshopt_compression' in data['extensionsRequired']
    assert all('uri' not in t for t in data.get('images',[]))
    names.extend(o['name'] for o in data['nodes'])
    packaged=root/'output/desktop/site'/file.relative_to(root/'public')
    assert packaged.read_bytes()==file.read_bytes(),file
raw=root/'output/campus.glb'
if raw.exists():
    assert Counter(names)==Counter(o['name'] for o in glb(raw)['nodes'])
assert names.count('Relief')==1
groves=read('public/groves.json')
assert read('output/desktop/site/groves.json')==groves
assert {f'Grove_{k}_{v}' for x,y,z,h,k,v in groves}<=set(names)
route=read('src/west-route.json')
path=LineString([p[:2] for p in route])
for i,p,holes,t in read('model/map.json')['buildings']:
    assert not path.intersects(Polygon(p,holes).buffer(0)),i
for x,y,z,h,k,v in groves:
    if -1000<x<-466 and -1180<y<-1060:assert path.distance(Point(x,y))>1.1,(x,y)
assert all(0<dist(a[:2],b[:2])<2.03 for a,b in zip(route,route[1:]))
def level(x,y):
    return min(route,key=lambda p:dist(p[:2],(x,y)))[2]
profile=[level(x,y) for x,y in [(-986,-1158),(-895,-1089),(-802,-1089),
                                  (-753,-1149),(-742,-1149),(-639,-1101),(-472,-1101)]]
a,b,c,d,e,f,g=profile
assert a>b<c>d>e<f>g,profile
for shot in (root/'renders').glob('*.jpg'):
    with Image.open(shot) as image:
        assert image.size==(1920,1080),shot
        image.verify()
print(len(packs),'packs,',len(names),'nodes,',len(groves),'trees')
print(round(path.length,2),'metres,',len(route),'samples, heights',profile)
