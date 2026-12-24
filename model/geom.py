"""Small, metre-based mesh builder. Local x east, local y north, z up."""
from contextlib import contextmanager
from math import atan2, pi, sqrt, cos, sin, hypot, tau
from collections import defaultdict
from functools import lru_cache

meshes = defaultdict(lambda: ([], [], []))
coordinates = {}
xf = (0., 0., 1., 0.)
current = 'Ground'
kind = 'Paint'
labels = []
zshift=0

@contextmanager
def placement(x,y,z,angle=0):
    global zshift
    old=zshift
    zshift+=z
    try:
        with frame(x,y,angle): yield
    finally:
        zshift=old


def group(name):
    global current
    current = name

@contextmanager
def material(name):
    global kind
    old = kind
    kind = name
    try:
        yield
    finally:
        kind = old

def world(x, y, z=0):
    a,b,c,s = xf
    return (a+x*c-y*s,b+x*s+y*c,z+zshift)

@contextmanager
def frame(x,y,angle=0):
    global xf
    old = xf
    a,b,_ = world(x,y)
    t = atan2(xf[3],xf[2])+angle
    xf = a,b,cos(t),sin(t)
    try:
        yield
    finally:
        xf = old

def shape(points,faces,color,*,uv=None):
    verts, polys, colors = meshes[current,kind]
    n = len(verts)
    if uv is not None:
        assert len(points)==len(uv)
        coords=coordinates.setdefault((current,kind),[])
        coords.extend([(0.,1.)]*(n-len(coords)))
        coords.extend(uv)
    verts.extend(world(*p) for p in points)
    polys.extend(tuple(i+n for i in face) for face in faces)
    colors.extend([color]*len(faces) if isinstance(color,str) else color)

def sheet(points,faces,color):
    # Blender's mesh validator removes duplicate loops sharing vertex IDs,
    # even with opposite winding. Keep independent normals on the two skins.
    shape(points,faces,color)
    shape(points,[f[::-1] for f in faces],color)

def face(points,color):
    shape(points,[range(len(points))],color)

def ccw(p):
    return p if sum(a*d-b*c for (a,b),(c,d) in zip(p,p[1:]+p[:1]))>=0 else p[::-1]

def poly(points,z,color):
    p = list(points)
    if p[-1]==p[0]: p.pop()
    face([(x,y,z) for x,y in ccw(p)],color)

def prism(points,z0,z1,color,top=None):
    p = list(points)
    if p[-1]==p[0]: p.pop()
    p = ccw(p)
    n = len(p)
    f = [list(reversed(range(n))),list(range(n,n+n))]
    f += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    shape([(x,y,z) for z in [z0,z1] for x,y in p],f,[color,top or color]+[color]*n)

