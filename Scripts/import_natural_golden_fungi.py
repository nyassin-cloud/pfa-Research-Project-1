import unreal,pathlib,json,random,math
root=pathlib.Path(unreal.Paths.project_dir());lib=unreal.MaterialEditingLibrary;tools=unreal.AssetToolsHelpers.get_asset_tools()
base=pathlib.Path('E:/ArabianRunner/SourceAssets/FabCache/Mushroom_on_Tree_Baked_Lighting_Map-ecea053a/fbx')
task=unreal.AssetImportTask();task.filename='E:/ArabianRunner/SourceAssets/OptimizedFungi/SM_GoldenFungi_Optimized.fbx';task.destination_path='/Game/ArabianRunner/Environment/GoldenFungi';task.automated=True;task.replace_existing=True;task.save=True
ui=unreal.FbxImportUI();ui.import_mesh=True;ui.import_as_skeletal=False;ui.import_materials=False;ui.import_textures=False
ui.static_mesh_import_data.set_editor_property('combine_meshes',True);ui.static_mesh_import_data.set_editor_property('build_nanite',False);ui.static_mesh_import_data.set_editor_property('auto_generate_collision',False);ui.static_mesh_import_data.set_editor_property('generate_lightmap_u_vs',False);task.options=ui
tools.import_asset_tasks([task]);meshes=[unreal.load_asset(p) for p in task.imported_object_paths];mesh=next((m for m in meshes if isinstance(m,unreal.StaticMesh)),None)
if not mesh:raise RuntimeError('Golden fungi mesh import failed')
# Baked photographic surface maps supplied by the free Fab asset.
textures=[]
for p in sorted((base/'textures').glob('*.png')):
 t=unreal.AssetImportTask();t.filename=str(p);t.destination_path='/Game/ArabianRunner/Environment/GoldenFungi/Textures';t.automated=True;t.save=True;t.replace_existing=True;tools.import_asset_tasks([t])
 textures.extend(unreal.load_asset(q) for q in t.imported_object_paths)
source=(root/'Scripts'/'build_desert_scene.py').read_text().replace("'const_alpha',.72", "'const_alpha',.10");ns={};exec(source.split("surface='/Game/")[0],ns)
mats=[ns['material']('M_GoldenFungiNatural_'+str(i),(.54,.39,.16),tex,None) for i,tex in enumerate(textures) if isinstance(tex,unreal.Texture2D)]
if not mats:raise RuntimeError('Fungi surface maps were not imported')
for i,slot in enumerate(mesh.static_materials):mesh.set_material(i,mats[min(2,len(mats)-1)] if 'bark' in str(slot.material_slot_name).lower() else mats[min(1,len(mats)-1)])
unreal.EditorAssetLibrary.save_loaded_asset(mesh)
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in actors.get_all_level_actors():
 if 'AR_GoldenFungiNatural' in [str(t) for t in a.tags]:actors.destroy_actor(a)
cls=unreal.EditorAssetLibrary.load_blueprint_class('/Game/ArabianRunner/Environment/BP_DenseInstances');a=actors.spawn_actor_from_class(cls,unreal.Vector());a.tags=['AR_GoldenFungiNatural'];a.set_actor_label('Oversized golden fungi - natural surfaces');a.set_folder_path('Natural Arabian World/Golden Fungi')
c=a.get_component_by_class(unreal.InstancedStaticMeshComponent);c.set_static_mesh(mesh);c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION);c.set_cull_distances(22000,52000)
b=mesh.get_bounds();extent=max(b.box_extent.x,b.box_extent.y,b.box_extent.z)*2;rng=random.Random(8335232)
def h(x,y):
 w=1-math.exp(-max(0,abs(y)-550)**2/6500000)
 return w*(310+180*math.sin(x/4100+y/3200)+150*math.sin(y/2000-x/6300)+90*math.cos(x/1800+y/2600))
for i in range(170):
 x=rng.uniform(-1000,42000);y=rng.choice([-1,1])*rng.uniform(1250,7500);size=rng.uniform(1600,3600) if i<30 else rng.uniform(90,650);s=size/max(1,extent)
 z=h(x,y)-(b.origin.z-b.box_extent.z)*s-size*.025
 c.add_instance(unreal.Transform(location=unreal.Vector(x,y,z),rotation=unreal.Rotator(pitch=rng.uniform(-6,6),yaw=rng.uniform(-180,180),roll=rng.uniform(-5,5)),scale=unreal.Vector(s,s,s)),world_space=True)
actors.clear_actor_selection_set();saved=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level();unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
AR_RESULT={'saved':saved,'fungi_instances':170,'giant_fungi':30,'mesh':mesh.get_path_name(),'non_emissive_materials':len(mats)}
(root/'Saved'/'NaturalGoldenFungi.json').write_text(json.dumps(AR_RESULT,indent=2))
