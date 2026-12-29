"""Temporary uniform for checking file:// operation. Execute in the project root."""
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
exec(open('work/uniform.py').read(),{})
parent=bpy.data.objects.new('Scale',None)
bpy.context.scene.collection.objects.link(parent)
for m in bpy.context.scene.objects:
    if m!=parent:m.parent=parent
parent.scale=(.0011,)*3
bpy.ops.mesh.primitive_uv_sphere_add(radius=.108,location=(0,0,1.51))
bpy.ops.mesh.primitive_cube_add(size=.01,location=(0,0,.005))
bpy.ops.export_scene.gltf(filepath='work/viewer/test.glb',export_format='GLB',export_apply=True)
