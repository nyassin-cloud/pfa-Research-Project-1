import unreal,math,random,pathlib,json
root=pathlib.Path(unreal.Paths.project_dir());actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);rng=random.Random(9925232)
for a in actors.get_all_level_actors():
 if 'AR_TitanFungi' in [str(t) for t in a.tags]:actors.destroy_actor(a)
cls=unreal.EditorAssetLibrary.load_blueprint_class('/Game/ArabianRunner/Environment/BP_DenseInstances')
def h(x,y):
 w=1-math.exp(-max(0,abs(y)-550)**2/6500000)
 return w*(310+180*math.sin(x/4100+y/3200)+150*math.sin(y/2000-x/6300)+90*math.cos(x/1800+y/2600))
def group(path,label):
 mesh=unreal.load_asset(path)
 a=actors.spawn_actor_from_class(cls,unreal.Vector());a.set_actor_label(label);a.tags=['AR_TitanFungi'];a.set_folder_path('Titan Fungi/'+label)
 c=a.get_component_by_class(unreal.InstancedStaticMeshComponent);c.set_static_mesh(mesh);c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION);c.set_cull_distances(35000,60000)
 b=mesh.get_bounds();return c,b,max(b.box_extent.x,b.box_extent.y,b.box_extent.z)*2
def add(c,b,extent,x,y,size):
 sc=size/max(1,extent);z=h(x,y)-(b.origin.z-b.box_extent.z)*sc-size*.025
 c.add_instance(unreal.Transform(location=unreal.Vector(x,y,z),rotation=unreal.Rotator(pitch=rng.uniform(-7,7),yaw=rng.uniform(-180,180),roll=rng.uniform(-7,7)),scale=unreal.Vector(sc*rng.uniform(.85,1.15),sc,sc*rng.uniform(.9,1.2))),world_space=True)
path='/Game/Plants/Geometries/SM_asset_205'
c,b,e=group(path,'Colossal yellow mushroom canopy')
# Near silhouettes frame the opening; increasingly tall colonies layer the horizon.
for x,y,size in [(2200,-2200,3100),(4200,2400,3800),(7200,-3200,5100),(10000,3500,6400),(15500,-3800,7200),(21500,4100,8400)]:add(c,b,e,x,y,size)
for i in range(78):
 x=rng.uniform(-1500,46000);y=rng.choice([-1,1])*rng.uniform(1900,13500)
 add(c,b,e,x,y,rng.uniform(1600,6700))
hero=84
colonies=[(rng.uniform(-2200,46000),rng.choice([-1,1])*rng.uniform(850,12000),rng.uniform(160,900)) for i in range(190)]
mid=0;small=0
for n in ['205','225','229']:
 c,b,e=group('/Game/Plants/Geometries/SM_asset_'+n,'Dense fungal colonies '+n)
 for cx,cy,r in colonies:
  for i in range(rng.randint(12,23)):
   x=cx+rng.gauss(0,r);y=cy+rng.gauss(0,r*.65)
   if abs(y)<650:continue
   size=rng.uniform(220,800) if i<2 else rng.uniform(20,165)
   add(c,b,e,x,y,size)
   if i<2:mid+=1
   else:small+=1
# Real scanned bones enlarged into ancient skeletal remains.
reg=unreal.AssetRegistryHelpers.get_asset_registry()
bones=[]
for a in reg.get_assets_by_path('/Game/Fab/Animal_Carcasses_Pack',recursive=True):
 name=str(a.asset_name).lower()
 if str(a.asset_class_path.asset_name)=='StaticMesh' and any(w in name for w in ['skull','rips','spine','horn','jaw','hip']):bones.append(a)
placed=0
for asset in bones[:14]:
 c,b,e=group(str(asset.package_name),'Ancient titan remains '+str(asset.asset_name))
 for i in range(4):
  x=rng.uniform(0,42000);y=rng.choice([-1,1])*rng.uniform(1200,7800)
  add(c,b,e,x,y,rng.uniform(450,2400));placed+=1
# Cyan light pools punctuate the cool shadows beneath the amber canopies.
for i in range(14):
 x=i*2750+rng.uniform(-500,500);y=rng.choice([-1,1])*rng.uniform(800,1800)
 a=actors.spawn_actor_from_class(unreal.PointLight,unreal.Vector(x,y,h(x,y)+160));a.tags=['AR_TitanFungi'];a.set_actor_label('Bioluminescent grove light %02d'%i);a.set_folder_path('Titan Fungi/Light pools')
 c=a.get_component_by_class(unreal.PointLightComponent);c.set_editor_property('intensity',5500);c.set_editor_property('attenuation_radius',1800);c.set_editor_property('cast_shadows',False);c.set_light_color(unreal.LinearColor(.025,.65,1,1))
actors.clear_actor_selection_set();saved=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level();unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
AR_RESULT={'saved':saved,'colossal_fungi':hero,'mid_height_fungi':mid,'ground_fungi':small,'giant_bones':placed,'bone_mesh_variants':len(bones),'light_pools':14}
(root/'Saved'/'TitanFungiDressing.json').write_text(json.dumps(AR_RESULT,indent=2))