import maya.standalone,json
maya.standalone.initialize(name='python')
from maya import cmds
cmds.loadPlugin('fbxmaya',quiet=True)
cmds.file('E:/ArabianRunner/SourceAssets/FabCache/Animal_Bones_Skull_Impala_02-1e0fe4e2/fbx/mid/Animal_Bones_Skull_Impala_02_wjgjdfk_Mid.fbx',i=True,type='FBX')
print(json.dumps([{'mesh':s,'verts':cmds.polyEvaluate(s,vertex=True),'bounds':cmds.exactWorldBoundingBox(s)} for s in cmds.ls(type='mesh',long=True)]),flush=True)
try:maya.standalone.uninitialize()
except:pass
