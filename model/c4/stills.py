"""Produce the final stills directly from the packed Blender project."""
import bpy,sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from c4_paths import OUT as p, device
S=bpy.context.scene
device(S)
S.render.use_persistent_data=True
if __name__=='__main__':
    for ix,name,width,samples in [('01','daylight',2560,64),('10','windows',1920,52),
                                 ('08','shelter',1920,52),('05','courtyard',1920,54),
                                 ('11','east',1920,56)]:
        S.camera=next(c for c in S.objects if c.type=='CAMERA' and c.name[:2]==ix)
        if ix=='11':
            # Softer fill for the shaded south-facing study.
            S.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=1.22
            S.objects['Sun'].data.energy=2.62
            S.objects['Sun'].data.angle=.19
            S.view_settings.exposure=.34
        S.render.resolution_x=width;S.render.resolution_y=width*9//16
        S.render.filepath=str(p/f'{name}.jpg')
        S.cycles.samples=samples
        S.render.image_settings.quality=96
        print('SHOT',ix,name,flush=True)
        bpy.ops.render.render(write_still=True)
