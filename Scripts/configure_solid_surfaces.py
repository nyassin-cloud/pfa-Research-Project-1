import unreal,pathlib,json
sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);meshes={}
for a in sub.get_all_level_actors():
 for c in a.get_components_by_class(unreal.StaticMeshComponent):
  m=c.get_editor_property('static_mesh')
  if not m or '/Foliage/' in m.get_path_name() or '/Engine/' in m.get_path_name():continue
  meshes[m.get_path_name()]=m
for data in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path('/Game/ArabianRunner/Traps',recursive=True):
 if str(data.asset_class_path.asset_name)=='StaticMesh':meshes[str(data.package_name)]=data.get_asset()
report=[]
for path,m in meshes.items():
 body=m.get_editor_property('body_setup')
 if not body:continue
 before=str(body.get_editor_property('collision_trace_flag'));body.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);unreal.EditorAssetLibrary.save_loaded_asset(m,only_if_is_dirty=False);report.append({'mesh':path,'previous':before})
(root:=pathlib.Path(unreal.Paths.project_dir()))
(root/'Saved'/'SolidSurfaceCollision.json').write_text(json.dumps(report,indent=2));AR_RESULT={'accurate_collision_meshes':len(report)}
