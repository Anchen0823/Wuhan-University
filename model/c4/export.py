"""Export a small binary mesh stream and per-vertex sun / ambient visibility from Blender.
Reuses the trees as instances; each material is index-compressed separately.
"""
import bpy, sys, json, struct, gzip, time, math
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import numpy as np
S=bpy.context.scene
sys.path.insert(0, str(Path(__file__).resolve().parent))
from c4_paths import MODEL, OUT as root
sys.path.insert(1,str(MODEL))
from west_site import local_z
out=root/'bakes';out.mkdir(exist_ok=True,parents=True)
rng=np.random.default_rng(7145)
t0=time.time()
nodes=[];occluders=[];faces=[];idx=0
def arr(src,key,width,dtype):
    out=np.empty((len(src),width),dtype=dtype)
    src.foreach_get(key,out.ravel())
    return out
def affine(m,v):
    a=np.asarray(m,dtype='f')
    return v@a[:3,:3].T+a[:3,3]
for mesh in bpy.data.meshes:
    obs=[o for o in S.objects if o.type=='MESH' and o.data==mesh]
    if not obs:continue
    name=mesh.name
    mat=mesh.materials[0].name.split('.')[0]
    if mat=='Runoff':continue
    if mat.startswith('Lettering'):mat='Type'
    if mat=='Paving' and name.startswith('国软 C4'):mat='Ground'
    if mat=='Stucco':mat='North' if '20舍' in name else 'South'
    if mat=='Drape':mat='DrapeN' if '20舍' in name else 'DrapeS'
    v=arr(mesh.vertices,'co',3,'f')
    f=arr(mesh.loop_triangles,'vertices',3,'i')
    colors=arr(mesh.color_attributes['Pigment'].data,'color_srgb',4,'f')
    c=np.zeros((len(v),3),'u1')
    c[arr(mesh.loops,'vertex_index',1,'i').ravel()]=np.clip(colors[:,:3]*255+.5,0,255).astype('u1')
    inst=len(obs)>1
    if not inst:v=affine(obs[0].matrix_world,v)
    # Offline templates are very dense. Keep crossed, actual leaf polygons in the web mesh.
    if mat=='Leaves' and inst:
        keep=rng.choice(len(v)//5,len(v)//5//9,replace=False);keep.sort()
        v=v.reshape(-1,5,3)[keep]
        centers=np.mean(v,axis=1,keepdims=True)
        v=(centers+(v-centers)*2.44).reshape(-1,3)
        c=c.reshape(-1,5,3)[keep].reshape(-1,3)
        f=(np.arange(len(keep))[:,None,None]*5+np.array([[0,1,3],[0,3,4]])).reshape(-1,3).astype('i')
    if mat=='Leaves' and not inst and len(v)>50000:
        # Subsample the out-of-court bushes in contiguous chunks, preserving their topology.
        keep=((f.min(axis=1)//5)%14==0)
        f=f[keep]
        use,remap=np.unique(f,return_inverse=True)
        f=remap.reshape(-1,3).astype('i')
        v=v[use];c=c[use]
    # Far parallel blocks are heavily occluded at an eye-level viewing height.
    if name.startswith("西侧") and mat!='Back Plaster':
        p=v[f].mean(axis=1)
        vis=(p[:,0]>-79)&(p[:,1]<19)&(p[:,1]>-69)
        f=f[vis]
        use,remap=np.unique(f,return_inverse=True)
        v=v[use];c=c[use];f=remap.reshape(-1,3).astype('i')
    if len(f)==0:continue
    tf=[np.array(o.matrix_world,dtype='f')[:3,:].flatten().tolist() for o in obs] if inst else []
    nodes.append((name,mat,v,c,f,tf))
    if not inst and mat not in ('Showcase','Pane','Ground','Meadow','Bitumen','Litter','Paving','Leaves','Type'):
        occluders.append(v);faces.append(f+idx);idx+=len(v)
print('BVH',idx,sum(len(x) for x in faces),flush=True)
tree=BVHTree.FromPolygons(np.vstack(occluders).tolist(),np.vstack(faces).tolist(),all_triangles=True)
sun=(S.objects['Sun'].rotation_euler.to_matrix() @ Vector((0,0,1))).normalized()
dirs=[Vector((math.cos(a)*r,math.sin(a)*r,h)).normalized() for a,r,h in [(0,1,.58),(1.63,1,.78),(3.05,1,.57),(4.81,1,.74),(.4,.085,1)]]
def mask(v,mat):
    # Visibility for small elements makes bike frames and sills sit in their actual shadow.
    mask=np.full((len(v),2),255,'u1')
    if mat in ('Leaves','Bark','North','South','Ground','Litter','Meadow','DrapeN','DrapeS','Pane','Showcase','Interior','Type'):return mask
    for j,pos in enumerate(v.tolist()):
        p=Vector(pos)
        if tree.ray_cast(p+sun*.006,sun,105.)[0] is not None:mask[j,0]=0
        k=0
        for d in dirs:
            if tree.ray_cast(p+d*.008,d,2.86)[0] is not None:k+=1
        mask[j,1]=255-k*36
    return mask
def append(b):
    data.extend(b)
    while len(data)%4:data.append(0)
data=bytearray();parts=[]
for name,mat,v,c,f,tf in nodes:
    mn=v.min(axis=0);sz=np.maximum(v.max(axis=0)-mn,1e-5)
    q=np.round((v-mn)/sz*65535.).astype('<u2')
    dq=np.diff(q,axis=0,prepend=np.zeros((1,3),dtype='<u2')).astype('<u2')
    # Delta indices are small because connected surfaces use consecutive vertices.
    df=np.diff(f.ravel(),prepend=0)
    bits=2 if abs(df).max()<32767 else 4
    # Only the courtyard replaces the base campus. Temporary backdrop meshes
    # are hidden as soon as the surrounding campus comes into view.
    core = (mat=='Type' or name.startswith(('宿舍立面','国软 C4','墙脚'))
            or (name.startswith('院落') and mat not in ('Meadow','Bitumen','Chisel')))
    key=dict(core=core,m=mat,n=len(v),k=f.size,a=mn.tolist(),b=sz.tolist(),i=tf,s=bits,off=len(data))
    append(dq.T.copy().tobytes())
    append(c.T.copy().tobytes())
    append(mask(v,mat).T.copy().tobytes())
    append(df.astype('<i'+str(bits)).tobytes())
    parts.append(key)
    if len(v)>36000:print('CACHED',mat,len(v),len(f),round(time.time()-t0,2),flush=True)
# Terrain height at metre intervals for the constrained walk controller.
grade=[[round(local_z(x,y),5) for x in range(-30,31)] for y in range(-30,-9)]
camera={}
for o in S.objects:
    if o.type=='CAMERA':
        f=o.rotation_euler.to_matrix()@Vector((0,0,-1))
        camera[o.name[:2]]=[*o.location,math.atan2(f.y,f.x),math.asin(f.z),o.data.angle]
meta=json.dumps(dict(parts=parts,grade=grade,camera=camera,sun=list(sun)),separators=(',',':')).encode()
header=struct.pack('<I',len(meta))+meta
package=header+bytes((-len(header))%4)+data
gz=gzip.compress(package,compresslevel=7,mtime=0)
(out/'courtyard.gz').write_bytes(gz)
print('MESH STREAM',len(parts),sum(p['n'] for p in parts),sum(p['k']*max(1,len(p['i'])) for p in parts)//3,'tris',len(package),'to',len(gz),'bytes',round(time.time()-t0,1),'seconds')
