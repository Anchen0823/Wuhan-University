"""Material and lighting in the local courtyard. All image maps are packed."""
import bpy, math,sys,os,time
from pathlib import Path
import numpy as np
from mathutils import Vector
from math import sin,cos,pi,tau,radians
sys.path.insert(0, str(Path(__file__).resolve().parent))
from c4_paths import OUT as here, MODEL, ASSETS, device
sys.path.insert(1,str(MODEL))
(here/'proofs').mkdir(exist_ok=True)
from geom import rgb
S=bpy.context.scene
def picture(name):
    im=bpy.data.images.get(name)
    if im is None:
        im=bpy.data.images.load(str(ASSETS/name),check_existing=True)
        if ('_Displacement' in name or '_Rough' in name):im.colorspace_settings.name='Non-Color'
        im.pack()
    return im
class Net:
    def __init__(self,mat):
        mat.use_nodes=True
        self.t=mat.node_tree
        self.t.nodes.clear()
        self.out=self.n('OutputMaterial')
        self.b=self.n('BsdfPrincipled')
        self.col=self.n('VertexColor',layer_name='Pigment').outputs['Color']
        self.put(self.b,{'Base Color':self.col,'Roughness':.72})
        self.pos=self.n('NewGeometry').outputs['Position']
        self.put(self.out,{0:self.b.outputs[0]})
    def n(self,kind,ins=None,**kw):
        ob=self.t.nodes.new('ShaderNode'+kind)
        for k,v in kw.items():setattr(ob,k,v)
        if ins:self.put(ob,ins)
        return ob
    def put(self,n,items):
        for key,x in items.items():
            if isinstance(x,bpy.types.NodeSocket):self.t.links.new(x,n.inputs[key])
            elif isinstance(x,(float,int)) and n.inputs[key].type=='RGBA':n.inputs[key].default_value=(x,x,x,1.)
            else:n.inputs[key].default_value=rgb(x) if isinstance(x,str) else x
    def math(self,op,a,b):
        return self.n('Math',{0:a,1:b},operation=op).outputs[0]
    def add(self,a,b):return self.math('ADD',a,b)
    def mul(self,a,b):return self.math('MULTIPLY',a,b)
    def sub(self,a,b):return self.math('SUBTRACT',a,b)
    def vec(self,a,s):return self.n('VectorMath',{0:a,1:s},operation='MULTIPLY').outputs[0]
    def mix(self,a,b,f=1.,op='MIX'):return self.n('MixRGB',{0:f,1:a,2:b},blend_type=op).outputs[0]
    def tint(self,a,b,f=1.):return self.mix(a,b,f,'MULTIPLY')
    def remap(self,a,start,end,lo=0,hi=1):
        return self.n('MapRange',{0:a,1:start,2:end,3:lo,4:hi},clamp=True).outputs[0]
    def noise(self,scale,detail=4.,rough=.64,p=None):
        return self.n('TexNoise',{'Vector':p if p is not None else self.pos,'Scale':scale,'Detail':detail,'Roughness':rough}).outputs['Fac']
    def tex(self,file,ratio,p=None,box=False):
        p=self.vec(self.pos if p is None else p,(ratio,ratio,ratio))
        return self.n('TexImage',{0:p},image=picture(file),projection='BOX' if box else 'FLAT',projection_blend=.17).outputs['Color']
    def bump(self,data,strength,dist,norm=None):
        n=self.n('Bump',{'Height':data,'Strength':strength,'Distance':dist})
        if norm is not None:self.put(n,{'Normal':norm})
        return n.outputs[0]
    def sort(self):
        levels={}
        def place(n,d):
            if n in levels and levels[n]>=d:return
            levels[n]=d
            for inp in n.inputs:
                for l in inp.links:place(l.from_node,d+1)
        place(self.out,0)
        pos={}
        for n,k in levels.items():
            n.location=(800-365*k,pos.get(k,360))
            pos[k]=n.location.y- (715 if n.type=='BSDF_PRINCIPLED' else 421 if n.type in ('TEX_IMAGE','TEX_NOISE') else 295)
        for n in list(self.t.nodes):
            if n not in levels:self.t.nodes.remove(n)

