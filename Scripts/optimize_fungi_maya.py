import os,json,pathlib,traceback
out=pathlib.Path('E:/ArabianRunner/SourceAssets/OptimizedFungi');out.mkdir(parents=True,exist_ok=True)
report={'success':False}
try:
 import maya.standalone
 maya.standalone.initialize(name='python')
 from maya import cmds,mel
 cmds.loadPlugin('fbxmaya',quiet=True)
 source='E:/ArabianRunner/SourceAssets/FabCache/Mushroom_on_Tree_Baked_Lighting_Map-ecea053a/fbx/source/Mushroom on Tree.fbx'
 cmds.file(source,i=True,type='FBX',ignoreVersion=True,mergeNamespacesOnClash=False,namespace='fungi')
 shapes=cmds.ls(type='mesh',long=True,noIntermediate=True)
 before=0;after=0
 for shape in shapes:
  count=cmds.polyEvaluate(shape,triangle=True);before+=count
  if count>50000:
   cmds.polyReduce(shape,version=1,termination=0,percentage=96,keepBorder=True,keepMapBorder=True,keepHardEdge=True,constructionHistory=False)
  after+=cmds.polyEvaluate(shape,triangle=True)
 target=str(out/'SM_GoldenFungi_Optimized.fbx')
 cmds.file(target,force=True,type='FBX export',exportAll=True)
 report={'success':True,'triangles_before':before,'triangles_after':after,'file':target}
except Exception:
 report['error']=traceback.format_exc()
finally:
 (out/'OptimizationReport.json').write_text(json.dumps(report,indent=2))
 print(json.dumps(report),flush=True)
 os._exit(0 if report['success'] else 1)