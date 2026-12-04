import unreal,pathlib,json
root=pathlib.Path(unreal.Paths.project_dir());reg=unreal.AssetRegistryHelpers.get_asset_registry();folder='/Game/ArabianRunner/Characters/Assembled/MH_Explorer'
assets=reg.get_assets_by_path(folder,recursive=True)
result=[{'path':str(a.package_name),'class':str(a.asset_class_path.asset_name)} for a in assets]
(root/'Saved'/'AssembledCharacterInventory.json').write_text(json.dumps(result,indent=2));AR_RESULT={'assets':result}
