"""Cycles-only surface grain and sky. The web viewer supplies its own shaders."""
import bpy


def surfaces():
    # Keep the web export dependent only on the original pigments. Add these
    # nodes after export so the Blender file stays editable and fully packed.
    settings={
        'Cladding':(9.2,.009,.22),
        'Granite':(21,.013,.31),
        'Metalwork':(14,.003,.13),
        'Fabric':(37,.004,.23),
        'Track':(23,.022,.42),
        'Terrace':(17,.011,.25),
        'Pontoon':(5,.015,.36),
        'Revetment':(10,.027,.42),
        'Deck':(13,.012,.23),
        'Tread':(13,.008,.32),
        'FootSlab':(16,.009,.38),
        'Bitumen':(44,.012,.55),
        'Marking':(34,.01,.28),
        'Drain':(17,.004,.29),
        'Foliage':(12,.045,.47),
        'Glazing':(.91,.007,.19),
    }
    for key,(scale,distance,strength) in settings.items():
        nt=bpy.data.materials[key].node_tree
        bsdf=nt.nodes['Principled BSDF']
        coords=nt.nodes.new('ShaderNodeTexCoord')
        coords.location=(-1160,-87)
        noise=nt.nodes.new('ShaderNodeTexNoise')
        noise.location=(-899,-87)
        noise.inputs['Scale'].default_value=scale
        noise.inputs['Detail'].default_value=3.
        noise.inputs['Roughness'].default_value=.6
        nt.links.new(coords.outputs['Object'],noise.inputs['Vector'])
        bump=nt.nodes.new('ShaderNodeBump')
        bump.location=(-476,-70)
        bump.inputs['Distance'].default_value=distance
        bump.inputs['Strength'].default_value=strength
        nt.links.new(noise.outputs['Fac'],bump.inputs['Height'])
        nt.links.new(bump.outputs['Normal'],bsdf.inputs['Normal'])
        if key=='Glazing':
            bsdf.inputs['Coat Weight'].default_value=.28
            bsdf.inputs['Coat Roughness'].default_value=.151


def court_markings(scene):
    """After GLB export, flatten the layered paint and remove artificial line shadows."""
    import layout
    for obj in scene.objects:
        if obj.type!='MESH' or not obj.active_material or obj.active_material.name!='Track':continue
        field=layout.zhuyuan if obj.name.startswith('竹园操场') else layout.courts
        grade=field[2]+.174
        # GLB needs well-separated layers so the viewer can sort the marking
        # paths after quantisation. Cycles can resolve sub-millimetre offsets.
        for vertex in obj.data.vertices:
            height=vertex.co.z-grade
            if height>-.1:vertex.co.z=grade+height*.075
        obj.data.update()
        obj.visible_shadow=False


def sky(world):
    nt=world.node_tree
    def node(kind,x,y):
        ob=nt.nodes.new(kind)
        ob.location=(x,y)
        return ob
    # Keep illumination independent from the camera background. Glossy rays
    # see this gradient too, avoiding flat white reflections in the windows.
    coords=node('ShaderNodeTexCoord',-1360,-120)
    height=node('ShaderNodeSeparateXYZ',-1105,70)
    nt.links.new(coords.outputs['Generated'],height.inputs[0])
    tint=node('ShaderNodeValToRGB',-895,68)
    nt.links.new(height.outputs['Z'],tint.inputs['Fac'])
    ramp=tint.color_ramp
    ramp.elements[0].position=0
    ramp.elements[0].color=(.77,.87,.873,1)
    ramp.elements[1].position=.7
    ramp.elements[1].color=(.156,.41,.741,1)
    ramp.elements.new(.245).color=(.37,.625,.863,1)
    clouds=node('ShaderNodeTexNoise',-1091,-245)
    clouds.inputs['Scale'].default_value=6.3
    clouds.inputs['Detail'].default_value=4.5
    clouds.inputs['Roughness'].default_value=.58
    nt.links.new(coords.outputs['Generated'],clouds.inputs['Vector'])
    haze=node('ShaderNodeValToRGB',-800,-236)
    haze.color_ramp.elements[0].position=.505
    haze.color_ramp.elements[1].position=.716
    haze.color_ramp.elements[1].color=(.71,.71,.71,1)
    nt.links.new(clouds.outputs['Fac'],haze.inputs['Fac'])
    mix=node('ShaderNodeMixRGB',-490,-124)
    nt.links.new(haze.outputs['Color'],mix.inputs[0])
    nt.links.new(tint.outputs['Color'],mix.inputs[1])
    mix.inputs[2].default_value=(.961,.979,.969,1)
    scene_sky=node('ShaderNodeBackground',-218,-151)
    nt.links.new(mix.outputs[0],scene_sky.inputs['Color'])
    scene_sky.inputs['Strength'].default_value=.808
    base=nt.nodes['Background']
    base.location=(-201,67)
    path=node('ShaderNodeLightPath',-472,476)
    visible=node('ShaderNodeMath',-135,454)
    visible.operation='MAXIMUM'
    nt.links.new(path.outputs['Is Camera Ray'],visible.inputs[0])
    nt.links.new(path.outputs['Is Glossy Ray'],visible.inputs[1])
    combine=node('ShaderNodeMixShader',131,11)
    nt.links.new(visible.outputs[0],combine.inputs[0])
    nt.links.new(base.outputs[0],combine.inputs[1])
    nt.links.new(scene_sky.outputs[0],combine.inputs[2])
    out=nt.nodes['World Output']
    out.location=(368,0)
    nt.links.new(combine.outputs[0],out.inputs[0])
