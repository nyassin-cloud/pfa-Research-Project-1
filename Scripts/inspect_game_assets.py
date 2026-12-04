import unreal, pathlib, json
root = pathlib.Path(unreal.Paths.project_dir())
result = {'projects': [], 'assets': [], 'tools': {}}
for folder in ['F:/Unreal/desert', 'F:/Unreal/AfricanQuarry', 'E:/myMCP_58', 'D:/Unreal Projects']:
    content = pathlib.Path(folder) / 'Content'
    entry = {'root':folder, 'available':content.is_dir()}
    if content.is_dir():
        entry['characters_and_animation'] = [str(p.relative_to(content)) for p in content.rglob('*.uasset') if any(w in p.name.lower() for w in ['skm_', 'sk_', 'run', 'sprint', 'slide', 'jump', 'smoke', 'dust', 'cloth', 'palm', 'arch', 'column', 'pot', 'crate'])][:500]
    result['projects'].append(entry)
registry = unreal.AssetRegistryHelpers.get_asset_registry()
for base in ['/Game', '/Niagara', '/Engine']:
    for asset in registry.get_assets_by_path(base, recursive=True):
        name = str(asset.asset_name)
        cls = str(asset.asset_class_path.asset_name)
        if cls in ['SkeletalMesh', 'AnimSequence', 'NiagaraSystem']:
            result['assets'].append({'path':str(asset.package_name), 'class':cls})
for cls in ['BlueprintEditorLibrary','EditorAppToolset','NiagaraSystem','NiagaraEditorSubsystem']:
    obj=getattr(unreal,cls,None)
    result['tools'][cls]=[x for x in dir(obj) if not x.startswith('_')] if obj else []
dest=root/'Saved'/'GameAssetInventory.json'
dest.write_text(json.dumps(result,indent=2))
AR_RESULT={'report':str(dest), 'projects':result['projects']}
