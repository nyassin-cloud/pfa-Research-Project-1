"""Model discrete, articulated trap props; export each moving part separately."""
import maya.standalone,math,pathlib,json,traceback
maya.standalone.initialize(name='python')
from maya import cmds,mel
from maya.api import OpenMaya as om
out=pathlib.Path('E:/ArabianRunner/SourceAssets/Traps');out.mkdir(exist_ok=True);report={}
try:
 cmds.upAxis(axis='z',rotateView=True);cmds.loadPlugin('fbxmaya',quiet=True)
 for name in ['Sandstone','Iron','Bronze','Timber','WarningOchre']:
  mat=cmds.shadingNode('lambert',asShader=True,name=name);sg=cmds.sets(renderable=True,noSurfaceShader=True,empty=True,name=name+'SG');cmds.connectAttr(mat+'.outColor',sg+'.surfaceShader')
 pieces=[]
 def assign(n,mat):cmds.sets(n,edit=True,forceElement=mat+'SG');pieces.append(n);return n
 def box(pos,size,mat='Sandstone',bevel=1.5):
  n=cmds.polyCube(width=size[0],height=size[1],depth=size[2],constructionHistory=False)[0];cmds.xform(n,ws=True,t=pos)
  if bevel:cmds.polyBevel3(n+'.e[*]',fraction=False,offset=bevel,segments=3,constructionHistory=False)
  return assign(n,mat)
 def cylinder(pos,r,h,mat='Iron',axis=(0,0,1),sides=20):
  n=cmds.polyCylinder(radius=r,height=h,axis=axis,subdivisionsX=sides,subdivisionsY=1,constructionHistory=False)[0];cmds.xform(n,ws=True,t=pos);return assign(n,mat)
 def ring(pos,r,tube,mat='Bronze',axis=(1,0,0)):
  n=cmds.polyTorus(radius=r,sectionRadius=tube,axis=axis,subdivisionsX=24,subdivisionsY=6,constructionHistory=False)[0];cmds.xform(n,ws=True,t=pos);return assign(n,mat)
 def extrude_polygon(yz,depth,x=0,mat='Iron'):
  verts=[om.MPoint(x+dx,y,z) for dx in [-depth/2,depth/2] for y,z in yz];n=len(yz);counts=[n,n]+[4]*n;indices=list(reversed(range(n)))+list(range(n,n*2))
  for i in range(n):indices.extend([i,(i+1)%n,(i+1)%n+n,i+n])
  obj=om.MFnMesh().create(verts,counts,indices);p=om.MFnDagNode(obj).fullPathName();node=p if cmds.nodeType(p)=='transform' else cmds.listRelatives(p,parent=True,fullPath=True)[0]
  return assign(node,mat)
 def save(name):
  global pieces
  mesh=cmds.polyUnite(pieces,constructionHistory=False,mergeUVSets=1)[0] if len(pieces)>1 else pieces[0];mesh=cmds.rename(mesh,name)
  cmds.polyAutoProjection(mesh,layoutMethod=1,scaleMode=1,constructionHistory=False);cmds.polySoftEdge(mesh,angle=55,constructionHistory=False);cmds.makeIdentity(mesh,apply=True,t=True,r=True,s=True);cmds.xform(mesh,ws=True,pivots=(0,0,0));cmds.select(mesh,replace=True)
  mel.eval('FBXExportUpAxis z');cmds.file(str(out/(name+'.fbx')),force=True,type='FBX export',exportSelected=True)
  report[name]={'triangles':cmds.polyEvaluate(mesh,triangle=True),'bounds':cmds.exactWorldBoundingBox(mesh)};cmds.delete(mesh);pieces=[]
 def stone_frame(height):
  for side in [-1,1]:
   for i in range(7):box((0,side*111,20+i*(height-80)/7),(126,27,(height-80)/7-1.6),bevel=1.2)
   box((0,side*111,9),(150,36,18));box((0,side*111,height-58),(145,39,20))
  # Rounded pointed arch, with individually fitted voussoirs and bronze keystone.
  base=height-65
  for i in range(13):
   a=i*math.pi/13+.009;b=(i+1)*math.pi/13-.009
   poly=[(math.cos(t)*r,base+math.sin(t)*65) for r,ts in [(98,[a,b]),(125,[b,a])] for t in ts]
   extrude_polygon(poly,100,mat='Sandstone')
  box((-54,0,height-5),(10,32,26),'Bronze',2)
 # Retracting spikes and a separate decorated stone cassette.
 box((0,0,7),(240,232,14),bevel=3)
 for side in [-1,1]:box((0,side*111,14),(234,9,12),'Bronze',1)
 for x in [-80,0,80]:
  for y in [-76,-38,0,38,76]:
   box((x,y,15),(27,25,3),'Iron',1)
   for dx in [-9,9]:cylinder((x+dx,y,17),2,2,'Bronze',sides=8)
 save('SM_Trap_SpikeCassette')
 for x in [-80,0,80]:
  for y in [-76,-38,0,38,76]:
   n=cmds.polyCone(radius=9,height=98,axis=(0,0,1),subdivisionsX=5,constructionHistory=False)[0];cmds.xform(n,ws=True,t=(x,y,58));assign(n,'Iron');cylinder((x,y,9),11,12,'Bronze')
 save('SM_Trap_RetractingSpikes')
 # Counterweighted portcullis: frame, pulleys, chains and descending panel.
 stone_frame(360)
 for side in [-1,1]:
  ring((0,side*82,318),16,3,axis=(1,0,0));cylinder((0,side*82,318),5,115,'Iron',axis=(1,0,0))
  for j in range(12):ring((side*20,side*82,300-j*12),5,1.3,axis=(1,0,0) if j%2 else (0,1,0))
  box((62,side*104,100),(40,27,75),'Sandstone',4)
 save('SM_Trap_CounterweightFrame')
 for y in [-84,-56,-28,0,28,56,84]:
  box((0,y,62),(32,19,118),'Timber',1.2)
  for z in [13,106]:cylinder((-18,y,z),3,4,'Bronze',axis=(1,0,0),sides=10)
 for z in [12,108]:box((-19,0,z),(9,185,15),'Iron',1)
 box((-25,0,60),(7,34,34),'Bronze',3)
 save('SM_Trap_DropGate')
 # Crescent pendulum suspended inside an ornate stone portal.
 stone_frame(440);cylinder((0,0,416),13,130,'Bronze',axis=(1,0,0));ring((-68,0,416),23,4)
 for side in [-1,1]:box((0,side*111,155),(136,33,14),'Bronze',1)
 save('SM_Trap_PendulumPortal')
 cylinder((0,0,-135),4,270,'Iron');ring((0,0,-241),15,3)
 poly=[]
 for r,ts in [(72,[math.pi+i*math.pi/32 for i in range(33)]),(50,[2*math.pi-i*math.pi/32 for i in range(33)])]:
  poly.extend([(math.cos(a)*r,-258+math.sin(a)*r) for a in ts])
 extrude_polygon(poly,17,mat='Iron');cylinder((0,0,-263),14,24,'Bronze',axis=(1,0,0));ring((-14,0,-263),20,2)
 save('SM_Trap_CrescentPendulum')
 # Two inward-pointing dart barrels and their warning plate.
 for side in [-1,1]:
  for z in [18,52,86]:box((0,side*105,z),(105,32,32),'Sandstone',1.5)
  box((0,side*105,108),(115,43,15),'Bronze',2)
  cylinder((0,side*93,99),13,80,'Bronze',axis=(1,0,0));cylinder((-42,side*93,99),8,4,'Iron',axis=(1,0,0));ring((-45,side*93,99),12,2)
  ring((12,side*107,123),16,3,axis=(0,1,0))
 save('SM_Trap_DartBattery')
 box((0,0,1.5),(170,205,3),'Iron',1)
 for side in [-1,1]:box((0,side*98,4),(165,8,4),'Bronze',.5)
 for x in [-45,0,45]:
  a=box((x,0,5),(28,90,4),'WarningOchre',.5);cmds.rotate(0,0,30,a,relative=True)
 save('SM_Trap_WarningPlate')
 for y in [-34,34]:
  cylinder((0,y,0),2.2,95,'Timber',axis=(1,0,0),sides=8)
  # Cast iron point at the leading (negative X) end.
  n=cmds.polyCone(radius=7,height=24,axis=(-1,0,0),subdivisionsX=4,constructionHistory=False)[0];cmds.xform(n,ws=True,t=(-58,y,0));assign(n,'Iron')
  for a in [0,90]:
   f=box((34,y,0),(24,15,1.5),'Bronze',0);cmds.rotate(a,0,0,f,relative=True)
 save('SM_Trap_DartVolley')
 report={'success':True,'assets':report}
except Exception:report={'success':False,'error':traceback.format_exc(),'assets':report}
(out/'TrapModelReport.json').write_text(json.dumps(report,indent=2));print(json.dumps(report),flush=True)
try:maya.standalone.uninitialize()
except Exception:pass
