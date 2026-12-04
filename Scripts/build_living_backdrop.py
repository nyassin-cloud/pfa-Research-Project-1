import unreal,random,math,pathlib,json
root=pathlib.Path(unreal.Paths.project_dir()); actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);rng=random.Random(523208)
for a in actors.get_all_level_actors():
 if 'AR_LivingBackdrop' in [str(t) for t in a.tags]:actors.destroy_actor(a)
def height(x,y):
 w=1-math.exp(-max(0,abs(y)-550)**2/6500000)
 return w*(310+180*math.sin(x/4100+y/3200)+150*math.sin(y/2000-x/6300)+90*math.cos(x/1800+y/2600))+3*math.sin(x/250)*math.exp(-abs(y)/700)
def mark(a,label):
 a.set_actor_label(label);a.tags=['AR_LivingBackdrop'];a.set_folder_path('Living Fantasy World/'+label.split(' ')[0]);return a
def skeletal(path,label,x,y,size,z=None,animation=None):
 mesh=unreal.load_asset(path)
 if not mesh:raise RuntimeError('Missing '+path)
 a=mark(actors.spawn_actor_from_class(unreal.SkeletalMeshActor,unreal.Vector()),label)
 c=a.get_component_by_class(unreal.SkeletalMeshComponent);c.set_skeletal_mesh_asset(mesh)
 origin,ext,radius=unreal.SystemLibrary.get_component_bounds(c)
 scale=size/max(1,ext.z*2)
 a.set_actor_scale3d(unreal.Vector(scale,scale,scale))
 bottom=origin.z-ext.z
 a.set_actor_location(unreal.Vector(x,y,(height(x,y) if z is None else z)-bottom*scale),False,False)
 a.set_actor_rotation(unreal.Rotator(yaw=rng.uniform(-180,180)),False)
 c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
 if animation:c.play_animation(animation,True)
 return a,c
def static(path,label,x,y,size):
 mesh=unreal.load_asset(path);b=mesh.get_bounds();scale=size/max(1,b.box_extent.z*2)
 a=mark(actors.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(x,y,height(x,y)-(b.origin.z-b.box_extent.z)*scale)),label)
 c=a.static_mesh_component;c.set_static_mesh(mesh);c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
 a.set_actor_scale3d(unreal.Vector(scale*rng.uniform(.85,1.15),scale,scale));a.set_actor_rotation(unreal.Rotator(yaw=rng.uniform(-180,180)),False)
 return a
# Canopies frame the corridor rather than line it like street trees.
for i in range(34):
 x=rng.uniform(-1800,39000);y=rng.choice([-1,1])*rng.uniform(1800,9000)
 skeletal('/Game/Megaplant_Library/Tree_Ginkgo/Tree_Ginkgo_01/Tree_Ginkgo_01_'+rng.choice(['A','B']),'Canopy %02d'%i,x,y,rng.uniform(1900,4800))
for i in range(12):
 skeletal('/Game/Megaplant_Library/Tree_Dead_Pine/Tree_Dead_Pine_01/Tree_Dead_Pine_A','Ancient trunk %02d'%i,rng.uniform(2000,38000),rng.choice([-1,1])*rng.uniform(2800,10000),rng.uniform(1300,2900))
houses=['/Game/Fab/Abandoned_House/abandoned_house/StaticMeshes/abandoned_house','/Game/Fab/Rustic_Medieval_Cliffside_House/GLB_Unique_Village_House_with_Stone_Fireplace/StaticMeshes/GLB_Unique_Village_House_with_Stone_Fireplace']
for i in range(14):
 x=rng.choice([7000,16000,27000])+rng.uniform(-1900,1900);y=rng.choice([-1,1])*rng.uniform(2400,7000)
 static(houses[i%2],'Settlement dwelling %02d'%i,x,y,rng.uniform(650,1450))
 if i%2==0:static('/Game/ArabianRunner/Environment/SM_WeatheredGateway','Sandstone courtyard %02d'%i,x-800,y,rng.uniform(500,900))
