import maya.standalone,pathlib,json,traceback
maya.standalone.initialize(name='python')
from maya import cmds
from maya.api import OpenMaya as om
out=pathlib.Path('E:/ArabianRunner/SourceAssets/Bones');result={}
try:
 cmds.loadPlugin('fbxmaya',quiet=True);parts=[]
 mat=cmds.shadingNode('lambert',asShader=True,name='AgedBone');sg=cmds.sets(renderable=True,noSurfaceShader=True,empty=True,name='AgedBoneSG');cmds.connectAttr(mat+'.outColor',sg+'.surfaceShader')
 def load(name,width,bottom=None,top=None,pitch=0):
  old=set(cmds.ls(type='mesh',long=True));cmds.file(str(out/(name+'.fbx')),i=True,type='FBX',ignoreVersion=True,namespace=name+str(len(parts)))
  shapes=[s for s in cmds.ls(type='mesh',long=True,noIntermediate=True) if s not in old and not any(v.split(':')[-1].startswith(('UCX_','UBX_','USP_')) for v in s.split('|'))];nodes=[cmds.listRelatives(s,parent=True,fullPath=True)[0] for s in shapes]
  node=cmds.polyUnite(nodes,constructionHistory=False)[0] if len(nodes)>1 else nodes[0]
  if cmds.listRelatives(node,parent=True):node=cmds.parent(node,world=True)[0]
  cmds.makeIdentity(node,apply=True,t=True,r=True,s=True);cmds.rotate(0,90,pitch,node,relative=True);b=cmds.exactWorldBoundingBox(node);scale=width/(b[5]-b[2]);cmds.scale(scale,scale,scale,node,relative=True);cmds.makeIdentity(node,apply=True,t=True,r=True,s=True);b=cmds.exactWorldBoundingBox(node)
  dy=bottom-b[1] if bottom is not None else top-b[4]
  cmds.move(-(b[0]+b[3])/2,dy,-(b[2]+b[5])/2,node,relative=True,worldSpace=True);cmds.makeIdentity(node,apply=True,t=True,r=True,s=True);cmds.sets(node,edit=True,forceElement=sg);parts.append(node);return node
 upper=load('Deer_Skull_Low',1180,bottom=355)
 lower=load('Deer_Jaw_Low',1280,top=105,pitch=-13)
 # The fossil's broken lower incisors leave a full-width, genuinely clear road.
 selection=om.MSelectionList();selection.add(lower);dag=selection.getDagPath(0)
 if dag.apiType()==om.MFn.kTransform:dag.extendToShape()
 points=om.MFnMesh(dag).getPoints(om.MSpace.kWorld);it=om.MItMeshPolygon(dag);remove=[]
 while not it.isDone():
  ps=[points[i] for i in it.getVertices()]
  if min(p.z for p in ps)<370 and max(p.z for p in ps)>-370 and max(p.y for p in ps)>-8:remove.append(it.index())
  it.next()
 if remove:cmds.delete([lower+'.f[%d]'%i for i in remove])
 cmds.delete(lower,constructionHistory=True)
 # Real curved bones brace the raised skull at the rear jaw hinges; no floating skull.
 for side in [-1,1]:
  hinge=load('Horn_Low',330,bottom=12) if side<0 else cmds.duplicate(first_hinge)[0]
  if side<0:first_hinge=cmds.duplicate(hinge)[0]
  else:parts.append(hinge)
  if side<0:cmds.scale(1,1,-1,hinge,relative=True)
  cmds.move(300,0,side*590,hinge,relative=True,worldSpace=True);cmds.makeIdentity(hinge,apply=True,t=True,r=True,s=True)
 combined=cmds.polyUnite(parts,constructionHistory=False,mergeUVSets=1)[0];combined=cmds.rename(combined,'SM_AncientOpenMaw');cmds.polySoftEdge(combined,angle=85,constructionHistory=False);cmds.makeIdentity(combined,apply=True,t=True,r=True,s=True);cmds.xform(combined,ws=True,pivots=(0,0,0));cmds.select(combined,replace=True);target=str(out/'SM_AncientOpenMaw.fbx');cmds.file(target,force=True,type='FBX export',exportSelected=True)
 result={'success':True,'file':target,'upper_clearance_cm':355,'lower_jaw_path_clearance_cm':740,'broken_lower_faces':len(remove),'triangles':cmds.polyEvaluate(combined,triangle=True)}
except Exception:result={'success':False,'error':traceback.format_exc()}
(out/'MawGatewayReport.json').write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)
try:maya.standalone.uninitialize()
except Exception:pass
