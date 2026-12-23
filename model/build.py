"""Run in background with Blender. Rebuilds the editable diorama and web meshes."""
import bpy,sys,json,pickle,os
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi,tan,radians
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'model'))
import layout as L,geom,gate,cherry,axis,details,trees
import guiyuan,technology,zhuyuan,views,finish
import starbridge,starpark,starstreet,star_finish,star_trees
import guoruan,west_road,west_context
from geom import placement,frame
O=ROOT/'output'
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='武汉大学 · 珞珈山'
scene.unit_settings.system='METRIC'
scene['attribution']='Map data © OpenStreetMap contributors (ODbL). Terrain © Mapzen, AWS Terrain Tiles. See README.md.'
scene['scope']='Unofficial exterior study. Massing, grading and planting are approximations.'
def terrain():
    topo=np.load(O/'relief.npz')
    objmesh=bpy.data.meshes.new('珞珈山 · 高程曲面')
    objmesh.from_pydata(topo['v'].tolist(),[],topo['f'].tolist())
    objmesh.update()
    objmesh.polygons.foreach_set('use_smooth',np.ones(len(objmesh.polygons),dtype=bool))
    u=objmesh.uv_layers.new(name='Surface')
    x,y=topo['v'][:,:2].T
    a,b,c,d=L.extent
    uv=np.stack([(x-a)/(c-a),(y-b)/(d-b)],axis=1).astype('f')
    u.data.foreach_set('uv',uv[topo['f'].ravel()].ravel())
    mat=bpy.data.materials.new('Relief')
    mat.use_nodes=True
    nt=mat.node_tree
    im=nt.nodes.new('ShaderNodeTexImage')
    im.image=bpy.data.images.load(str(O/'surface.jpg'))
    im.image.pack()
    im.location=(-600,280)
    p=nt.nodes.get('Principled BSDF')
    p.inputs['Roughness'].default_value=1
    nt.links.new(im.outputs[0],p.inputs['Base Color'])
    objmesh.materials.append(mat)
    ob=bpy.data.objects.new('Relief',objmesh)
    scene.collection.objects.link(ob)
    geom.group('东湖 · 湖面')
    with geom.material('Lake'):geom.box((a+c)/2,(d+b)/2,-.28,c-a,d-b,.72,'69a4b0')
    geom.group('地台 · 岸壁')
    # Close the edges of the cutaway.
    for k,edge in enumerate([a,b,c,d]):
        v=topo['v'][np.isclose(topo['v'][:,k%2],edge)]
        v=v[np.argsort(v[:,1-k%2])]
        if k in [0,3]:v=v[::-1]
        for p,q in zip(v,v[1:]):
            geom.face([(*p[:2],-16),(*q[:2],-16),q,p],'d4c7ad')
    geom.box((a+c)/2,(d+b)/2,-16.7,c-a,d-b,1.44,'ada086')
terrain()
for f,fn in [(L.cherry,cherry.build),(L.admin,axis.build),(L.science,axis.north),(L.gym,axis.gym)]:
    with placement(*f):fn()
with placement(*L.gate):
    gate.plaza();gate.build()
    with frame(0,17):gate.motto()
details.build()
guiyuan.build()
technology.build()
zhuyuan.build()
starbridge.build()
starpark.build()
starstreet.build()
guoruan.build()
west_road.build()
west_context.build()
trees.templates()
star_trees.templates()
(ROOT/'src'/'planting.json').write_text(json.dumps(starpark.craft.crowns,separators=(',',':'))+'\n','utf8')
with open(O/'architecture.dat','rb') as fh:geom.meshes.update(pickle.load(fh))
geom.realize()
del geom.meshes
protos={}
for ob in scene.objects:
    if ob.name.startswith('Grove_'):
        ob.name=ob.name.split(' ')[0]
        protos[ob.name]=ob
