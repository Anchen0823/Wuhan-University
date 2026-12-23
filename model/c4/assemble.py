import bpy, json,sys,time
from mathutils import Vector, Matrix
from math import radians, sin,cos
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from c4_paths import OUT as here, MODEL as src
sys.path.insert(1,str(src))
import architecture as arch, geom as G, layout as L, modern as M, west_site
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name="Guoruan · Courtyard study"
scene.unit_settings.system='METRIC'
scene['origin']='Wuhan University · C4, local coordinates in metres. Map data © OpenStreetMap contributors (ODbL). Ground © Mapzen Terrain Tiles. Geometry is illustrative.'
scene['notes']='Local daylight concept. Roof and room interiors outside the street sightlines are simplified. No reference photographs included.'
arch.build()
print('STRUCTURE',len(G.meshes),sum(len(v[1]) for v in G.meshes.values()),flush=True)
G.realize()
print('MESHES',len(scene.objects),flush=True)
def camera(name,eye,target,fov):
    camera=bpy.data.cameras.new(name)
    o=bpy.data.objects.new(name,camera);scene.collection.objects.link(o)
    o.location=eye
    o.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    camera.sensor_fit='VERTICAL'
    camera.angle=radians(fov)
    camera.clip_start=.045; camera.clip_end=1200
    camera.dof.focus_distance=(Vector(target)-Vector(eye)).length
    return o
view=next(p for p in json.loads((src/'views.json').read_text('utf8')) if p['id']=='c4')
scene.camera=camera('01 | C4 walk',*view['walk'])
camera('02 | Window study',(25.56,-9.752,9.61),(29.62,-29.47,3.37),62)
camera('03 | South court',(26.63,-16.73,1.89),(12.23,-11.08,3.46),42)
camera('04 | Doorway',(-16.45,-20.24,2.51),(-10.48,-10.27,3.84),43.5)
camera('05 | Between shelters',(-23.78,-19.51,2.12),(-1.5,-20.57,4.748),43)
camera('06 | By the eaves',(17.51,-16.59,1.95),(7.9,-14.76,2.87),41)
camera('07 | Sun through glass',(20.41,-10.286,2.125),(10.23,-17.35,3.23),44)
camera('08 | Bicycle court',(10.875,-18.81,2.28),(24.8,-14.68,3.28),45)
camera('09 | Number 20',(-21.22,-16.753,1.813),(-16.68,-9.51,2.98),44)
camera('10 | Window relief',(6.995,-15.84,5.5),(1.783,-9.74,5.83),32)
camera('11 | East court',(27,-10.64,5.32),(29.43,-29.45,2.52),64)
for ob in scene.objects:
    if ob.type=='MESH' and ob.active_material:
        key=ob.active_material.name
        if key in ('Cycle','Enamel','Pipe','Aluminium','Litter','Drape'):
            # Smooth cylinders and the round section of the rims, not boxes.
            if key in ('Drape','Cycle','Enamel'):
                for poly in ob.data.polygons:
                    if len(poly.vertices)==4 and (key=='Drape' or abs(max(abs(t) for t in poly.normal)-1)>.002): poly.use_smooth=True
        if key in ('Enamel','Aluminium','Metalwork','Pipe','Reveal','Chisel'):
            mod=ob.modifiers.new('Edge catchlights','BEVEL')
            mod.width=.004 if key!='Enamel' else .007
            mod.segments=2;mod.limit_method='ANGLE';mod.angle_limit=.82
            mod.use_clamp_overlap=False
            mod.width=.002 if key=='Enamel' else mod.width
            ob.modifiers.new('Planar normals','WEIGHTED_NORMAL')
bpy.ops.wm.save_as_mainfile(filepath=str(here/'shell.blend'),compress=True)
