import unreal,pathlib,json,random,math
root=pathlib.Path(unreal.Paths.project_dir());actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);reg=unreal.AssetRegistryHelpers.get_asset_registry();rng=random.Random(523299)
for a in actors.get_all_level_actors():
 if 'AR_NaturalArabian' in [str(t) for t in a.tags]:actors.destroy_actor(a)
cls=unreal.EditorAssetLibrary.load_blueprint_class('/Game/ArabianRunner/Environment/BP_DenseInstances')
allassets=reg.get_assets_by_path('/Game/MOUT_Arabian',recursive=True)
meshes=[a for a in allassets if str(a.asset_class_path.asset_name)=='StaticMesh']
palms=[a for a in meshes if '/PalmTrees/' in str(a.package_name)]
shrubs=[a for a in meshes if any(k in str(a.package_name) for k in ['/DesertBush/','/DesertShrub/']) and 'Bare' not in str(a.asset_name)]
trees=[a for a in meshes if '/DesertTree/' in str(a.package_name)]
if not palms or not shrubs:raise RuntimeError('Arabian foliage import is incomplete')
def h(x,y):
 w=1-math.exp(-max(0,abs(y)-550)**2/6500000)
 return w*(310+180*math.sin(x/4100+y/3200)+150*math.sin(y/2000-x/6300)+90*math.cos(x/1800+y/2600))
groups={}
def group(data):
 path=str(data.package_name)
 if path not in groups:
  m=data.get_asset();a=actors.spawn_actor_from_class(cls,unreal.Vector());a.set_actor_label('Natural '+m.get_name());a.tags=['AR_NaturalArabian'];a.set_folder_path('Natural Arabian World/Vegetation and Props')
  c=a.get_component_by_class(unreal.InstancedStaticMeshComponent);c.set_static_mesh(m);c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
  c.set_cull_distances(9000 if 'Shrub' in path else 18000,18000 if 'Shrub' in path else 45000)
  b=m.get_bounds();groups[path]=(c,b)
 return groups[path]
planted=0
layout=json.loads((root/'Saved'/'NaturalPlantLayout.json').read_text())
for x,y,oldsize in layout:
 if oldsize>650:
  data=rng.choice(palms);size=rng.uniform(1400,3200)
 elif oldsize>210:
  data=rng.choice(trees+palms);size=rng.uniform(300,850)
 else:
  data=rng.choice(shrubs);size=max(20,min(190,oldsize*rng.uniform(.8,1.25)))
 c,b=group(data);s=size/max(1,b.box_extent.z*2);z=h(x,y)-(b.origin.z-b.box_extent.z)*s
 c.add_instance(unreal.Transform(location=unreal.Vector(x,y,z),rotation=unreal.Rotator(pitch=rng.uniform(-4,4),yaw=rng.uniform(-180,180),roll=rng.uniform(-3,3)),scale=unreal.Vector(s*rng.uniform(.8,1.15),s,s)),world_space=True);planted+=1
# Real authored Arabian courtyard buildings with varied heights and setbacks.
built=0
for i in range(22):
 n=1+i%10;path='/Game/MOUT_Arabian/Blueprints/Buildings/BP_ArabianBuilding_%02d'%n
 bp=unreal.EditorAssetLibrary.load_blueprint_class(path)
 if not bp:continue
 x=1000+i*1700+rng.uniform(-700,700);y=(-1 if i%2 else 1)*rng.uniform(1900,4200)
 a=actors.spawn_actor_from_class(bp,unreal.Vector(x,y,h(x,y)));a.set_actor_label('Arabian courtyard building %02d'%i);a.tags=['AR_NaturalArabian'];a.set_folder_path('Natural Arabian World/Buildings')
 a.set_actor_rotation(unreal.Rotator(yaw=rng.choice([0,90,180,270])+rng.uniform(-8,8)),False)
 origin,ext=a.get_actor_bounds(False);scale=rng.uniform(650,1200)/max(1,ext.z*2)
 a.set_actor_scale3d(unreal.Vector(scale,scale,scale));a.set_actor_location(unreal.Vector(x,y,h(x,y)-(origin.z-ext.z-h(x,y))*scale),False,False)
 built+=1
props=[a for a in meshes if any(w in str(a.package_name) for w in ['/CeramicPots/','/MarketStall/','/Benches/','/Lanterns/','/PlantPots/','/HangingLamps/'])]
propcount=0
for data in props:
 c,b=group(data)
 for i in range(14):
  x=1100+(i%11)*3200+rng.uniform(-600,600);y=rng.choice([-1,1])*rng.uniform(850,1700);s=rng.uniform(.78,1.25)
  z=h(x,y)-(b.origin.z-b.box_extent.z)*s
  if 'Hanging' in str(data.package_name):z+=270
  c.add_instance(unreal.Transform(location=unreal.Vector(x,y,z),rotation=unreal.Rotator(yaw=rng.uniform(-180,180)),scale=unreal.Vector(s,s,s)),world_space=True);propcount+=1
actors.clear_actor_selection_set();saved=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level();unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
AR_RESULT={'saved':saved,'natural_plant_instances':planted,'arabian_buildings':built,'market_prop_instances':propcount,'foliage_variants':len(palms)+len(shrubs)+len(trees),'glow_lights_remaining':sum(1 for a in actors.get_all_level_actors() if a.get_actor_label().startswith('Bioluminescent grove light'))}
(root/'Saved'/'NaturalArabianScene.json').write_text(json.dumps(AR_RESULT,indent=2))