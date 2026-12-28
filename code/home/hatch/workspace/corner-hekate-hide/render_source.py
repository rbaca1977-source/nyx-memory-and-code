import bpy, math, os
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module='io_mesh_stl')
bpy.ops.import_mesh.stl(filepath='/home/hatch/workspace/user/files/obj_1_Body1.stl')
obj = bpy.context.selected_objects[0]
# center at origin, sit on z=0
bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
obj.location = (0,0,0)
dims = obj.dimensions
obj.location.z = dims.z/2
mat = bpy.data.materials.new('clay'); mat.use_nodes=True
bsdf = mat.node_tree.nodes['Principled BSDF']
bsdf.inputs['Base Color'].default_value=(0.55,0.53,0.5,1); bsdf.inputs['Roughness'].default_value=0.9
obj.data.materials.append(mat)
scene = bpy.context.scene
scene.render.engine='CYCLES'; scene.cycles.samples=32; scene.cycles.device='CPU'
scene.render.resolution_x=700; scene.render.resolution_y=700
scene.render.film_transparent=False
world = bpy.data.worlds.new('W'); scene.world=world; world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(0.08,0.08,0.08,1)
world.node_tree.nodes['Background'].inputs[1].default_value=1.0
def look(cam, loc, target=(0,0,dims.z*0.45)):
    cam.location=loc
    d = Vector(target)-cam.location
    cam.rotation_euler = d.to_track_quat('-Z','Y').to_euler()
cam_data = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cam_data)
scene.collection.objects.link(cam); scene.camera=cam
R = max(dims)*1.9
sun_data = bpy.data.lights.new('s','SUN'); sun_data.energy=3
sun = bpy.data.objects.new('s', sun_data); scene.collection.objects.link(sun)
sun.rotation_euler=(math.radians(50),0,math.radians(30))
views = {'src-front':(0,-R,dims.z*0.7),'src-angle':(R*0.8,-R*0.8,dims.z*0.9),'src-back':(0,R,dims.z*0.7),'src-top':(0.01,-R*0.4,R)}
for name,loc in views.items():
    look(cam, Vector(loc)); sun.rotation_euler=(math.radians(50),0,math.radians(30))
    scene.render.filepath=f'/home/hatch/workspace/corner-hekate-hide/{name}.png'
    bpy.ops.render.render(write_still=True)
print('DONE', list(dims))
