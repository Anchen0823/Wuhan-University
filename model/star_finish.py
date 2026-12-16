"""Non-destructive seasonal shading in the saved Blender file.

The scene property switches between the existing spring look and overcast
snow at dusk. All driver expressions use Blender's simple numeric subset.
"""
import bpy

def driven(owner,prop,scene,day,snow):
    curve=owner.driver_add(prop)
    d=curve.driver
    var=d.variables.new()
    var.name='winter'
    ref=var.targets[0]
    ref.id_type='SCENE';ref.id=scene
    ref.data_path='["雪暮"]'
    d.expression=f'{day} + winter * ({snow-day})'

def install(scene,sun):
    scene['雪暮']=0.0
    scene.id_properties_ui('雪暮').update(min=0.,max=1.,soft_min=0.,soft_max=1.,
        description='0 春日晴空    1 雪后暮色和街灯')
    driven(sun,'energy',scene,sun.energy,.22)
    for o in list(scene.objects):
        if o.type=='MESH' and o.active_material and o.active_material.name=='SnowCap':
            driven(o,'hide_render',scene,1,0)
            driven(o,'hide_viewport',scene,1,0)
    for b in [n for n in scene.world.node_tree.nodes if n.type=='BACKGROUND']:
        # Keep the view/illumination paths separate as in finish.sky().
        view=b.name!='Background'
        tree=scene.world.node_tree
        t=tree.nodes.new('ShaderNodeMixRGB')
        t.location=(b.location.x-220,b.location.y+160)
        inp=b.inputs['Color']
        if inp.is_linked:tree.links.new(inp.links[0].from_socket,t.inputs[1])
        else:t.inputs[1].default_value=inp.default_value
        t.inputs[2].default_value=(.52,.59,.77,1) if view else (.53,.61,.756,1)
        tree.links.new(t.outputs[0],inp)
        driven(t.inputs[0],'default_value',scene,0,1)
        s=b.inputs['Strength']
        driven(s,'default_value',scene,s.default_value,.95 if view else .665)
    lights={'LampStrip':(.19,6.5),'Lantern':(.08,9.6),'SignLit':(.17,2.36),
            'WindowLight':(.008,1.16),'Lettering_fff9ea':(.1,1.65)}
    accents=bpy.data.collections.new('星湖 · 夜间照明')
    scene.collection.children.link(accents)
    def pool(x,y,z,energy,radius):
        light=bpy.data.lights.new('星湖灯影','POINT')
        light.color=(1,.642,.303)
        light.shadow_soft_size=radius
        ob=bpy.data.objects.new('星湖灯影',light)
        accents.objects.link(ob)
        # The lantern glass and bridge strips provide the visible reflections.
        ob.visible_glossy=False
        light.specular_factor=0.
        ob.location=x,y,16+z
        driven(light,'energy',scene,0,energy)
    # The strips themselves illuminate the water. Extra point lights would
    # show up as bright discs in the mirror image of the bridge.
    for x,y,z in [(-577.45,-1147.45,2.28),(-612,-1169,4.3),(-596,-1110.98,3.29),
                  (-589.87,-1110.7,3.3),(-601.1,-1122.62,2.72),(-622,-1194,2.39),
                  (-607,-1159,2.56),(-561.74,-1084.1,3.6),(-554.87,-1092.2,2.79)]:
        pool(x,y,z,64 if z<4 else 31,.428)
    for x,y in [(-617,-1103.7),(-604,-1099.38),(-588,-1103.85),(-576,-1099.36),
                (-555,-1103.85),(-533,-1099.4),(-520,-1104),(-498,-1104)]:pool(x,y,5.344,218,.29)
    for mat in bpy.data.materials:
        tree=mat.node_tree
        if not tree:continue
        bs=tree.nodes.get('Principled BSDF')
        if not bs:continue
        key=mat.name
        color=bs.inputs['Base Color']
        def node(kind,x,y):
            obj=tree.nodes.new('ShaderNode'+kind)
            obj.location=(x,y)
            return obj
        link=tree.links.new
        if key in lights:
            emit=bs.inputs['Emission Color']
            if color.is_linked:link(color.links[0].from_socket,emit)
            else:emit.default_value=color.default_value
            driven(bs.inputs['Emission Strength'],'default_value',scene,*lights[key])
            continue
        if key=='Showcase':
            bs.inputs['Roughness'].default_value=.206
            bs.inputs['Alpha'].default_value=.265
            bs.inputs['Coat Weight'].default_value=.47
            continue
        if key in ('Pond','Paving','Timber','Tile','Bitumen'):
            tex=node('TexCoord',-1250,-744)
            noise=node('TexNoise',-968,-688)
            noise.inputs['Scale'].default_value={'Pond':3.77,'Paving':15,'Timber':18,'Bitumen':30,'Tile':21}[key]
            noise.inputs['Detail'].default_value=3.0
            noise.inputs['Roughness'].default_value=.54
            link(tex.outputs['Object'],noise.inputs['Vector'])
            bump=node('Bump',-498,-686)
            bump.inputs['Distance'].default_value=.007 if key=='Pond' else .016
            bump.inputs['Strength'].default_value=.37 if key=='Pond' else .28
            link(noise.outputs['Fac'],bump.inputs['Height'])
            link(bump.outputs['Normal'],bs.inputs['Normal'])
            if key=='Pond':
                bs.inputs['Roughness'].default_value=.046
                bs.inputs['Metallic'].default_value=.466
                bs.inputs['IOR'].default_value=1.34
                bs.inputs['Coat Weight'].default_value=.69
                bs.inputs['Coat Roughness'].default_value=.044
                continue
            if key in ('Paving','Bitumen'):
                driven(bs.inputs['Roughness'],'default_value',scene,.74,.27 if key=='Paving' else .33)
                driven(bs.inputs['Coat Weight'],'default_value',scene,.04,.44)
                bs.inputs['Coat Roughness'].default_value=.21
                continue
        if key not in {'Granite','Relief','Tile','Timber','Paint','Cladding',
                       'Foliage','Metalwork','Track','Slate','Stone','Fabric','Soil'}:continue
        # Upward facing surfaces retain snow. Spatial noise breaks the snow
        # line over bark, grass, branches and the rolled edges of the tiles.
        if not color.is_linked:continue
        pos=node('NewGeometry',-1760,1000)
        xyz=node('SeparateXYZ',-1450,930)
        link(pos.outputs['Normal'],xyz.inputs[0])
        grain=node('TexNoise',-1430,1310)
        grain.inputs['Scale'].default_value=2.76
        grain.inputs['Detail'].default_value=3.1
        link(pos.outputs['Position'],grain.inputs['Vector'])
        def op(code,x,y,a,b):
            k=node('Math',x,y);k.operation=code
            link(a,k.inputs[0])
            if hasattr(b,'node'):link(b,k.inputs[1])
            else:k.inputs[1].default_value=b
            return k.outputs[0]
        keep=op('ADD',-955,1040,xyz.outputs['Z'],op('MULTIPLY',-1190,1180,grain.outputs[0],.49))
        v=node('MapRange',-768,990);v.clamp=True
        link(keep,v.inputs[0])
        h={'Foliage':.79,'Tile':.79,'Relief':1.04,'Soil':1.045,'Track':1.055,'Timber':1.012}.get(key,.978)
        v.inputs['From Min'].default_value=h;v.inputs['From Max'].default_value=h+.21
        v.inputs['To Max'].default_value=.84 if key=='Foliage' else .976
        m=node('Math',-568,955);m.operation='MULTIPLY'
        link(v.outputs[0],m.inputs[0]);driven(m.inputs[1],'default_value',scene,0,1)
        blend=node('MixRGB',-315,750)
        link(m.outputs[0],blend.inputs[0])
        link(color.links[0].from_socket,blend.inputs[1])
        blend.inputs[2].default_value=(.896,.927,.986,1)
        link(blend.outputs[0],color)
    scene.frame_set(1)
