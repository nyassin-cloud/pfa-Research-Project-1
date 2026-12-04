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
  start=om.MVector(*cmds.xform('upperarm_'+suffix,q=True,ws=True,t=True));elbow=om.MVector(*cmds.xform('lowerarm_'+suffix,q=True,ws=True,t=True));end=om.MVector(*cmds.xform('hand_'+suffix,q=True,ws=True,t=True));rows=[]
  for j in range(25):
   t=j/24
   if t<.5:center=start+(elbow-start)*(t*2);axis=(elbow-start).normal()
   else:center=elbow+(end-elbow)*((t-.5)*2);axis=(end-elbow).normal()
   u=axis^om.MVector(0,0,1);u.normalize();v=axis^u
   radius=10.2*(1-t)+5.8*t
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
  else:
   # Assign garment anatomy explicitly: the original torso was removed by the
   # MetaHuman clothing mask, so nearest-surface transfer bound shoulders to arms.
   count=cmds.polyEvaluate(node,vertex=True)
   for vi in range(count):
    point=om.MVector(*cmds.pointPosition(node+'.vtx[%d]'%vi,world=True))
    weights=[]
    if 'Sleeve' in node:
     side='l' if node.endswith('_l') else 'r'
     upper=om.MVector(*cmds.xform('upperarm_'+side,q=True,ws=True,t=True));elbow=om.MVector(*cmds.xform('lowerarm_'+side,q=True,ws=True,t=True));hand=om.MVector(*cmds.xform('hand_'+side,q=True,ws=True,t=True))
     axis=hand-upper;t=max(0,min(1,((point-upper)*axis)/(axis*axis)))
     bend=max(0,min(1,(t-.34)/.32));cuff=max(0,min(.25,(t-.88)*2))
     weights=[('upperarm_'+side,1-bend),('lowerarm_'+side,bend-cuff),('hand_'+side,cuff)]
    elif 'Sash' in node:weights=[('pelvis',.8),('spine_01',.2)]
    elif point.y>=130:weights=[('spine_05',.8),('spine_04',.2)]
    elif point.y>=115:
     t=(point.y-115)/15;weights=[('spine_04',t),('spine_02',1-t)]
    elif point.y>=97:
     t=(point.y-97)/18;weights=[('spine_02',t),('pelvis',1-t)]
    else:
     left=max(0,min(1,.5+point.x/35));leg=.3*max(0,min(1,(97-point.y)/30))
     weights=[('pelvis',1-leg),('thigh_l',leg*left),('thigh_r',leg*(1-left))]
    cmds.skinPercent(sk,node+'.vtx[%d]'%vi,transformValue=weights,zeroRemainingInfluences=True,normalize=True)
  skins.append(sk)
 # Combine preserves material regions and all skin influences.
 combined=cmds.polyUniteSkinned(parts,constructionHistory=False,mergeUVSets=1)[0];combined=cmds.rename(combined,'SK_ArabianExplorer_Outfit')
 root=next(j for j in cmds.ls(type='joint',long=True) if not cmds.listRelatives(j,parent=True,type='joint'))
 cmds.select([root,combined],replace=True);target=str(out/'SK_ArabianExplorer_Outfit_Fitted.fbx');cmds.file(target,force=True,type='FBX export',exportSelected=True)
 # Export a separate, reversible body mesh with only uncovered hands and feet.
 from maya.api import OpenMayaAnim as oma
 selection=om.MSelectionList();selection.add(body);body_dag=selection.getDagPath(0)
 skin_selection=om.MSelectionList();skin_selection.add(source_skin);skin_obj=skin_selection.getDependNode(0);fnskin=oma.MFnSkinCluster(skin_obj)
 vertex_comp=om.MFnSingleIndexedComponent().create(om.MFn.kMeshVertComponent);om.MFnSingleIndexedComponent(vertex_comp).addElements(range(cmds.polyEvaluate(body,vertex=True)))
 values,ninf=fnskin.getWeights(body_dag,vertex_comp);names=[p.partialPathName().split('|')[-1].lower() for p in fnskin.influenceObjects()]
 hand_indices=[i for i,n in enumerate(names) if any(k in n for k in ['hand_','thumb_','index_','middle_','ring_','pinky_'])]
 points=om.MFnMesh(body_dag).getPoints(om.MSpace.kWorld);keep=[]
 for vi,point in enumerate(points):keep.append(point.y<13 or sum(values[vi*ninf+i] for i in hand_indices)>.68)
 faces=[];it=om.MItMeshPolygon(body_dag)
 while not it.isDone():
  if not any(keep[v] for v in it.getVertices()):faces.append(it.index())
  it.next()
 body_transform=cmds.listRelatives(body,parent=True,fullPath=True)[0]
 masked_transform=cmds.duplicate(body_transform,name='SK_Explorer_UncoveredBody',returnRootsOnly=True)[0]
 cmds.delete(masked_transform,constructionHistory=True)
 cmds.delete([masked_transform+'.f[%d]'%f for f in faces])
 cmds.delete(masked_transform,constructionHistory=True)
 masked_skin=cmds.skinCluster(joints,masked_transform,toSelectedBones=True,maximumInfluences=4,normalizeWeights=1)[0]
 cmds.copySkinWeights(sourceSkin=source_skin,destinationSkin=masked_skin,noMirror=True,surfaceAssociation='closestPoint',influenceAssociation=['name'],normalize=True)
 cmds.select([root,masked_transform],replace=True);masked=str(out/'SK_Explorer_UncoveredBody.fbx');cmds.file(masked,force=True,type='FBX export',exportSelected=True)
 result={'success':True,'file':target,'masked_body':masked,'removed_covered_faces':len(faces),'vertices':cmds.polyEvaluate(combined,vertex=True),'parts':len(parts),'materials':['Linen','IvoryCloth','DarkCord']}
except Exception:result={'success':False,'error':traceback.format_exc()}
(out/'OutfitFitReport.json').write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)
try:maya.standalone.uninitialize()
except Exception:pass
