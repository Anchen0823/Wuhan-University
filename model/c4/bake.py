"""Capture Cycles diffuse maps + reflection probe for the WebGL courtyard.
All projection textures are baked off the actual geometry in the saved file. No external photos.
"""
import bpy,sys,math
from pathlib import Path
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
from c4_paths import OUT as root
from stills import S
out=root/'bakes'
out.mkdir(exist_ok=True)
cam=bpy.data.cameras.new('Baking rig')
rig=bpy.data.objects.new(cam.name,cam)
S.collection.objects.link(rig)
S.camera=rig
cam.sensor_fit='HORIZONTAL'
cam.clip_start=.01;cam.clip_end=1600
def aim(pos,unit):
    rig.location=pos
    rig.rotation_euler=Vector(unit).to_track_quat('-Z','Y').to_euler() if unit[2]!=-1 else (0,0,0)
def save(name,w,h,samples):
    print('PROJECTION',name,w,h,samples,flush=True)
    S.render.resolution_x=w;S.render.resolution_y=h;S.render.resolution_percentage=100
    S.render.image_settings.file_format='JPEG'
    S.render.image_settings.quality=96
    S.render.filepath=str(out/(name+'.jpg'))
    S.cycles.samples=samples
    bpy.ops.render.render(write_still=True)

args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if not args or 'probe' in args:
    cam.type='PANO';cam.panorama_type='EQUIRECTANGULAR'
    aim((.3,-19.5,2.245),(1.,0.,0.))
    save('probe',2304,1152,19)
    aim((0.,-19.5,600.),(1.,0.,0.))
    save('sky',1536,768,2)
cam.type='ORTHO'
# Camera visibility excludes obstructions but leaves the full physical scene for GI and shadows.
if not args or 'wall' in args:
    cam.ortho_scale=60.
    for o in S.objects:
        if o.type=='MESH':
            o.visible_camera=(o.name.startswith('宿舍立面') and o.active_material.name.split('.')[0] in ('Stucco','Runoff','Drape','Interior','Reveal','Glazing'))
    for side,sgn in [('north',1),('south',-1)]:
        aim((0,-19.50,11.5),(0,sgn,0))
        save(side,3000,1200,27)
if not args or 'ground' in args:
    for o in S.objects:
        if o.type=='MESH':o.visible_camera=o.name.startswith('国软 C4') and o.active_material.name=='Paving'
    cam.ortho_scale=64.0
    aim((0,-19.5,34.),(0,0,-1))
    floor=bpy.data.materials['Paving'].node_tree
    main=next(n for n in floor.nodes if n.type=='BSDF_PRINCIPLED')
    # Gloss and wetness are evaluated again per pixel in WebGL, from each new viewpoint.
    cover=main.inputs['Coat Weight'].links[0].from_socket
    for sock in ['Coat Weight','Specular IOR Level']:
        for link in list(main.inputs[sock].links):floor.links.remove(link)
        main.inputs[sock].default_value=0.
    save('ground',4096,1536,32)
    target=next(n for n in floor.nodes if n.type=='OUTPUT_MATERIAL')
    emit=floor.nodes.new('ShaderNodeEmission')
    floor.links.new(cover,emit.inputs[0]);floor.links.new(emit.outputs[0],target.inputs['Surface'])
    S.view_settings.view_transform='Raw';S.view_settings.look='None';S.view_settings.exposure=0
    S.cycles.use_denoising=False
    save('film',2048,768,2)
print('BAKING COMPLETE',flush=True)
