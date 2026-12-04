import maya.standalone,json
maya.standalone.initialize(name='python')
from maya import cmds
cmds.loadPlugin('fbxmaya',quiet=True)
cmds.file('E:/ArabianRunner/SourceAssets/Bones/Deer_Skull_Low.fbx',i=True,type='FBX')
print(json.dumps([{'mesh':s,'verts':cmds.polyEvaluate(s,vertex=True),'bounds':cmds.exactWorldBoundingBox(s)} for s in cmds.ls(type='mesh',long=True)]))