deer='/Game/Wildlife/Deer/Deer_Rig/SkeletalMeshes/'
idle=unreal.load_asset(deer+'Deer_RigDeerIdle')
for i in range(9):
 cx,cy=rng.choice([(6500,2700),(14000,-3100),(25000,2900)])
 a,c=skeletal(deer+'Deer_Rig','Grazing wildlife %02d'%i,cx+rng.uniform(-600,600),cy+rng.uniform(-500,500),rng.uniform(130,185),animation=idle)
 c.set_editor_property('global_anim_rate_scale',rng.uniform(.75,1.2))
reg=unreal.AssetRegistryHelpers.get_asset_registry()
bird_assets=reg.get_assets_by_path('/Game/Fab/Birds/scene/SkeletalMeshes')
birds=[a.get_asset() for a in bird_assets if str(a.asset_class_path.asset_name)=='SkeletalMesh']
anims=[a.get_asset() for a in bird_assets if str(a.asset_class_path.asset_name)=='AnimSequence']
for i in range(18):
 bird=rng.choice(birds);skeleton=bird.get_editor_property('skeleton')
 anim=next((a for a in anims if a.get_editor_property('skeleton')==skeleton),None)
 a,c=skeletal(bird.get_path_name(),'Sky wildlife %02d'%i,rng.uniform(5000,30000),rng.uniform(-7000,7000),rng.uniform(75,140),z=rng.uniform(2800,6500),animation=anim)
# Replace the evenly distributed large plant layer with mixed size colonies.
plant_centers=[(rng.uniform(-1800,39000),rng.choice([-1,1])*rng.uniform(850,6000),rng.uniform(180,800)) for i in range(85)]
changed=0
for a in actors.get_all_level_actors():
 if 'AR_DenseDressing' not in [str(t) for t in a.tags] or not a.get_actor_label().startswith('Vegetation'):continue
 c=a.get_component_by_class(unreal.InstancedStaticMeshComponent);b=c.get_editor_property('static_mesh').get_bounds();extent=max(b.box_extent.x,b.box_extent.y,b.box_extent.z)*2
 for i in range(c.get_instance_count()):
  cx,cy,spread=rng.choice(plant_centers);x=cx+rng.gauss(0,spread);y=cy+rng.gauss(0,spread*.6)
  if abs(y)<650:y=math.copysign(650+abs(y)*.2,y)
  size=min(650,max(20,rng.lognormvariate(math.log(105),.7)))
  sc=size/extent;z=height(x,y)-(b.origin.z-b.box_extent.z)*sc
  t=unreal.Transform(location=unreal.Vector(x,y,z),rotation=unreal.Rotator(pitch=rng.uniform(-10,10),yaw=rng.uniform(-180,180),roll=rng.uniform(-5,5)),scale=unreal.Vector(sc*rng.uniform(.75,1.2),sc,sc))
  c.update_instance_transform(i,t,world_space=True,mark_render_state_dirty=i==c.get_instance_count()-1,teleport=True);changed+=1
# Cool twilight, preserving amber architecture and readable shadows.
for a in actors.get_all_level_actors():
 if isinstance(a,unreal.DirectionalLight):
  a.set_actor_rotation(unreal.Rotator(pitch=-6,yaw=-35),False)
  c=a.get_component_by_class(unreal.DirectionalLightComponent);c.set_editor_property('intensity',1.8);c.set_light_color(unreal.LinearColor(.57,.65,1,1))
 if isinstance(a,unreal.SkyLight):
  c=a.get_component_by_class(unreal.SkyLightComponent);c.set_editor_property('intensity',2.1);c.set_light_color(unreal.LinearColor(.40,.55,1,1))
actors.clear_actor_selection_set()
saved=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level();unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
AR_RESULT={'saved':saved,'canopy_trees':34,'ancient_trunks':12,'dwellings':14,'courtyard_gateways':7,'deer':9,'birds':18,'large_plants_redistributed':changed}
(root/'Saved'/'LivingBackdrop.json').write_text(json.dumps(AR_RESULT,indent=2))