"""Copy the user's local Epic animation sources with dependencies for retargeting."""
import unreal,pathlib,shutil,json
ROOT=pathlib.Path(unreal.Paths.project_dir())
SOURCE=pathlib.Path('F:/Unreal/desert/Content')
registry=unreal.AssetRegistryHelpers.get_asset_registry()
base=SOURCE/'Characters'/'Mannequins'
pending=[]
for folder in [base/'Anims'/'Unarmed',base/'Anims'/'Shared',base/'Rigs']:
    if folder.is_dir():
        pending.extend('/Game/'+str(p.relative_to(SOURCE).with_suffix('')).replace('\\','/') for p in folder.rglob('*.uasset'))
for name in ['SKM_Manny_Simple','SK_Mannequin']:
    file=base/'Meshes'/(name+'.uasset')
    if file.is_file(): pending.append('/Game/'+str(file.relative_to(SOURCE).with_suffix('')).replace('\\','/'))
seen=set(); copied=[]; missing=[]
opts=unreal.AssetRegistryDependencyOptions(include_soft_package_references=True,include_hard_package_references=True)
total=0
while pending:
    package=str(pending.pop())
    if package in seen or not package.startswith('/Game/'): continue
    seen.add(package)
    relative=package[6:]
    src=SOURCE/(relative+'.uasset')
    dst=ROOT/'Content'/(relative+'.uasset')
    if not dst.exists():
        if not src.exists():
            missing.append(package)
            continue
        total+=src.stat().st_size
        if total>1500000000: raise RuntimeError('Animation import exceeded its size limit.')
        dst.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(src,dst)
        for extension in ['.ubulk','.uexp']:
            if src.with_suffix(extension).exists(): shutil.copy2(src.with_suffix(extension),dst.with_suffix(extension))
        copied.append(package)
    registry.scan_files_synchronous([str(dst)],force_rescan=True)
    pending.extend(str(dep) for dep in registry.get_dependencies(package,opts))
assets=[]
for asset in registry.get_assets_by_path('/Game/Characters/Mannequins',recursive=True):
    cls=str(asset.asset_class_path.asset_name)
    if cls in ['AnimSequence','IKRigDefinition','IKRetargeter','SkeletalMesh']:
        assets.append({'path':str(asset.package_name),'class':cls})
result={'copied':len(copied),'bytes':total,'missing':missing,'assets':assets}
(ROOT/'Saved'/'AnimationImport.json').write_text(json.dumps(result,indent=2))
AR_RESULT={'copied':len(copied),'missing':missing,'report':str(ROOT/'Saved'/'AnimationImport.json')}
