import unreal,pathlib,json
root=pathlib.Path(unreal.Paths.project_dir());reg=unreal.AssetRegistryHelpers.get_asset_registry();tools=unreal.AssetToolsHelpers.get_asset_tools();folder='/Game/ArabianRunner/Animations'
unreal.EditorAssetLibrary.make_directory(folder)
assets=reg.get_assets_by_path('/Game/ArabianRunner/Characters/Assembled/MH_Explorer',recursive=True)
meshes=[a.get_asset() for a in assets if str(a.asset_class_path.asset_name)=='SkeletalMesh' and '/Body/' in str(a.package_name)]
if not meshes:raise RuntimeError('Assembled body mesh is not saved yet')
target=next((m for m in meshes if 'body' in m.get_name().lower()),meshes[0]);source=unreal.load_asset('/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple')
def rig(name,mesh):
 r=unreal.load_asset(folder+'/'+name)
 if not r:r=tools.create_asset(name,folder,unreal.IKRigDefinition,unreal.IKRigDefinitionFactory())
 c=unreal.IKRigController.get_controller(r);c.set_skeletal_mesh(mesh)
 if not c.apply_auto_generated_retarget_definition():raise RuntimeError('Automatic bone-chain setup failed: '+name)
 unreal.EditorAssetLibrary.save_loaded_asset(r,only_if_is_dirty=False);return r
sr=rig('IK_SourceRunner',source);tr=rig('IK_Explorer',target)
ret=unreal.load_asset(folder+'/RTG_Explorer')
if not ret:ret=tools.create_asset('RTG_Explorer',folder,unreal.IKRetargeter,unreal.IKRetargetFactory())
c=unreal.IKRetargeterController.get_controller(ret);c.set_ik_rig(unreal.RetargetSourceOrTarget.SOURCE,sr);c.set_ik_rig(unreal.RetargetSourceOrTarget.TARGET,tr);c.set_preview_mesh(unreal.RetargetSourceOrTarget.SOURCE,source);c.set_preview_mesh(unreal.RetargetSourceOrTarget.TARGET,target);c.add_default_ops();c.auto_map_chains(unreal.AutoMapChainType.FUZZY,True);unreal.EditorAssetLibrary.save_loaded_asset(ret,only_if_is_dirty=False)
paths=['/Game/Characters/Mannequins/Anims/Unarmed/Jog/MF_Unarmed_Jog_Fwd','/Game/Characters/Mannequins/Anims/Unarmed/Jump/MM_Jump','/Game/Characters/Mannequins/Anims/Unarmed/Jump/MM_Dash']
inputs=unreal.IKRetargetBatchOperationInputs();inputs.assets_to_retarget=[unreal.EditorAssetLibrary.find_asset_data(p) for p in paths];inputs.source_mesh=source;inputs.target_mesh=target;inputs.ik_retarget_asset=ret;inputs.prefix='Explorer_';inputs.target_path=folder;inputs.include_referenced_assets=False;inputs.overwrite_existing_files=True
outputs=unreal.IKRetargetBatchOperation.run_batch_retarget(inputs)
unreal.EditorAssetLibrary.save_directory(folder,only_if_is_dirty=False,recursive=True)
AR_RESULT={'target_body':target.get_path_name(),'animations':[str(a.package_name) for a in outputs]}
(root/'Saved'/'ExplorerRetarget.json').write_text(json.dumps(AR_RESULT,indent=2))
