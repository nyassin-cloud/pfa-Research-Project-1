import maya.standalone,math,json,pathlib,traceback
maya.standalone.initialize(name='python')
from maya import cmds
from maya.api import OpenMaya as om
out=pathlib.Path('E:/ArabianRunner/SourceAssets/Character');result={}
try:
 cmds.loadPlugin('fbxmaya',quiet=True);cmds.file(str(out/'ExplorerBody.fbx'),i=True,type='FBX',ignoreVersion=True)
 body=cmds.ls(type='mesh',long=True,noIntermediate=True)[0];source_skin=cmds.ls(cmds.listHistory(body),type='skinCluster')[0];joints=cmds.skinCluster(source_skin,q=True,influence=True)
 parts=[]
 def surface(name,rows,closed=True,material='Linen'):
  n=len(rows[0]);verts=[om.MPoint(*p) for row in rows for p in row];counts=[];indices=[]
  for j in range(len(rows)-1):
   for i in range(n if closed else n-1):counts.append(4);indices.extend([j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i])
  obj=om.MFnMesh().create(verts,counts,indices);shape=om.MFnDagNode(obj).fullPathName();node=cmds.rename(shape if cmds.nodeType(shape)=='transform' else cmds.listRelatives(shape,parent=True,fullPath=True)[0],name)
  cmds.polySoftEdge(node,angle=180,constructionHistory=False);cmds.polyAutoProjection(node,layoutMethod=1,scaleMode=1,constructionHistory=False)
  if not cmds.objExists(material):
   mat=cmds.shadingNode('lambert',asShader=True,name=material);sg=cmds.sets(renderable=True,noSurfaceShader=True,empty=True,name=material+'SG');cmds.connectAttr(mat+'.outColor',sg+'.surfaceShader')
  cmds.sets(node,edit=True,forceElement=material+'SG');parts.append(node);return node
 rows=[]
 # Shoulder/collar transitions and long, gently flared hem; irregular folds avoid a rigid cylinder.
 profile=[(153,8,7),(150,14,9),(146,22,12),(138,24,15),(128,23,16),(115,22,16),(102,24,18),(90,26,19),(72,28,20),(52,30,22),(32,32,24),(12,34,25)]
 for k in range(len(profile)-1):
  a=profile[k];b=profile[k+1]
  for j in range(4):
   t=j/4;y=a[0]*(1-t)+b[0]*t;rx=a[1]*(1-t)+b[1]*t;rz=a[2]*(1-t)+b[2]*t
   rows.append([(math.sin(i*math.tau/64)*(rx+(1.1+max(0,100-y)*.008)*math.cos(i*math.tau/64*14+.2*math.sin(y*.08))),y+.35*math.sin(i*math.tau/64*7+y*.19),2+math.cos(i*math.tau/64)*(rz+1.1*math.cos(i*math.tau/64*14))) for i in range(64)])
 surface('Tailored_Thobe',rows)
 for side,suffix in [(1,'l'),(-1,'r')]:
  start=om.MVector(*cmds.xform('upperarm_'+suffix,q=True,ws=True,t=True));end=om.MVector(*cmds.xform('hand_'+suffix,q=True,ws=True,t=True));axis=(end-start).normal();u=axis^om.MVector(0,0,1);u.normalize();v=axis^u;rows=[]
  for j in range(25):
   t=j/24;center=start+(end-start)*t;radius=8.4*(1-t)+5.1*t
   row=[]
   for i in range(32):
    angle=i*math.tau/32;r=radius+.45*math.sin(angle*8+t*4);p=center+u*(math.cos(angle)*r)+v*(math.sin(angle)*r);row.append((p.x,p.y,p.z))
   rows.append(row)
  surface('Thobe_Sleeve_'+suffix,rows)
 # Open-face ghutra: fitted crown and draped sides/back, with subtle cloth folds.
 rows=[]
 for j in range(17):
  theta=.02+j/16*math.pi/2;rows.append([(12*math.sin(theta)*math.sin(i*math.tau/64),174+12*math.cos(theta),1+13*math.sin(theta)*math.cos(i*math.tau/64)) for i in range(64)])
 crown=surface('Ghutra_Crown',rows,material='IvoryCloth')
 rows=[]
 for j in range(25):
  t=j/24;row=[]
  for i in range(57):
   angle=math.radians(65+i/56*230);fold=.75*math.sin(angle*13+t*1.7);row.append((math.sin(angle)*(12+t*8+fold),174-t*31+.5*math.sin(angle*6),1+math.cos(angle)*(13+t*6+fold)))
  rows.append(row)
 drape=surface('Ghutra_Drape',rows,False,'IvoryCloth')
 # Igal and waist sash are modeled bands, with their own material slot.
 for name,y,rx,rz,width,material in [('Igal',178,12.2,13.3,2.3,'DarkCord'),('Waist_Sash',106,24,18.8,6,'DarkCord')]:
  rows=[]
  for j in range(4):
   yy=y+(j/3-.5)*width;rows.append([(rx*math.sin(i*math.tau/64),yy,2+rz*math.cos(i*math.tau/64)) for i in range(64)])
  surface(name,rows,material=material)
 skins=[]
 for node in parts:
  sk=cmds.skinCluster(joints,node,toSelectedBones=True,maximumInfluences=4,normalizeWeights=1)[0]
  if 'Ghutra' in node or 'Igal' in node:
   cmds.skinPercent(sk,node+'.vtx[*]',transformValue=[('head',1)],normalize=True)
  else:cmds.copySkinWeights(sourceSkin=source_skin,destinationSkin=sk,noMirror=True,surfaceAssociation='closestPoint',influenceAssociation=['name','closestJoint'],normalize=True)
  skins.append(sk)
 # Combine preserves material regions and all skin influences.
 combined=cmds.polyUniteSkinned(parts,constructionHistory=False,mergeUVSets=1)[0];combined=cmds.rename(combined,'SK_ArabianExplorer_Outfit')
 root=next(j for j in cmds.ls(type='joint',long=True) if not cmds.listRelatives(j,parent=True,type='joint'))
 cmds.select([root,combined],replace=True);target=str(out/'SK_ArabianExplorer_Outfit.fbx');cmds.file(target,force=True,type='FBX export',exportSelected=True)
 result={'success':True,'file':target,'vertices':cmds.polyEvaluate(combined,vertex=True),'parts':len(parts),'materials':['Linen','IvoryCloth','DarkCord']}
except Exception:result={'success':False,'error':traceback.format_exc()}
(out/'ArabianOutfitReport.json').write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)
try:maya.standalone.uninitialize()
except Exception:pass
