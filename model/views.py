"""One source of local camera coordinates for the Blender file and the browser."""
from pathlib import Path
from math import sin,cos
import json
import layout

def cameras():
    data=json.loads(Path(__file__).with_name('views.json').read_text('utf-8'))
    for landmark in data:
        x,y,z,angle=getattr(layout,landmark['frame'])
        def absolute(a,b,c):
            return (x+cos(angle)*a-sin(angle)*b,y+sin(angle)*a+cos(angle)*b,z+c)
        for key,label in [('overview','全貌'),('walk','地面'),('detail',landmark.get('feature'))]:
            if key not in landmark:continue
            eye,look,fov=landmark[key]
            yield landmark['id'],landmark['name']+' · '+label,absolute(*eye),absolute(*look),fov

def export():
    data=json.loads(Path(__file__).with_name('views.json').read_text('utf-8'))
    frames={v['frame']:getattr(layout,v['frame']) for v in data}
    out=Path(__file__).resolve().parents[1]/'src'/'frames.json'
    out.write_text(json.dumps(frames,indent=2)+'\n','utf-8')

if __name__=='__main__':export()