def cladding(g):
    # Soot at the base, local rain traces under the drainage line, and fine paint grains.
    z=g.n('SeparateXYZ',{0:g.pos}).outputs[2]
    lift=g.noise(1.1,5,.64,g.vec(g.pos,(1,1,.098)))
    lines=g.noise(9.5,4.1,.67,g.vec(g.pos,(1,1,.095)))
    grime=g.mul(g.remap(z,.1,1.77,1,0),g.remap(lift,.28,.75,.16,.81))
    grain=g.tex('painted_plaster_wall_Diffuse_1k.jpg',.27,box=True)
    v=g.remap(g.add(g.mul(lines,.42),g.mul(lift,.58)),.33,.686,.71,1.038)
    pigment=g.tint(g.col,g.remap(grain,.176,.543,.721,1.129))
    pigment=g.tint(pigment,v)
    pigment=g.mix(pigment,'6a6656',grime)
    n=g.bump(g.tex('painted_plaster_wall_Displacement_1k.jpg',.28,box=True),.43,.008)
    g.put(g.b,{'Base Color':pigment,'Roughness':g.remap(grain,.18,.65,.63,.89),'Normal':n,'Specular IOR Level':.33})
def court(g,wet):
    # Blend two captured surfaces at different metric frequencies, on a continuous
    # world projection. The puddle layer has its own normals and Fresnel response.
    a=g.tex('concrete_floor_worn_001_Diffuse_2k.jpg',.132)
    b=g.tex('concrete_floor_worn_02_Diffuse_2k.jpg',.248)
    c=g.tex('concrete_floor_03_Diffuse_1k.jpg',.61)
    da=g.tex('concrete_floor_worn_001_Displacement_2k.jpg',.132)
    db=g.tex('concrete_floor_worn_02_Displacement_2k.jpg',.248)
    dc=g.tex('concrete_floor_03_Displacement_1k.jpg',.61)
    rough=g.tex('concrete_floor_worn_001_Rough_1k.jpg',.132)
    mask=g.noise(.284,5.4,.67)
    m=g.remap(mask,.352,.647,.12,.88)
    old=g.mix(g.tint(a,1.842),g.tint(b,.724),m)
    chip=g.mix(old,c,.284)
    patch=g.remap(g.noise(.61,6,.74),.31,.657,.43,1.39)
    pigment=g.mix(g.tint(chip,patch),g.col,.147)
    # Thin film, damp but no mirror under cover or high on the slope.
    p=g.vec(g.pos,(.57,1.33,.448))
    depress=g.add(g.mul(g.noise(.29,6,.653,p),.79),g.mul(g.noise(1.52,4,.72),.21))
    film=g.remap(depress,.479,.6,0,wet)
    pool=g.remap(depress,.551,.578,0,wet)
    dryrough=g.remap(rough,.28,.86,.44,.92)
    cal=g.add(.42,g.mul(dryrough,.458))
    finalr=g.add(g.mul(cal,g.sub(1,g.mul(film,.938))),.052)
    n=g.bump(g.mix(da,db,m),.63,.066)
    n=g.bump(dc,.47,.007,n)
    micro=g.bump(g.noise(28,2.35),g.add(.01,g.mul(g.sub(1,film),.18)),.0028)
    norm=g.mix(n,micro,g.mul(pool,.982))
    g.put(g.b,{'Base Color':g.tint(pigment,g.sub(1,g.mul(film,.49))),'Roughness':finalr,'Normal':norm,'Specular IOR Level':.33,'Coat Weight':g.mul(.88,film),'Coat Roughness':g.sub(.38,g.mul(.319,film)),'Coat Normal':norm,'Coat IOR':1.338})
def screen(g,roof=False):
    dust=g.noise(1.8 if roof else .5,6,.64)
    haze=g.remap(dust,.32,.63,.025,.155 if roof else .069)
    n=g.bump(g.noise(3.8,2,.4),.108,.014)
    g.put(g.b,{'Base Color':'cedbdc' if roof else 'e9f1f5','Roughness':haze,'Metallic':1.,'Normal':n})
    fr=g.n('Fresnel',{0:1.48,'Normal':n}).outputs[0]
    fac=g.add(.103 if roof else .124,g.mul(fr,.768))
    trans=g.n('BsdfTransparent',{0:'e3f1ee' if roof else 'dde7e9'})
    mixed=g.n('MixShader',{0:fac,1:trans.outputs[0],2:g.b.outputs[0]})
    if roof:
        dusted=g.n('BsdfDiffuse',{0:'74847e','Roughness':.85})
        mixed=g.n('MixShader',{0:g.remap(dust,.28,.72,.021,.142),1:mixed.outputs[0],2:dusted.outputs[0]})
    g.put(g.out,{0:mixed.outputs[0]})
