import unreal,pathlib,json
root=pathlib.Path(unreal.Paths.project_dir())
content=pathlib.Path('F:/Unreal/desert/Content')
folder=content/'Characters'/'Mannequins'
result={'local_animation_packages':[], 'plugin_animation_assets':[], 'presets':[], 'wardrobe':[]}
if folder.is_dir():
    result['local_animation_packages']=[str(p.relative_to(content)) for p in folder.rglob('*.uasset') if any(w in str(p).lower() for w in ['/anims/','\\anims\\','/rigs/','\\rigs\\'])]
registry=unreal.AssetRegistryHelpers.get_asset_registry()
for asset in registry.get_assets_by_path('/MetaHumanCharacter',recursive=True):
    cls=str(asset.asset_class_path.asset_name)
    path=str(asset.package_name)
    if cls=='AnimSequence': result['plugin_animation_assets'].append(path)
    if 'Preset' in cls or '/Presets/' in path: result['presets'].append({'path':path,'class':cls})
    if cls=='MetaHumanWardrobeItem': result['wardrobe'].append(path)
(root/'Saved'/'AnimationSourceInventory.json').write_text(json.dumps(result,indent=2))
AR_RESULT={'report':str(root/'Saved'/'AnimationSourceInventory.json')}
