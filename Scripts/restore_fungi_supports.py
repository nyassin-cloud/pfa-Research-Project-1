import unreal,pathlib,json,math
root=pathlib.Path(unreal.Paths.project_dir());tools=unreal.AssetToolsHelpers.get_asset_tools()
task=unreal.AssetImportTask();task.filename='E:/ArabianRunner/SourceAssets/OptimizedFungi/SM_GoldenFungi_Supported.fbx';task.destination_path='/Game/ArabianRunner/Environment/GoldenFungi';task.automated=True;task.save=True;task.replace_existing=True
ui=unreal.FbxImportUI();ui.import_mesh=True;ui.import_as_skeletal=False;ui.import_materials=False;ui.import_textures=False;ui.static_mesh_import_data.set_editor_property('combine_meshes',True);ui.static_mesh_import_data.set_editor_property('build_nanite',False);ui.static_mesh_import_data.set_editor_property('auto_generate_collision',False);ui.static_mesh_import_data.set_editor_property('generate_lightmap_u_vs',False);task.options=ui;tools.import_asset_tasks([task])
m=next((unreal.load_asset(p) for p in task.imported_object_paths if isinstance(unreal.load_asset(p),unreal.StaticMesh)),None)
if not m:raise RuntimeError('Supported fungi import failed')
slots=[]
for i,slot in enumerate(m.static_materials):
 name=str(slot.material_slot_name);slots.append(name)
 mat=unreal.load_asset('/Game/ArabianRunner/Materials/M_GoldenFungiNatural_'+('2' if 'bark' in name.lower() or 'wood' in name.lower() else '1'));m.set_material(i,mat)
unreal.EditorAssetLibrary.save_loaded_asset(m)
count=0
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
 if 'AR_GoldenFungiNatural' not in [str(t) for t in a.tags]:continue
 c=a.get_component_by_class(unreal.InstancedStaticMeshComponent);c.set_static_mesh(m);count+=c.get_instance_count()
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level();AR_RESULT={'supported_fungi':count,'slots':slots}
