"""Render the campus views directly from the saved Blend file.

blender -b Wuhan-University.blend -P model/render.py -- --device OPTIX
"""
from pathlib import Path
import argparse
import sys
import bpy

here=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(here/'model'))
import views

parser=argparse.ArgumentParser()
parser.add_argument('--device',choices=['CPU','OPTIX','CUDA','HIP','METAL'],default='CPU')
parser.add_argument('--proof',action='store_true')
parser.add_argument('--winter',action='store_true',help='Use the alternate snow and evening lighting')
parser.add_argument('shots',nargs='*')
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
scene=bpy.context.scene
if args.winter:
    scene['雪暮']=1.0
    scene.frame_set(1)
assets=list(bpy.data.images)
assert any(i.name=='surface.jpg' and i.packed_file for i in assets)
assert not [i.name for i in assets if i.source=='FILE' and i.filepath and not i.packed_file]
assert not bpy.data.libraries
assert not any(o.type=='FONT' for o in scene.objects)
assert all(bpy.data.collections.get(name) for name in [
    '竹园操场','计算机学院','卓尔体育馆','振华楼','雷军科技楼','信息学部图书馆'])
scenes={}
for code,title,eye,look,fov in views.cameras():
    ob=scene.objects[title]
    assert ob.type=='CAMERA' and ob['place']==code
    assert max(abs(a-b) for a,b in zip(eye,ob.location))<.001
    mode=title.split(' · ')[-1]
    suffix={'全貌':'','地面':'-walk'}.get(mode,'-detail')
    scenes[code+suffix]=ob
print('CHECKED',len(scene.objects),'objects',len(scenes),'cameras for the new walk',flush=True)
print('PACKED',[(i.name,bool(i.packed_file)) for i in assets if i.source=='FILE'],flush=True)
scene.render.engine='CYCLES'
if args.device!='CPU':
    prefs=bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type=args.device
    prefs.get_devices()
    for d in prefs.devices:d.use=(d.type==args.device)
    if not any(d.use for d in prefs.devices):raise RuntimeError('Device unavailable')
    scene.cycles.device='GPU'
else:scene.cycles.device='CPU'
scene.render.resolution_x=1120 if args.proof else 1920
scene.render.resolution_y=630 if args.proof else 1080
scene.render.resolution_percentage=100
scene.cycles.samples=6 if args.proof else 40
scene.cycles.max_bounces=4 if args.proof else 7
scene.cycles.use_denoising=True
scene.render.use_persistent_data=True
scene.render.image_settings.file_format='JPEG'
scene.render.image_settings.quality=91 if args.proof else 96
scene.render.use_stamp=False
out=here/('output/proofs' if args.proof else 'renders')
out.mkdir(parents=True,exist_ok=True)
for shot in args.shots or scenes:
    scene.camera=scenes[shot]
    print('RENDER',shot,scene.camera.name,flush=True)
    scene.render.filepath=str(out/(shot+('-winter' if args.winter else '')+'.jpg'))
    bpy.ops.render.render(write_still=True)
