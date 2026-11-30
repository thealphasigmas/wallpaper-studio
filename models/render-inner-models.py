"""Render the page sculptures.

blender -b -t 12 --python models/render-inner-models.py -- /path/to/output
"""
from math import cos, pi, radians, sin
from pathlib import Path
import sys

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
output = Path(args[0] if args else 'page-sculptures').resolve()
output.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 36
scene.cycles.use_denoising = False
scene.render.resolution_x, scene.render.resolution_y = 1080, 730
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.world = bpy.data.worlds.new('Studio')
scene.world.use_nodes = True
scene.world.node_tree.nodes['Background'].inputs[0].default_value = (.13,.12,.16,1)
scene.world.node_tree.nodes['Background'].inputs[1].default_value = .27

def material(name, color, roughness=.35, metallic=.0, grain=0.):
    result=bpy.data.materials.new(name)
    result.use_nodes=True
    nodes,links=result.node_tree.nodes,result.node_tree.links
    surface=nodes.get('Principled BSDF')
    surface.inputs['Base Color'].default_value=(*color,1)
    surface.inputs['Metallic'].default_value=metallic
    surface.inputs['Roughness'].default_value=roughness
    if grain:
        coords=nodes.new('ShaderNodeTexCoord')
        texture=nodes.new('ShaderNodeTexNoise')
        texture.inputs['Scale'].default_value=56
        texture.inputs['Detail'].default_value=3
        links.new(coords.outputs['Object'], texture.inputs['Vector'])
        detail=nodes.new('ShaderNodeBump')
        detail.inputs['Strength'].default_value=grain
        detail.inputs['Distance'].default_value=.027
        links.new(texture.outputs['Fac'],detail.inputs['Height'])
        links.new(detail.outputs['Normal'],surface.inputs['Normal'])
    return result

copper=material('Burnished copper',(.57,.218,.106),.24,.82,.18)
pale=material('Brushed pale alloy',(.38,.34,.29),.27,.82,.12)
steel=material('Smoke blue titanium',(.14,.17,.22),.31,.75,.12)
carbon=material('Graphite ceramic',(.040,.038,.056),.34,.51,.24)
black=material('Soft black enamel',(.017,.019,.031),.32,.49,.10)
amber=material('Tinted amber',(.37,.115,.048),.18,.58,.09)
floor=material('Matte charcoal',(.027,.025,.033),.57,.09,.05)

def lamp(name, location, color, power, size, width=None):
    data=bpy.data.lights.new(name,'AREA')
    data.energy=power
    data.color=color
    data.shape='RECTANGLE' if width else 'DISK'
    data.size=size
    if width:
        data.size_y=width
    obj=bpy.data.objects.new(name,data)
    scene.collection.objects.link(obj)
    obj.location=location
    obj.rotation_euler=(Vector((0,0,.75))-obj.location).to_track_quat('-Z','Y').to_euler()

lamp('Large warm key',(-3.7,-3.6,6.2),(1.,.76,.60),730,5.6,2.3)
lamp('Narrow copper rim',(3.3,2.0,4.5),(1.,.52,.30),790,4.,1.4)
lamp('Blue studio bounce',(1.7,-4.5,4.9),(.57,.70,1.),460,4.5,2.15)
lamp('Long neutral softbox',(-2.4,3.7,5.2),(.89,.88,1.),395,5.1,1.5)

bpy.ops.mesh.primitive_plane_add(size=200)
ground=bpy.context.object
ground.data.materials.append(floor)

camera_data=bpy.data.cameras.new('Page portrait camera')
camera_data.type='ORTHO'
camera=bpy.data.objects.new('Page portrait camera',camera_data)
scene.collection.objects.link(camera)
scene.camera=camera

def setup_camera(position, look, span):
    camera.location=position
    camera.rotation_euler=(Vector(look)-camera.location).to_track_quat('-Z','Y').to_euler()
    camera_data.ortho_scale=span

def model_group(name, rotation=0.):
    group=bpy.data.objects.new(name,None)
    group.rotation_euler.z=radians(rotation)
    scene.collection.objects.link(group)
    return group