print('Loaded',len(scene.objects),'meshes and',len(protos),'prototypes',flush=True)
bpy.ops.export_scene.gltf(filepath=str(O/'campus.glb'),export_format='GLB',export_texcoords=True,
    export_normals=True,export_vertex_color='MATERIAL',export_animations=False,export_cameras=False,
    export_lights=False,export_copyright=scene['attribution'])
# The GLB carries a single mesh per tree type. In Blender the trees share mesh data too.
for ob in protos.values():
    for c in list(ob.users_collection):c.objects.unlink(ob)
cols={}
for i,(x,y,z,h,k,v) in enumerate(json.loads((ROOT/'public'/'groves.json').read_text())):
    n=['香樟与阔叶','松柏','樱花大道','近景行道树','池杉','垂柳','湖畔香樟','冬枝'][k]
    if n not in cols:
        cols[n]=bpy.data.collections.new(n)
        scene.collection.children.link(cols[n])
    ob=bpy.data.objects.new(n+str(i),protos[f'Grove_{k}_{v}'].data)
    ob.location=x,y,z
    ob.rotation_euler[2]=i*2.39996
    ob.scale=(h,h,h)
    cols[n].objects.link(ob)
for ob in protos.values():bpy.data.objects.remove(ob,do_unlink=True)
for c in list(bpy.data.collections):
    if not len(c.objects):bpy.data.collections.remove(c)
def view(name,eye,target,lens):
    cam=bpy.data.cameras.new(name);ob=bpy.data.objects.new(name,cam)
    scene.collection.objects.link(ob)
    ob.location=eye
    ob.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    cam.lens=lens;cam.clip_end=7500;cam.clip_start=.12
    return ob
center=(-172,228,40)
scene.camera=view('樱顶',(-84,-50,164),center,46)
view('九一二操场',(222,303,147),(78,76,30),37)
view('全校鸟瞰',(1211,-3100,2690),(-224,114,0),42)
view('校门',(-718,-492,15.35),(-701,-477,16.1),40)
for code,name,eye,look,fov in views.cameras():
    ob=view(name,eye,look,12/tan(radians(fov/2)))
    ob.data.sensor_fit='VERTICAL'
    ob.data.sensor_height=24
    ob['place']=code
views.export()
sun=bpy.data.lights.new('春日斜阳','SUN')
source=bpy.data.objects.new('日光',sun)
scene.collection.objects.link(source)
source.location=(-335,-213,463)
source.rotation_euler=Vector((.73,.5,-1)).to_track_quat('-Z','Y').to_euler()
sun.color=(1,.93,.8);sun.energy=2.36;sun.angle=.08
scene.world=bpy.data.worlds.new('晴空')
scene.world.color=(.54,.67,.83)
scene.world.use_nodes=True
bg=scene.world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value=(.72,.85,1,1)
bg.inputs['Strength'].default_value=.82
finish.surfaces()
finish.court_markings(scene)
finish.sky(scene.world)
star_finish.install(scene,sun)
scene.view_settings.exposure=.37
scene.render.engine='CYCLES'
scene.cycles.samples=24
scene.cycles.use_denoising=True
scene.render.resolution_x=1920;scene.render.resolution_y=1080
scene.view_settings.view_transform='Khronos PBR Neutral'
bpy.ops.object.select_all(action='DESELECT')
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.clip_end=7000;space.clip_start=.15
            space.overlay.show_overlays=False
            space.shading.color_type='VERTEX'
            space.shading.light='STUDIO'
            space.shading.show_cavity=True
            space.shading.cavity_type='WORLD'
            space.region_3d.view_location=center
            space.region_3d.view_distance=239
            space.region_3d.view_rotation=scene.camera.rotation_euler.to_quaternion()
            space.region_3d.view_perspective='ORTHO'
bpy.context.preferences.filepaths.save_version=0
destination=Path(os.environ.get('WHU_CAMPUS_BLEND',ROOT/'Wuhan-University.blend')).resolve()
destination.parent.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.save_as_mainfile(filepath=str(destination),compress=True)
print('DONE',len(scene.objects),'objects',flush=True)