def stain(g):
    for o in S.objects:
        if o.type!='MESH' or not o.active_material or o.active_material.name!='Runoff':continue
        mesh=o.data;uv=mesh.uv_layers.new(name='Fade')
        for q in mesh.polygons:
            for idx,co in zip(q.loop_indices,((0,0),(1,0),(1,1),(0,1))):uv.data[idx].uv=co
    coords=g.n('TexCoord').outputs['UV']
    xy=g.n('SeparateXYZ',{0:coords}).outputs
    half=g.sub(1.,g.math('ABSOLUTE',g.sub(g.mul(xy[0],2.),1.),0.))
    grain=g.remap(g.noise(2.,4.,.68,g.vec(coords,(1.76,.337,.2))),.27,.681,.08,.69)
    weight=g.mul(g.mul(half,xy[1]),grain)
    blank=g.n('BsdfTransparent')
    sh=g.n('MixShader',{0:weight,1:blank.outputs[0],2:g.b.outputs[0]})
    g.put(g.out,{0:sh.outputs[0]})

def setup(wet=1.):
    for m in list(bpy.data.materials):
        key=m.name.split(".")[0]
        if key.startswith('Lettering') or m.users==0:continue
        g=Net(m)
        if key=='Paving':court(g,wet)
        elif key=='Stucco':cladding(g)
        elif key in ('Pane','Showcase'):screen(g,key=='Showcase')
        elif key=='Runoff':stain(g)
        elif key in ('Aluminium','Pipe','Enamel','Cycle','Metalwork'):
            scale={'Cycle':.36,'Metalwork':.52,'Enamel':.12,'Pipe':.25,'Aluminium':.45}[key]
            val=g.remap(g.noise(5.8,5,.64),.21,.77,.72,1.075)
            g.put(g.b,{'Base Color':g.tint(g.col,val),'Roughness':g.remap(g.noise(24.6),.1,.84,.26,.62),'Metallic':scale,'Coat Weight':.13,'Coat Roughness':.29})
        elif key=='Bitumen':
            c=g.tex('asphalt_02_Diffuse_1k.jpg',.36)
            g.put(g.b,{'Base Color':g.mix(c,g.col,.17),'Normal':g.bump(g.tex('asphalt_02_Displacement_1k.jpg',.36),.52,.029),'Roughness':g.remap(g.noise(.58),.28,.77,.22,.704)})
        elif key in ('Glass','Glazing'):
            g.put(g.b,{'Base Color':g.tint(g.col,.62),'Metallic':.41,'Roughness':.111,'Coat Weight':.85,'Coat Roughness':.047})
        elif key=='Drape':
            g.put(g.b,{'Sheen Weight':.25,'Roughness':.77,'Base Color':g.tint(g.col,.66),'Emission Color':g.col,'Emission Strength':.174})
        elif key=='Interior':
            g.put(g.b,{'Roughness':.87,'Base Color':g.tint(g.col,.465),'Emission Color':g.col,'Emission Strength':.068})
        elif key=='Bark':
            ridges=g.noise(23.,5,.786,g.vec(g.pos,(1.,1.,.225)))
            g.put(g.b,{'Normal':g.bump(ridges,.51,.018),'Base Color':g.tint(g.col,g.remap(ridges,.286,.78,.33,1.3))})
        elif key=='Leaves':
            g.put(g.b,{'Roughness':.49,'Specular IOR Level':.32})
            trans=g.n('BsdfTranslucent',{0:g.tint(g.col,1.34)})
            g.put(g.out,{0:g.n('MixShader',{0:.34,1:g.b.outputs[0],2:trans.outputs[0]}).outputs[0]})
        g.sort()
    cam=S.objects['02 | Window study']
    cam.location=(24.32,-10.516,9.75)
    cam.rotation_euler=(Vector((29.4,-29.46,3.193))-cam.location).to_track_quat('-Z','Y').to_euler()
    S.objects['02 | Window study'].location=(26.68,-10.6,9.83)
    S.objects['02 | Window study'].rotation_euler=(Vector((29.6,-29.46,2.45))-S.objects['02 | Window study'].location).to_track_quat('-Z','Y').to_euler()
    S.world=bpy.data.worlds.new('Hubei · Sky study')
    S.world.use_nodes=True
    nt=S.world.node_tree
    bg=nt.nodes.get('Background')
    env=nt.nodes.new('ShaderNodeTexEnvironment')
    env.image=picture('kloofendal_48d_partly_cloudy_puresky_hdri_2k.hdr')
    env.location=(-580,18)
    nt.links.new(env.outputs['Color'],bg.inputs[0])
    bg.inputs['Strength'].default_value=.81
    sky=nt.nodes.new('ShaderNodeMixRGB')
    sky.inputs[0].default_value=.14;sky.inputs[2].default_value=(.66,.736,.863,1)
    sky.location=(-250,0);env.location=(-700,0);bg.location=(25,0);nt.nodes.get('World Output').location=(273,0)
    nt.links.new(env.outputs[0],sky.inputs[1]);nt.links.new(sky.outputs[0],bg.inputs[0])
    b=bpy.data.lights.new('Warm afternoon','SUN')
    b.energy=5.637
    b.angle=.04
    b.color=(1.,.762,.541)
    sun=bpy.data.objects.new('Sun',b);S.collection.objects.link(sun)
    sun.rotation_euler=Vector((-.86,.264,-.437)).to_track_quat('-Z','Y').to_euler()
    S.view_settings.view_transform='AgX'
    S.view_settings.look='AgX - Medium High Contrast'
    S.view_settings.exposure=.12
