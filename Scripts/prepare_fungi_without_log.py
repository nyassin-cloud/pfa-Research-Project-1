import pathlib,json,traceback
out=pathlib.Path('E:/ArabianRunner/SourceAssets/OptimizedFungi');result={'success':False}
try:
 import maya.standalone
 maya.standalone.initialize(name='python')
 from maya import cmds
 cmds.loadPlugin('fbxmaya',quiet=True)
 cmds.file(str(out/'SM_GoldenFungi_Optimized.fbx'),i=True,type='FBX',ignoreVersion=True)
 removed=[]
 for mat in cmds.ls(materials=True):
  if 'bark' in mat.lower() or 'wood' in mat.lower():
   for sg in cmds.listConnections(mat,type='shadingEngine') or []:
    members=cmds.sets(sg,query=True) or []
    if members:cmds.delete(members);removed.extend(members)
 target=str(out/'SM_GoldenFungi_NoLog.fbx');cmds.file(target,force=True,type='FBX export',exportAll=True)
 result={'success':True,'file':target,'removed_wood_members':removed,'triangles':sum(cmds.polyEvaluate(s,triangle=True) for s in cmds.ls(type='mesh',noIntermediate=True))}
except Exception:result['error']=traceback.format_exc()
(out/'FungiOnlyReport.json').write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)
try:maya.standalone.uninitialize()
except Exception:pass