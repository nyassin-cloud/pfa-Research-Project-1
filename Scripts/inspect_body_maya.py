import maya.standalone,json,pathlib
maya.standalone.initialize(name='python')
from maya import cmds
cmds.loadPlugin('fbxmaya',quiet=True);cmds.file('E:/ArabianRunner/SourceAssets/Character/ExplorerBody.fbx',i=True,type='FBX',ignoreVersion=True)
r={'meshes':[],'joints':[]}
for s in cmds.ls(type='mesh',long=True,noIntermediate=True):r['meshes'].append({'path':s,'bounds':cmds.exactWorldBoundingBox(s),'vertices':cmds.polyEvaluate(s,vertex=True),'skins':cmds.ls(cmds.listHistory(s),type='skinCluster')})
for j in cmds.ls(type='joint'):
 if any(w in j.lower() for w in ['pelvis','thigh','spine','clavicle','upperarm','head','calf','neck']):r['joints'].append({'name':j,'pos':cmds.xform(j,q=True,worldSpace=True,translation=True)})
pathlib.Path('E:/ArabianRunner/SourceAssets/Character/BodyInspection.json').write_text(json.dumps(r,indent=2));print(json.dumps(r),flush=True)
maya.standalone.uninitialize()
