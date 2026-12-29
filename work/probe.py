import bpy,math,os
bpy.ops.wm.read_factory_settings(use_empty=True)
exec(compile(open('work/head.py').read(),'head','exec'))
print("Y hit",[(x,) for x in range(15,48,2)])
for z in range(114,132):
 print(z,''.join('%5d'%round(surf(x+1.8,z)) for x in range(15,48,2)))
