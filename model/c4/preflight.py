from pathlib import Path
import bpy, json
from mathutils import Vector
S=bpy.context.scene
p=Path(__file__).resolve().parent
view=next(x for x in json.loads((p.parents[1]/'model/views.json').read_text('utf8')) if x['id']=='c4')['walk']
assert S.camera.name.startswith("01 |") and S.render.engine=='CYCLES'
pos=Vector(view[0]);direction=(Vector(view[1])-pos).normalized()
assert (S.camera.location-pos).length<.0001
assert (S.camera.rotation_euler.to_matrix() @ Vector((0,0,-1))).dot(direction)>.99999
assert abs(S.camera.data.angle-view[2]*3.14159265/180)<.0001
assert not [i.name for i in bpy.data.images if i.source=='FILE' and i.filepath and not i.packed_file]
assert not bpy.data.libraries and not any(o.type=='FONT' for o in S.objects)
print('CAMERA',S.camera.name,list(S.camera.location),S.camera.data.lens,S.render.resolution_x,S.render.resolution_y,S.cycles.samples)
print('PACKED',len([i for i in bpy.data.images if i.packed_file]),'IMAGES',len(bpy.data.images),'MATERIALS',len(bpy.data.materials),'CAMERAS',len(bpy.data.cameras))
print('MESHES',len(bpy.data.meshes),'TRIANGLES',sum(len(m.loop_triangles) for m in bpy.data.meshes),'INC INSTANCES',sum(len(o.data.loop_triangles) for o in S.objects if o.type=='MESH'))
assert len([i for i in bpy.data.images if i.packed_file]) == 12
assert len(bpy.data.cameras) == 10
print('CHECK OK')