FACES = [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(x,y,z,w,d,h,color,angle=0):
    u,v,t=w/2,d/2,h/2
    c,s=cos(angle),sin(angle)
    pts=[(x+i*c-j*s,y+i*s+j*c,k) for k in [z-t,z+t] for i,j in [(-u,-v),(u,-v),(u,v),(-u,v)]]
    shape(pts,FACES,color)

def ring(x,y,r,n=32,ry=None,off=0):
    return [(x+cos(off+tau*i/n)*r,y+sin(off+tau*i/n)*(ry or r)) for i in range(n)]

def cyl(x,y,z,r,h,color,n=16):
    prism(ring(x,y,r,n),z-h/2,z+h/2,color)

def beam(a,b,width,color):
    x,y,z=a
    dx,dy,dz=(b[i]-a[i] for i in range(3))
    l=hypot(dx,dy)
    if l<1e-6:
        if abs(dz)>1e-6: box(x,y,z+dz/2,width,width,abs(dz),color)
        return
    t=width/2
    L=hypot(l,dz)
    u=(-dy/l*t,dx/l*t,0)
    v=(-dz/L*dx/l*t,-dz/L*dy/l*t,l/L*t)
    shape([tuple(q[k]+i*u[k]+j*v[k] for k in range(3)) for q in [a,b] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],FACES,color)

def line(points,z,width,color,closed=False):
    p=list(points)
    if closed and p[0]!=p[-1]: p.append(p[0])
    sides=[]
    for (a,b),(x,y) in zip(p,p[1:]):
        h=hypot(x-a,y-b) or 1
        sides.append(((b-y)/h,(x-a)/h))
    if not sides: return
    verts=[]
    for i,(x,y) in enumerate(p):
        ax,ay=sides[i-1 if i or closed else 0]
        bx,by=sides[i if i<len(sides) else (0 if closed else -1)]
        k=width*.5/max(.32,1+ax*bx+ay*by)
        verts.extend((x+j*(ax+bx)*k,y+j*(ay+by)*k,z) for j in [-1,1])
    shape(verts,[(i,i+2,i+3,i+1) for i in range(0,len(verts)-2,2)],color)

def letter(body,x,y,z,size,color,angle=0):
    labels.append((current,body,world(x,y,z),size,color,angle+atan2(xf[3],xf[2])))

@lru_cache(None)
def rgb(c):
    def lin(v):
        v=v/255
        return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
    return tuple(lin(i) for i in bytes.fromhex(c.lstrip('#')))+(1.,)

def realize():
    import bpy, os, numpy as np
    mats={}
    cols={}
    def link(obj,name):
        folder=name.split(' · ')[0]
        if folder not in cols:
            col=bpy.data.collections.new(folder)
            bpy.context.scene.collection.children.link(col)
            cols[folder]=col
        cols[folder].objects.link(obj)
    for (name,slot),(pts,faces,clrs) in meshes.items():
        if slot not in mats:
            mat=bpy.data.materials.new(slot)
            mat.use_nodes=True
            nt=mat.node_tree
            attr=nt.nodes.new('ShaderNodeVertexColor')
            attr.layer_name='Pigment'
            attr.location=(-520,280)
            bsdf=nt.nodes.get('Principled BSDF')
            nt.links.new(attr.outputs[0],bsdf.inputs['Base Color'])
            bsdf.inputs['Roughness'].default_value={
                'Glass':.38,'Glazing':.235,'Metalwork':.43,'Cladding':.62,
                'Granite':.7,'Fabric':.78,'Track':.9,'Foliage':.94,
            }.get(slot,.84)
            if slot in ('Glazing','Metalwork'):
                bsdf.inputs['Metallic'].default_value=.19 if slot=='Glazing' else .36
            mat.use_backface_culling=True
            mats[slot]=mat
        mesh=bpy.data.meshes.new(name+' / '+slot)
        mesh.from_pydata(pts,[],faces)
        mesh.update()
        coords=coordinates.get((name,slot))
        if coords:
            assert len(coords)<=len(pts)
            layer=mesh.uv_layers.new(name='Street')
            index=np.empty(len(mesh.loops),dtype=np.int32)
            mesh.loops.foreach_get('vertex_index',index)
            coords.extend([(0.,1.)]*(len(pts)-len(coords)))
            layer.data.foreach_set('uv',np.array(coords,dtype='f')[index].ravel())
        if name.startswith('竹园操场') and slot=='Fabric':
            # The tension membrane is continuous between eave and head ring.
            mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
        if slot=='SnowCap' and name.startswith(('星湖路','西区步道','西区街景')):
            mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
        attr=mesh.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='CORNER')
        values=np.array([rgb(c) for c in clrs],dtype='f').repeat([len(f) for f in faces],axis=0)
        attr.data.foreach_set('color',values.ravel())
        mesh.color_attributes.active_color=attr
        mesh.materials.append(mats[slot])
        obj=bpy.data.objects.new(mesh.name,mesh)
        link(obj,name)
    # Convert the sign to editable outlines without embedding a font file.
    fontpath=os.environ.get('CAMPUS_FONT',r'C:\Windows\Fonts\simkai.ttf')
    if labels:
        font=bpy.data.fonts.load(fontpath)
    for name,body,pos,size,color,angle in labels:
        curve=bpy.data.curves.new(body,'FONT')
        curve.body=body
        curve.font=font
        curve.size=size
        curve.align_x='CENTER'
        curve.align_y='CENTER'
        curve.extrude=.022
        if name.split(' · ')[0] in ('计算机学院','卓尔体育馆','雷军科技楼','振华楼','信息学部图书馆','竹园操场'):
            curve.offset=min(.018,.009*size)
        curve.resolution_u=4
        obj=bpy.data.objects.new(body,curve)
        link(obj,name)
        obj.location=pos
        obj.rotation_euler=(pi/2,0,angle)
        mat=bpy.data.materials.get('Lettering_'+color)
        if not mat:
            mat=bpy.data.materials.new('Lettering_'+color)
            mat.use_nodes=True
            mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=rgb(color)
            mat.diffuse_color=rgb(color)
        obj.data.materials.append(mat)
        obj.select_set(True)
    if labels:
        bpy.context.view_layer.objects.active=obj
        bpy.ops.object.convert(target='MESH')
        for o in bpy.context.selected_objects:
            col=o.data.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='CORNER')
            col.data.foreach_set('color', np.tile(np.array(o.data.materials[0].diffuse_color,dtype='f'),len(col.data)))
            o.data.color_attributes.active_color=col
        bpy.data.fonts.remove(font, do_unlink=True)
        bpy.ops.object.select_all(action='DESELECT')
