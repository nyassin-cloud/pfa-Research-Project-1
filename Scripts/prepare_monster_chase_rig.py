import unreal,pathlib,json
root=pathlib.Path(unreal.Paths.project_dir());folder='/Game/ArabianRunner/Characters/Monster';tools=unreal.AssetToolsHelpers.get_asset_tools();unreal.EditorAssetLibrary.make_directory(folder)
t=unreal.AssetImportTask();t.filename=str(root.parent/'SourceAssets/FabCache/Monster-6fc1668f/fbx/SKM_Monster.fbx');t.destination_path=folder;t.destination_name='SKM_Monster';t.automated=True;t.save=True;t.replace_existing=False
ui=unreal.FbxImportUI();ui.import_as_skeletal=True;ui.mesh_type_to_import=unreal.FBXImportType.FBXIT_SKELETAL_MESH;ui.import_mesh=True;ui.import_materials=False;ui.import_textures=False;ui.import_animations=False;ui.create_physics_asset=False;t.options=ui
if not unreal.EditorAssetLibrary.does_asset_exist(folder+'/SKM_Monster'):tools.import_asset_tasks([t])
mesh=unreal.load_asset(folder+'/SKM_Monster')
if not mesh:raise RuntimeError('Monster skeletal mesh import failed')
source=unreal.load_asset('/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple')
def rig(name,m):
 r=unreal.load_asset(folder+'/'+name) or tools.create_asset(name,folder,unreal.IKRigDefinition,unreal.IKRigDefinitionFactory());c=unreal.IKRigController.get_controller(r);c.set_skeletal_mesh(m)
 if not c.apply_auto_generated_retarget_definition():raise RuntimeError('Monster bone chain setup failed')
 unreal.EditorAssetLibrary.save_loaded_asset(r,only_if_is_dirty=False);return r
sr=rig('IK_SourceMonster',source);tr=rig('IK_Monster',mesh);ret=unreal.load_asset(folder+'/RTG_Monster') or tools.create_asset('RTG_Monster',folder,unreal.IKRetargeter,unreal.IKRetargetFactory());c=unreal.IKRetargeterController.get_controller(ret);c.set_ik_rig(unreal.RetargetSourceOrTarget.SOURCE,sr);c.set_ik_rig(unreal.RetargetSourceOrTarget.TARGET,tr);c.set_preview_mesh(unreal.RetargetSourceOrTarget.SOURCE,source);c.set_preview_mesh(unreal.RetargetSourceOrTarget.TARGET,mesh);c.add_default_ops();c.auto_map_chains(unreal.AutoMapChainType.FUZZY,True);unreal.EditorAssetLibrary.save_loaded_asset(ret,only_if_is_dirty=False)
inputs=unreal.IKRetargetBatchOperationInputs();inputs.assets_to_retarget=[unreal.EditorAssetLibrary.find_asset_data('/Game/Characters/Mannequins/Anims/Unarmed/Jog/MF_Unarmed_Jog_Fwd')];inputs.source_mesh=source;inputs.target_mesh=mesh;inputs.ik_retarget_asset=ret;inputs.prefix='Monster_';inputs.target_path=folder;inputs.include_referenced_assets=False;inputs.overwrite_existing_files=True;outputs=unreal.IKRetargetBatchOperation.run_batch_retarget(inputs)
a=unreal.load_asset(folder+'/Monster_MF_Unarmed_Jog_Fwd')
if not a:raise RuntimeError('Monster chase animation missing')
n=round(a.get_play_length()*30)+1;c=a.controller;c.add_bone_track('root',should_transact=False);c.set_bone_track_keys('root',[unreal.Vector()]*n,[unreal.Quat(0,0,0,1)]*n,[unreal.Vector(1,1,1)]*n,should_transact=False);a.set_editor_property('enable_root_motion',False);a.set_editor_property('force_root_lock',True);unreal.EditorAssetLibrary.save_loaded_asset(a,only_if_is_dirty=False);unreal.EditorAssetLibrary.save_loaded_asset(mesh,only_if_is_dirty=False)
AR_RESULT={'mesh':mesh.get_path_name(),'run_animation':a.get_path_name(),'material_slots':[str(s.material_slot_name) for s in mesh.materials],'bounds':str(mesh.get_bounds()),'placed':False};(root/'Saved/MonsterRigPreparation.json').write_text(json.dumps(AR_RESULT,indent=2))
