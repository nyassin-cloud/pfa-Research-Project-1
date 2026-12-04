import maya.standalone,json,pathlib
maya.standalone.initialize(name='python')
from maya import cmds
cmds.loadPlugin('fbxmaya',quiet=True);cmds.file('E:/ArabianRunner/SourceAssets/FabCache/Monster-6fc1668f/fbx/SKM_Monster.fbx',i=True,type='FBX')
r={'meshes':[{'name':m,'bounds':cmds.exactWorldBoundingBox(m)} for m in cmds.ls(type='mesh',long=True,noIntermediate=True)],'joints':cmds.ls(type='joint')[:12],'range':[cmds.playbackOptions(q=True,min=True),cmds.playbackOptions(q=True,max=True)],'textures':[{'node':f,'path':cmds.getAttr(f+'.fileTextureName')} for f in cmds.ls(type='file')],'materials':cmds.ls(materials=True),'animated':cmds.ls(type='animCurve')[:8]}
pathlib.Path('E:/ArabianRunner/SourceAssets/MonsterInspection.json').write_text(json.dumps(r,indent=2));print(json.dumps(r),flush=True)
try:maya.standalone.uninitialize()
except:pass