def finish(obj, mat, parent=None, bevel=.0):
    obj.data.materials.append(mat)
    if parent:
        obj.parent=parent
    if bevel:
        edge=obj.modifiers.new('Rounded edge tooling','BEVEL')
        edge.width=bevel
        edge.segments=4
        edge.harden_normals=True
        obj.modifiers.new('Surface normals','WEIGHTED_NORMAL')
    return obj

def block(name, pos, size, mat, parent=None, bevel=.06):
    bpy.ops.mesh.primitive_cube_add(size=1)
    obj=bpy.context.object
    obj.name=name
    obj.location=pos
    obj.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return finish(obj,mat,parent,bevel)

def geometry(name, vertices, faces, mat, parent=None, bevel=0.):
    data=bpy.data.meshes.new(name)
    data.from_pydata(vertices,[],faces)
    data.update()
    obj=bpy.data.objects.new(name,data)
    scene.collection.objects.link(obj)
    return finish(obj,mat,parent,bevel)

def pipe(name, points, thickness, mat, parent=None):
    data=bpy.data.curves.new(name,'CURVE')
    data.dimensions='3D'
    data.resolution_u=16
    data.bevel_depth=thickness
    data.bevel_resolution=5
    data.use_fill_caps=True
    spline=data.splines.new('POLY')
    spline.points.add(len(points)-1)
    for point,xyz in zip(spline.points,points):
        point.co=(*xyz,1)
    obj=bpy.data.objects.new(name,data)
    scene.collection.objects.link(obj)
    return finish(obj,mat,parent)

def portrait(name, group):
    scene.render.filepath=str(output/f'{name}.png')
    bpy.ops.render.render(write_still=True)
    for part in group.children:
        part.hide_render=True
        for attachment in part.children:
            attachment.hide_render=True

# Three offset screen plates with titanium and copper edges.
screens=model_group('Stacked display plates',-8)
for index, (x,y,z,yaw,width,depth,metal) in enumerate([
    (-.42,.22,.25,-13,3.20,1.96,steel),
    (-.04,-.02,.68,3,3.15,1.91,copper),
    (.42,.10,1.11,18,3.04,1.83,pale),
]):
    layer=model_group('Display assembly',yaw)
    layer.parent=screens
    layer.location=(x,y,z)
    block('Milled frame',(0,0,0),(width,depth,.15),metal,layer,.07)
    block('Tinted glass panel',(0,0,.078),(width-.166,depth-.166,.044),carbon if index<2 else black,layer,.045)
    if index==2:
        for offset,color in ((-.28,steel),(-.05,copper),(.18,pale)):
            pts=[(-1.07+2.14*i/70,offset+.24*sin(i/70*pi*1.7+offset),.107) for i in range(71)]
            pipe('Inlaid arc',pts,.011,color,layer)
setup_camera((4.4,-7.2,5.6),(0,0,.68),6.1)
portrait('work',screens)

