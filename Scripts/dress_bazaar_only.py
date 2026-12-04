import unreal,pathlib,json,random,math
root=pathlib.Path(unreal.Paths.project_dir());actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);rng=random.Random(435232)
for a in actors.get_all_level_actors():
 if 'AR_BazaarDressing' in [str(t) for t in a.tags]:actors.destroy_actor(a)
cls=unreal.EditorAssetLibrary.load_blueprint_class('/Game/ArabianRunner/Environment/BP_DenseInstances')
reg=unreal.AssetRegistryHelpers.get_asset_registry()
assets=[a for a in reg.get_assets_by_path('/Game/Scene_Bazaar_Vol1/Assets',recursive=True) if str(a.asset_class_path.asset_name)=='StaticMesh']
def h(x,y):
 w=1-math.exp(-max(0,abs(y)-550)**2/6500000)
 return w*(310+180*math.sin(x/4100+y/3200)+150*math.sin(y/2000-x/6300)+90*math.cos(x/1800+y/2600))
centers=[(1200,-1200),(3700,1400),(7200,-1700),(11000,1600),(16000,-2200),(22000,1900),(29000,-1800),(36000,2300)]
count=0;variants=0
for data in assets:
 mesh=data.get_asset();name=mesh.get_name();wall='Building_Wall' in name
 a=actors.spawn_actor_from_class(cls,unreal.Vector());a.tags=['AR_BazaarDressing'];a.set_actor_label(('Arabian masonry ' if wall else 'Bazaar details ')+name);a.set_folder_path('Arabian Bazaar/'+('Masonry' if wall else 'Market props'))
 c=a.get_component_by_class(unreal.InstancedStaticMeshComponent);c.set_static_mesh(mesh);c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION);c.set_cull_distances(16000,43000)
 b=mesh.get_bounds()
 for i in range(24 if wall else 20):
  cx,cy=centers[i%len(centers)]
  if wall:
   x=cx+rng.choice([-700,700]);y=cy+math.copysign(700,cy)+rng.uniform(-300,300)
   scale=rng.uniform(500,850)/max(1,b.box_extent.z*2);yaw=rng.choice([0,90,180,270])
  else:
   x=cx+rng.gauss(0,530);y=cy+rng.gauss(0,270);scale=rng.uniform(.72,1.3);yaw=rng.uniform(-180,180)
   if abs(y)<660:y=math.copysign(660+abs(y)*.2,y)
  z=h(x,y)-(b.origin.z-b.box_extent.z)*scale
  if 'Hanging_Fabric' in name or 'Cloth_' in name:z+=rng.uniform(280,450)
  c.add_instance(unreal.Transform(location=unreal.Vector(x,y,z),rotation=unreal.Rotator(yaw=yaw),scale=unreal.Vector(scale,scale,scale)),world_space=True);count+=1
 variants+=1
actors.clear_actor_selection_set()
saved=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
AR_RESULT={'saved':saved,'bazaar_mesh_variants':variants,'bazaar_instances':count,'heavy_fbx_import_disabled':True}
(root/'Saved'/'BazaarDressing.json').write_text(json.dumps(AR_RESULT,indent=2))