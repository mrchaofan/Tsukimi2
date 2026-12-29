import bpy,os,numpy as np,json,sys
from mathutils import Vector
ctx=bpy.context; scene=ctx.scene
B=json.load(open('work/bounds.json'))
bpy.ops.object.select_all(action='DESELECT')
D=ctx.evaluated_depsgraph_get()
err=[];sizes=[];tot=0
for n,a in B.items():
 o=bpy.data.objects[n];ev=o.evaluated_get(D)
 assert not o.animation_data and not o.data.animation_data
 p=np.array([tuple(ev.matrix_world @ Vector(x)) for x in ev.bound_box]);err.append(float(np.max(abs(np.array(a)-np.array([p.min(0),p.max(0)])))))
 mesh=ev.to_mesh()
 co=np.empty(len(mesh.vertices)*3,dtype=np.float32);mesh.vertices.foreach_get('co',co)
 assert np.isfinite(co).all()
 t=len(mesh.loop_triangles);tot+=t
 sizes.append((n,t,len(mesh.vertices)))
 ev.to_mesh_clear()
 o.select_set(True)
root=next(o for o in scene.objects if o.type=='EMPTY')
root.select_set(True);ctx.view_layer.objects.active=root
assert max(err)<.00001
imgs={i.name:[i.size[0],i.size[1],bool(i.packed_file)] for i in bpy.data.images if i.type=='IMAGE'}
assert all(x[-1] for x in imgs.values()),imgs
print('Reopen',len(B),'triangles',tot,'bounds error',max(err),imgs,flush=True)
json.dump(dict(scene=scene.name,version=bpy.app.version_string,objects=len(B),max_bounds_error_m=max(err),triangles=tot,components=sizes,packed_textures=imgs),open('work/reopen.json','w'),ensure_ascii=False,indent=2)
# Woven cloth uses analytic Blender shading. Keep glTF sheen at its intended weight.
for m in bpy.data.materials:
 if not m.node_tree:continue
 p=m.node_tree.nodes.get('Principled BSDF')
 if p:
  sheen=p.inputs['Sheen Weight'].default_value
  if sheen>0:p.inputs['Sheen Tint'].default_value=(sheen,sheen,sheen,1.)
# export curve brow and eyelash grooms as individual physical meshes
lst=[o for o in ctx.selected_objects if o.type=='CURVE']
for o in lst:
 mesh=bpy.data.meshes.new_from_object(o.evaluated_get(D),depsgraph=D)
 ob=bpy.data.objects.new(o.name+' / export',mesh)
 ctx.collection.objects.link(ob);ob.parent=root
 ob.matrix_local=o.matrix_local.copy()
 o.select_set(False);ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.abspath('Tsukimi.glb'),use_selection=True,export_format='GLB',export_materials='EXPORT',export_animations=False,export_apply=True,export_yup=True,export_texcoords=True,export_cameras=False,export_lights=False,export_image_format='AUTO',export_extras=False)
