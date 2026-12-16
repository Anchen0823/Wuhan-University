"""Condense four OSM Map API responses and an AWS Terrarium tile into local planar data."""
import json
from pathlib import Path
from PIL import Image
import numpy as np
from shapely.geometry import LineString,Polygon,box
from shapely.ops import polygonize,unary_union
R=Path(__file__).resolve().parents[1]
raw=R/'scratch'
D={(e['type'],e['id']):e for f in sorted(raw.glob('map??.json')) for e in json.loads(f.read_text('utf8'))['elements']}
N={i:((e['lon']-114.36)*95960,(e['lat']-30.54)*110860) for (t,i),e in D.items() if t=='node'}
W={i:([N[n] for n in e['nodes'] if n in N],e.get('tags',{})) for (t,i),e in D.items() if t=='way'}
def clean(p):return [[round(x,2),round(y,2)] for x,y in p]
def members(i,role):return [m['ref'] for m in D['relation',i]['members'] if m['role']==role and m['ref'] in W]
def rings(i,role='outer'):
 return list(polygonize([LineString(W[j][0]) for j in members(i,role) if len(W[j][0])>1]))
zones={i:[clean(p.exterior.coords) for p in rings(i)] for i in [20349098,20349097,7728026,20406341]}
campus=unary_union([Polygon(p) for a in zones.values() for p in a])
near=campus.buffer(105)
nearwide=campus.buffer(230)
lake=clean(sum((W[i][0][:-1] for i in [1486876576,1485843334]),[])+[W[1485843334][0][-1],(2100,-380),(2100,2300),(410,2300)])
buildings=[];roads=[];areas=[]
def add(id,p,holes,t):
 if len(p)<4:return
 g=Polygon(p).buffer(0)
 if g.is_empty or g.area<13 or not near.intersects(g.centroid):return
 keep='building building:levels height name roof:colour roof:shape historic'.split()
 buildings.append([id,clean(p[:-1]),[clean(h[:-1]) for h in holes],{k:v for k,v in t.items() if k in keep}])
for (t,i),e in sorted(D.items()):
 if t!='relation' or not e.get('tags',{}).get('building'):continue
 for geom in rings(i):
  add(-i,geom.exterior.coords[:],[h.exterior.coords[:] for h in rings(i,'inner') if geom.contains(h.centroid)],e['tags'])
for i,(p,t) in sorted(W.items()):
 if len(p)<2 or not t:continue
 if 'building' in t and p[0]==p[-1]:add(i,p,[],t)
 if not any(k in t for k in ('highway','water','leisure','landuse','place','natural','amenity')):continue
 line=LineString(p)
 if not nearwide.intersects(line):continue
 if 'highway' in t and t.get('area')!='yes' and t['highway'] not in ('corridor','construction','proposed','elevator') and t.get('tunnel')!='yes':
  roads.append([i,t['highway'],t.get('name',''),clean(p)])
 elif p[0]==p[-1]:
  kind=t.get('leisure') or t.get('landuse') or t.get('natural') or t.get('place') or t.get('highway') or t.get('amenity')
  if kind in ('grass','forest','garden','wood','water','park','sports_centre','pitch','square','pedestrian','parking','playground','running_track','swimming_pool','scrub','sand','meadow','track'):
   areas.append([i,kind,t.get('sport',''),clean(p)])
dem=np.array(Image.open(raw/'dem13')).astype(float)
dem=dem[:,:,0]*256+dem[:,:,1]+dem[:,:,2]/256-32768
data=dict(origin=[114.36,30.54],zones=zones,lake=lake,buildings=buildings,roads=roads,areas=areas,elevation=dem[:252,:178].round(1).tolist())
(R/'model'/'map.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),'utf8')
print(len(buildings),len(roads),len(areas))
