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
# Import the genuinely free Fab mushroom FBX downloaded through Epic Launcher.
source=pathlib.Path('C:/Users/free/Downloads/VaultCache/Mushroom_on_Tree_Baked_Lighting_Map-ecea053a/fbx/source/Mushroom on Tree.fbx')
imported=[]
if source.exists():
 task=unreal.AssetImportTask();task.filename=str(source);task.destination_path='/Game/ArabianRunner/Fab/MushroomOnTree';task.automated=True;task.replace_existing=False;task.save=True
 ui=unreal.FbxImportUI();ui.import_mesh=True;ui.import_as_skeletal=False;ui.import_materials=True;ui.import_textures=True;ui.static_mesh_import_data.set_editor_property('combine_meshes',True);task.options=ui
 unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);imported=list(task.imported_object_paths)
 for path in imported:
  mesh=unreal.load_asset(path)
  if not isinstance(mesh,unreal.StaticMesh):continue
  b=mesh.get_bounds();extent=max(b.box_extent.x,b.box_extent.y,b.box_extent.z)*2
  a=actors.spawn_actor_from_class(cls,unreal.Vector());a.tags=['AR_BazaarDressing'];a.set_actor_label('Fab golden fungi '+mesh.get_name());a.set_folder_path('Titan Fungi/Fab mushrooms')
  c=a.get_component_by_class(unreal.InstancedStaticMeshComponent);c.set_static_mesh(mesh);c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION);c.set_cull_distances(20000,50000)
  for i in range(130):
   cx,cy=rng.choice(centers);x=cx+rng.uniform(-1300,1300);y=cy+rng.choice([-1,1])*rng.uniform(300,1000)
   if abs(y)<700:y=math.copysign(700,y)
   size=rng.uniform(150,650) if i>12 else rng.uniform(1500,3500);s=size/max(1,extent)
   z=h(x,y)-(b.origin.z-b.box_extent.z)*s
   c.add_instance(unreal.Transform(location=unreal.Vector(x,y,z),rotation=unreal.Rotator(yaw=rng.uniform(-180,180)),scale=unreal.Vector(s,s,s)),world_space=True)
actors.clear_actor_selection_set();saved=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level();unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
AR_RESULT={'saved':saved,'bazaar_mesh_variants':variants,'bazaar_instances':count,'free_fab_mushroom_imported':imported}
(root/'Saved'/'BazaarDressing.json').write_text(json.dumps(AR_RESULT,indent=2))