"""Render the THE SIGMAS Event Horizon artwork and its separate depth passes.

blender -b -t 12 --python models/render-event-horizon.py -- /path/to/output
"""
import bpy
import sys
from math import cos, pi, radians, sin
from mathutils import Vector
from mathutils.noise import noise_vector
from pathlib import Path

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
output = Path(args[0] if args else 'event-horizon-renders').resolve()
output.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 36
scene.cycles.use_denoising = False
scene.render.resolution_x = 1600
scene.render.resolution_y = 1200
scene.render.resolution_percentage = 100
scene.render.film_transparent = True
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'

scene.world = bpy.data.worlds.new('Deep space')
scene.world.use_nodes = True
background = scene.world.node_tree.nodes['Background']
background.inputs[0].default_value = (.13, .15, .21, 1)
background.inputs[1].default_value = .26

def lamp(name, position, target, color, power, size):
    data = bpy.data.lights.new(name, 'AREA')
    data.color, data.energy, data.shape, data.size = color, power, 'DISK', size
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = position
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()

def material(name, color, roughness=.35, metallic=0., emission=None):
    result = bpy.data.materials.new(name)
    result.use_nodes = True
    shader = result.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*color, 1)
    shader.inputs['Roughness'].default_value = roughness
    shader.inputs['Metallic'].default_value = metallic
    if emission:
        hue, strength = emission
        shader.inputs['Emission Color'].default_value = (*hue, 1)
        shader.inputs['Emission Strength'].default_value = strength
    return result

def relief_material():
    mat = material('Scorched basalt and copper fissures', (.16, .095, .061), .81, .04)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    surface = nodes.get('Principled BSDF')
    coords = nodes.new('ShaderNodeTexCoord')
    rock = nodes.new('ShaderNodeTexNoise')
    rock.inputs['Scale'].default_value = 3.15
    rock.inputs['Detail'].default_value = 8.
    rock.inputs['Roughness'].default_value = .74
    links.new(coords.outputs['Object'], rock.inputs['Vector'])
    tint = nodes.new('ShaderNodeValToRGB')
    ramp = tint.color_ramp
    shades = [
        (.20, (.012, .008, .008)), (.39, (.057, .035, .022)),
        (.49, (.16, .096, .061)), (.59, (.30, .188, .118)),
        (.75, (.45, .34, .25)),
    ]
    for i, (position, color) in enumerate(shades):
        entry = ramp.elements[i] if i < 2 else ramp.elements.new(position)
        entry.position = position
        entry.color = (*color, 1)
    links.new(rock.outputs['Fac'], tint.inputs[0])
    links.new(tint.outputs[0], surface.inputs['Base Color'])
    fine = nodes.new('ShaderNodeTexNoise')
    fine.inputs['Scale'].default_value = 39.
    fine.inputs['Detail'].default_value = 5.
    fine.inputs['Roughness'].default_value = .71
    links.new(coords.outputs['Object'], fine.inputs['Vector'])
    grit = nodes.new('ShaderNodeBump')
    grit.inputs['Distance'].default_value = .12
    grit.inputs['Strength'].default_value = .63
    links.new(fine.outputs['Fac'], grit.inputs['Height'])
    ridge = nodes.new('ShaderNodeBump')
    ridge.inputs['Distance'].default_value = .47
    ridge.inputs['Strength'].default_value = .67
    links.new(rock.outputs['Fac'], ridge.inputs['Height'])
    links.new(grit.outputs[0], ridge.inputs['Normal'])
    links.new(ridge.outputs[0], surface.inputs['Normal'])

    flow = nodes.new('ShaderNodeVectorMath')
    flow.operation = 'SCALE'
    flow.inputs['Scale'].default_value = .26
    links.new(rock.outputs['Color'], flow.inputs[0])
    warped = nodes.new('ShaderNodeVectorMath')
    warped.operation = 'ADD'
    links.new(coords.outputs['Object'], warped.inputs[0])
    links.new(flow.outputs['Vector'], warped.inputs[1])
    cells = nodes.new('ShaderNodeTexVoronoi')
    cells.feature = 'DISTANCE_TO_EDGE'
    cells.inputs['Scale'].default_value = 9.
    links.new(warped.outputs['Vector'], cells.inputs['Vector'])
    crack = nodes.new('ShaderNodeMath')
    crack.operation = 'LESS_THAN'
    crack.inputs[1].default_value = .022
    links.new(cells.outputs['Distance'], crack.inputs[0])
    mask = nodes.new('ShaderNodeMath')
    mask.operation = 'GREATER_THAN'
    mask.inputs[1].default_value = .525
    links.new(rock.outputs['Fac'], mask.inputs[0])
    intensity = nodes.new('ShaderNodeMath')
    intensity.operation = 'MULTIPLY'
    links.new(crack.outputs[0], intensity.inputs[0])
    links.new(mask.outputs[0], intensity.inputs[1])
    links.new(intensity.outputs[0], surface.inputs['Emission Strength'])
    surface.inputs['Emission Color'].default_value = (.80, .058, .006, 1)
    return mat

