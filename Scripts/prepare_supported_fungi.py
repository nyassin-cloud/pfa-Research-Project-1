import pathlib,json,traceback
out=pathlib.Path('E:/ArabianRunner/SourceAssets/OptimizedFungi');result={}
try:
 import maya.standalone
 maya.standalone.initialize(name='python')
 from maya import cmds
 cmds.loadPlugin('fbxmaya',quiet=True)
 cmds.file(str(out/'SM_GoldenFungi_Optimized.fbx'),i=True,type='FBX',ignoreVersion=True)
 smoothed=[]
 for s in cmds.ls(type='mesh',long=True,noIntermediate=True):
  if cmds.polyEvaluate(s,triangle=True)<1000:
   cmds.polySmooth(s,divisions=2,constructionHistory=False);smoothed.append(s)
 target=str(out/'SM_GoldenFungi_Supported.fbx');cmds.file(target,force=True,type='FBX export',exportAll=True)
 result={'success':True,'file':target,'smoothed':smoothed}
except Exception:result={'success':False,'error':traceback.format_exc()}
(out/'SupportedFungiReport.json').write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)
try:maya.standalone.uninitialize()
except Exception:pass