# One continuous twist with separate graphite and copper edge materials.
ribbon=model_group('Folded studio sculpture',-12)
verts=[]
faces=[]
edges=[[],[]]
rows,cols=144,14
for i in range(rows+1):
    t=-1.49+2.98*i/rows
    center=Vector((1.50*sin(t*1.10),.54*sin(t*2.01),1.57+.83*t))
    phase=1.12+.93*t
    side=Vector((-.26*cos(t*1.7),cos(phase),sin(phase))).normalized()
    width=1.06+.30*cos(t*.78)
    for j in range(cols+1):
        u=2*j/cols-1
        point=center+side*(u*width*.5)
        point.y+=.155*(1-u*u)*sin(t*1.75+.35)
        verts.append(tuple(point))
        if j in (0,cols):
            edges[j//cols].append(tuple(point))
        if i and j:
            idx=i*(cols+1)+j
            faces.append((idx-cols-2,idx-cols-1,idx,idx-1))
sheet=geometry('Folded graphite sheet',verts,faces,carbon,ribbon)
sheet.data.materials.append(copper)
for polygon in sheet.data.polygons:
    polygon.use_smooth=True
solid=sheet.modifiers.new('Cast thickness','SOLIDIFY')
solid.thickness=.112
solid.material_offset_rim=1
bevel=sheet.modifiers.new('Polished fold edges','BEVEL')
bevel.width=.033
bevel.segments=4
pipe('Copper selvedge',edges[0],.023,copper,ribbon)
pipe('Polished rear edge',edges[1],.017,pale,ribbon)
setup_camera((3.35,-7.5,3.0),(0,0,1.39),5.75)
portrait('studio',ribbon)

# Two ports linked by three curved copper conduits.
nodes=model_group('Integration modules',-13)
for x,y,z,body in [(-1.45,-.25,.39,carbon),(1.45,.22,.83,steel)]:
    block('Machined port',(x,y,z),(1.20,1.43,.59),body,nodes,.105)
    block('Copper joint',(x,y,z+.267),(1.13,1.34,.061),copper,nodes,.042)
    block('Recessed cover',(x,y,z+.314),(1.065,1.281,.065),black,nodes,.045)
    block('Ceramic insert',(x,y,z+.358),(.44,.56,.028),pale,nodes,.038)
    block('Inset cavity',(x,y,z+.373),(.27,.38,.025),carbon,nodes,.034)
    for offset in (-.36,.36):
        block('Dowel',(x+offset,y-.45,z+.365),(.07,.07,.027),steel,nodes,.026)
for offset,metal in [(-.29,pale),(0.,copper),(.29,amber)]:
    points=[]
    for i in range(99):
        t=i/98
        ease=t*t*(3-2*t)
        points.append((-.86+1.72*t,-.26+.49*ease+offset,.50+.36*ease+.21*sin(pi*t)))
    pipe('Copper interconnection',points,.048,metal,nodes)
setup_camera((4.6,-7,5.5),(0,0,.64),5.73)
portrait('developer',nodes)

def plate(name, outline, front, depth, mat, parent, bevel):
    n=len(outline)
    vertices=[(x, front+side*depth,z) for side in (0,1) for x,z in outline]
    faces=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    return geometry(name,vertices,faces,mat,parent,bevel)

# A layered shield with one closed lock at its center.
guard=model_group('Privacy shield',-8)
outline=[(-1.16,2.64),(-.59,2.72),(0.,2.87),(.59,2.72),(1.16,2.64),(1.14,1.61),(.95,1.12),(.56,.69),(0.,.35),(-.56,.69),(-.95,1.12),(-1.14,1.61)]
for scale, front, depth, metal, edge in [(1.,.04,.41,steel,.084),(.94,-.036,.15,copper,.052),(.84,-.108,.11,carbon,.063)]:
    contours=[(x*scale,1.60+(z-1.60)*scale) for x,z in outline]
    plate('Shield lamination',contours,front,depth,metal,guard,edge)
block('Shield support',(0,.46,.18),(1.02,.73,.28),black,guard,.083)
shackle=[(.245*cos(i*pi/80),-.245,1.72+.287*sin(i*pi/80)) for i in range(81)]
pipe('Closed shackle',shackle,.064,pale,guard)
block('Lock body',(0,-.244,1.57),(.71,.169,.53),copper,guard,.095)
block('Inset lock face',(0,-.341,1.57),(.51,.034,.34),carbon,guard,.057)
block('Lock keyway',(0,-.366,1.56),(.069,.027,.128),black,guard,.028)
setup_camera((3.15,-7.9,4.25),(0,0,1.38),5.42)
portrait('privacy',guard)

# Folded envelope, lit interior and a single copper sheet.
letter=model_group('Studio correspondence',-9)
block('Envelope back',(0,.027,1.1),(3.06,.221,1.75),carbon,letter,.083)
plate('Upright copper sheet',[(-1.12,.62),(1.15,.62),(1.15,2.24),(-1.12,2.32)],-.116,.063,copper,letter,.055)
plate('Front envelope base',[(-1.51,.28),(1.51,.28),(1.51,1.42),(0.,1.04),(-1.51,1.42)],-.242,.13,steel,letter,.052)
plate('Left envelope wing',[(-1.51,.30),(-.13,.98),(-1.51,1.7)],-.277,.085,carbon,letter,.026)
plate('Right envelope wing',[(1.51,.30),(.13,.98),(1.51,1.7)],-.277,.085,carbon,letter,.026)
pipe('Fold seam',[(-1.36,-.312,.38),(0,-.327,1.07),(1.36,-.312,.38)],.009,pale,letter)
setup_camera((3.8,-7.25,4.18),(0,0,1.31),5.50)
portrait('contact',letter)