basalt = relief_material()
gunmetal = material('Brushed gunmetal', (.095, .105, .129), .33, .82)
shadow_metal = material('Carbon enamel', (.033, .042, .057), .30, .66)
copper = material('Satin copper', (.51, .19, .064), .28, .76)
steel = material('Machined titanium', (.30, .32, .35), .34, .75)
ember = material('Copper filament', (.63, .13, .023), .33, .30, ((1., .19, .027), 3.4))
line = material('Low output copper', (.28, .09, .014), .42, .45, ((1., .21, .045), .85))
warm_white = material('Warm ceramic', (.76, .50, .29), .29, .26)
glass = material('Polarized glass', (.17, .055, .028), .19, .57, ((.93,.18,.018), .09))

def attach(obj, mat, group=None):
    if group:
        obj.parent = group
    if mat:
        obj.data.materials.append(mat)
    return obj

def empty(name, rotation=(0,0,0), location=(0,0,0)):
    group = bpy.data.objects.new(name, None)
    group.location = location
    group.rotation_euler = tuple(radians(value) for value in rotation)
    scene.collection.objects.link(group)
    return group

def arc(name, a, b, inner, outer, bottom, top, mat, group, bevel=.019):
    segments = max(8, round((b-a)*.60))
    vertices = []
    faces = []
    for i in range(segments+1):
        angle = radians(a + (b-a)*i/segments)
        for radius, z in ((inner,bottom),(outer,bottom),(outer,top),(inner,top)):
            vertices.append((radius*cos(angle), radius*sin(angle), z))
        if i:
            for edge in range(4):
                next_edge = (edge + 1) % 4
                faces.append((4*(i-1)+edge, 4*(i-1)+next_edge, 4*i+next_edge, 4*i+edge))
    faces.extend(((3,2,1,0), tuple(4*segments+i for i in range(4))))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    attach(obj, mat, group)
    if bevel:
        modifier = obj.modifiers.new('Rounded machined edges', 'BEVEL')
        modifier.width = bevel
        modifier.segments = 3
        modifier = obj.modifiers.new('Weighted surface normals', 'WEIGHTED_NORMAL')
        modifier.keep_sharp = True
    return obj

def ball(name, location, radius, mat, rough=False):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=148 if rough else 64, ring_count=100 if rough else 40, radius=radius, location=location)
    result = bpy.context.object
    result.name = name
    attach(result, mat)
    for polygon in result.data.polygons:
        polygon.use_smooth = True
    if rough:
        for vertex in result.data.vertices:
            normal = vertex.co.normalized()
            offsets = noise_vector(normal*11.0)
            vertex.co *= 1 + .026*offsets.x + .012*noise_vector(normal*30.0).y
    return result

planet = ball('Event Horizon / basalt sphere', (.14,.16,.18), 1.54, basalt, True)
moon = ball('Distant moon', (-2.55,2.05,1.47), .29, basalt)
orbit = empty('Aperture body', (21,-31,-14), (.15,.12,.12))
segments = [(-30,19), (23,66), (71,105), (114,158), (167,216), (223,263), (270,324)]
main_objects = [planet, moon]
for a,b in segments:
    main_objects.extend((
        arc('Aperture shell',a,b,2.07,2.60,-.15,.13,gunmetal,orbit,.038),
        arc('Carbon face plate',a+1.4,b-1.4,2.22,2.58,.124,.169,shadow_metal,orbit,.012),
        arc('Machined inner edge',a+1,b-1,2.064,2.145,.090,.159,steel,orbit,.012),
        arc('Copper relief edge',a+2,b-2,2.564,2.585,.161,.176,copper,orbit,.004),
        arc('Ember charge rail',a+1.8,b-1.8,2.145,2.167,.161,.176,ember,orbit,.004),
        arc('Etched seam',a+2.2,b-2.2,2.449,2.460,.167,.177,gunmetal,orbit,.003),
    ))
    for angle in range(a+5,b-3,5):
        main_objects.append(arc('Fastener slot',angle,angle+.56,2.294,2.331,.164,.183,warm_white,orbit,.004))

thin = empty('Inclined guide tracks',(37,-19,14),(.11,.17,.16))
for index, radius in enumerate((2.72, 2.82, 2.98)):
    for a,b in ((-42,133),(174,276),(290,310)):
        main_objects.append(arc('Floating guide track',a+index*7,b+index*5,radius,radius+.016,-.018,.017,line if index==0 else copper,thin,.005))

near = empty('Foreground gantry',(27,-36,-10),(.40,-1.38,-.18))
near_objects = []
for a,b in ((-64,14), (19,39), (94,145),(188,218)):
    near_objects.extend((
        arc('Foreground gantry shell',a,b,3.37,3.81,-.25,.09,shadow_metal,near,.042),
        arc('Foreground gantry spine',a+1,b-1,3.69,3.79,.07,.15,gunmetal,near,.015),
        arc('Foreground warm edge',a+1.3,b-1.3,3.39,3.433,.079,.10,copper,near,.005),
        arc('Foreground marker strip',a+2,b-2,3.53,3.548,.087,.10,line,near,.005),
    ))

