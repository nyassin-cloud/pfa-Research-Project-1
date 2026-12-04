import maya.standalone,json,pathlib
maya.standalone.initialize(name='python')
from maya import cmds
from maya.api import OpenMaya as om
cmds.loadPlugin('fbxmaya',quiet=True);cmds.file('E:/ArabianRunner/SourceAssets/FabCache/Animal_Bones_Skull_Impala_02-1e0fe4e2/fbx/mid/Animal_Bones_Skull_Impala_02_wjgjdfk_Mid.fbx',i=True,type='FBX')
s=cmds.ls(type='mesh',long=True)[0];sel=om.MSelectionList();sel.add(s);pts=om.MFnMesh(sel.getDagPath(0)).getPoints(om.MSpace.kWorld);scale=1400/(43.0905);rows=[]
for side in [-1,1]:
 candidates=[p for p in pts if abs((-p.z*scale)-side*650)<65]
 p=min(candidates,key=lambda p:p.y);rows.append({'side':side,'x':p.x*scale,'y':-p.z*scale,'z':365+(p.y+.56828)*scale})
pathlib.Path('E:/ArabianRunner/SourceAssets/Bones/ImpalaSupportContacts.json').write_text(json.dumps(rows));print(rows,flush=True)
try:maya.standalone.uninitialize()
except:pass