def settings(size,samples):
    S.render.engine='CYCLES'
    device(S)
    S.cycles.samples=samples
    S.cycles.max_bounces=6;S.cycles.diffuse_bounces=3;S.cycles.glossy_bounces=3
    S.cycles.transparent_max_bounces=10
    S.cycles.use_denoising=True; S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.014
    S.cycles.sample_clamp_indirect=6.
    S.render.use_persistent_data=True
    S.render.use_stamp=False;S.render.resolution_percentage=100
    S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=97
    S.render.resolution_x=size;S.render.resolution_y=round(size*9/16)
def render(opts):
    import argparse
    a=argparse.ArgumentParser()
    a.add_argument('--width',type=int,default=1000)
    a.add_argument('--samples',type=int,default=7)
    a.add_argument('--out',default='test')
    a.add_argument('--wet',type=float,default=1.)
    a.add_argument('--save',action='store_true')
    a.add_argument('--trees',action='store_true')
    a.add_argument('shots',nargs='*')
    args=a.parse_args(opts)
    if args.trees:
        import landscape
        landscape.generate()
    setup(args.wet)
    settings(args.width,args.samples)
    if args.save:
        S.camera=S.objects['01 | C4 walk']
        for screen in bpy.data.screens:
            for area in screen.areas:
                if area.type!='VIEW_3D':continue
                sp=area.spaces.active
                sp.camera=S.camera
                sp.clip_start=.035;sp.clip_end=1500
                sp.overlay.show_overlays=False
                sp.shading.type='SOLID'
                sp.shading.color_type='VERTEX'
                sp.shading.show_cavity=True
                sp.shading.cavity_type='WORLD'
                sp.shading.show_specular_highlight=False
                sp.region_3d.view_location=(0,-18,4.3)
                sp.region_3d.view_distance=26
                sp.region_3d.view_perspective='CAMERA'
                sp.region_3d.view_camera_zoom=12
        S.render.filepath='//proofs/view.jpg'
        S.render.resolution_x=1920;S.render.resolution_y=1080
        S.cycles.samples=64
        bpy.ops.wm.save_as_mainfile(filepath=str(here/'WHU-C4.blend'),compress=True)
        settings(args.width,args.samples)
    for ix in args.shots or ['01']:
        if ix.startswith('s'):
            ix=ix[1:]
            sun=bpy.data.objects['Sun']
            sun.rotation_euler=Vector((.94,.187,-.371)).to_track_quat('-Z','Y').to_euler()
            sun.data.color=(1.,.811,.602);sun.data.energy=5.57;sun.data.angle=.032
            args.out=args.out.rstrip('s')+'s'
        if ix.startswith('m'):
            ix=ix[1:]
            sun=bpy.data.objects['Sun']
            sun.data.energy=1.2;sun.data.angle=.24;sun.data.color=(1.,.975,.925)
            nt=S.world.node_tree
            nt.nodes.get('Background').inputs['Strength'].default_value=1.29
            next(n for n in nt.nodes if n.type=='MIX_RGB').inputs[0].default_value=.637
            S.view_settings.exposure=.29
            S.view_settings.look='AgX - Medium High Contrast'
            args.out=args.out.rstrip('sm')+'m'
        S.camera=next(o for o in S.objects if o.type=='CAMERA' and o.name.startswith(ix+' |'))
        if ix=='02':S.render.resolution_x=round(args.width*.5625);S.render.resolution_y=args.width
        else:S.render.resolution_x=args.width;S.render.resolution_y=round(args.width*9/16)
        S.render.filepath=str(here/'proofs'/f'{args.out}-{ix}.jpg')
        print('SHOT',S.camera.name,flush=True)
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':render(sys.argv[sys.argv.index('--')+1:])