lamp('Warm solar key',(-3.8,-2.5,5.8),(0,0,0),(1., .49,.22),2200,3.3)
lamp('Copper rim',(4.0,2.8,.4),(0,0,0),(1.,.17,.056),2600,3.8)
lamp('Overhead fill',(1.5,-4.,5.9),(0,0,0),(.39,.51,.75),470,4.2)
lamp('Lower reflected light',(-1.6,-3.8,-2.5),(0,0,0),(1.,.37,.18),205,3.5)
lamp('Blue industrial kicker',(.4,2.1,-3.3),(0,0,0),(.25,.39,1.),420,4.)

camera_data = bpy.data.cameras.new('Event Horizon camera')
camera_data.lens = 47
camera = bpy.data.objects.new('Event Horizon camera',camera_data)
scene.collection.objects.link(camera)
scene.camera = camera

def position_camera(location, focus, roll=0):
    camera.location = location
    camera.rotation_euler = (Vector(focus)-camera.location).to_track_quat('-Z','Y').to_euler()
    if roll:
        camera.rotation_euler.rotate_axis('Z', radians(roll))

def render(name):
    scene.render.filepath = str(output / f'{name}.png')
    bpy.ops.render.render(write_still=True)

def visibility(objects, visible):
    for obj in objects:
        obj.hide_render = not visible

position_camera((0,-10.15,2.7),(.04,.14,.10),-11)
visibility(near_objects,False)
render('horizon-world')
visibility(main_objects,False)
visibility(near_objects,True)
render('horizon-foreground')

# Three distinct physical camera angles for deliberate orbiting.
scene.cycles.samples = 24
scene.render.resolution_x = 1100
scene.render.resolution_y = 825
for step in (-2,-1,1,2):
    position_camera((step*1.13,-10.15,2.7+abs(step)*.12),(.04,.14,.10),-11+step*2.6)
    visibility(near_objects,False)
    visibility(main_objects,True)
    render(f'horizon-world-{step+2}')
    visibility(main_objects,False)
    visibility(near_objects,True)
    render(f'horizon-foreground-{step+2}')

# Solid studies for the process section. The images are diagrams of physical
# forms and use the same industrial materials as the opening scene.
visibility(main_objects + near_objects,False)
scene.cycles.samples = 30
scene.render.resolution_x = 700
scene.render.resolution_y = 480
camera_data.lens = 48
position_camera((3.35,-5.65,3.5),(0,0,.28))
lamp('Study softbox',(-2.1,-3.,5.),(0,0,0),(1.,.78,.55),355,4.5)

def block(name, location, dimensions, mat, parent=None, bevel=.07, rotation=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1)
    obj = bpy.context.object
    obj.name = name
    obj.location = location
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    obj.rotation_euler = tuple(radians(value) for value in rotation)
    attach(obj,mat,parent)
    modifier=obj.modifiers.new('Softly milled corners','BEVEL')
    modifier.width=bevel
    modifier.segments=5
    obj.modifiers.new('Weighted faces','WEIGHTED_NORMAL')
    return obj

direction=[]
for i in range(4):
    direction.append(block('Layered reference tile',(-.28+i*.18,0,-.57+i*.38),(1.60,1.12,.13),[shadow_metal,gunmetal,steel,copper][i],rotation=(0,0,i*17-17)))
direction.append(ball('Amber focal point',(.16,.01,.75),.27,glass))
render('study-direction')
visibility(direction,False)

format_objects = [
    block('Monitor housing',(-.22,.22,.50),(2.20,.20,1.27),steel),
    block('Wide screen surface',(-.22,.088,.50),(2.03,.05,1.10),shadow_metal,bevel=.04),
    block('Wide screen insert',(-.22,.055,.50),(1.88,.024,.95),glass,bevel=.03),
    block('Monitor support',(-.22,.27,-.30),(.21,.24,.43),gunmetal),
    block('Monitor base',(-.22,.25,-.57),(.67,.46,.091),copper,bevel=.04),
    block('Mobile device',(.94,-.27,.15),(.56,.13,1.18),copper,bevel=.064,rotation=(3,0,-11)),
    block('Mobile glass',(.925,-.338,.14),(.47,.02,1.05),shadow_metal,bevel=.045,rotation=(3,0,-11)),
]
render('study-format')
visibility(format_objects,False)

base = [block('Benchmark plinth',(0,0,-.58),(2.54,1.04,.15),shadow_metal,bevel=.07)]
for i,(height,mat) in enumerate(zip((.36,.62,.94,1.27),(gunmetal,steel,copper,warm_white))):
    x = -.84 + i*.56
    base.append(block('Measured response',(x,0,height*.5-.5),(.40,.62,height),mat,bevel=.072))
render('study-publish')
