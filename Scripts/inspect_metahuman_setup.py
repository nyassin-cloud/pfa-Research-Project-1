import unreal, json, pathlib
registry = unreal.AssetRegistryHelpers.get_asset_registry()
assets=[]
for asset in registry.get_assets_by_path('/MetaHumanCharacter', recursive=True):
    if str(asset.asset_class_path.asset_name) in ['AnimSequence', 'IKRetargeter', 'IKRigDefinition']:
        assets.append({'path':str(asset.package_name), 'class':str(asset.asset_class_path.asset_name)})
apis={}
for name in ['MetaHumanCharacterEditorSubsystem','MetaHumanCharacterEditorBuildParameters','IKRetargetBatchOperation','IKRetargeterController','IKRigController']:
    cls=getattr(unreal,name,None)
    apis[name] = {key:str(getattr(cls,key).__doc__)[:1600] for key in dir(cls) if any(w in key for w in ['rig','build','texture','retarget','asset']) and not key.startswith('_')} if cls else None
result={'core_data':unreal.EditorAssetLibrary.does_asset_exist('/MetaHumanCharacter/Optional/Clothing/WI_DefaultGarment'), 'animation_assets':assets, 'apis':apis}
path=pathlib.Path(unreal.Paths.project_dir())/'Saved'/'MetaHumanSetup.json'
path.write_text(json.dumps(result,indent=2))
AR_RESULT={'core_data':result['core_data'],'report':str(path)}
