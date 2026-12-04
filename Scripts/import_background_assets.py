import unreal,pathlib,shutil,json
root=pathlib.Path(unreal.Paths.project_dir()); reg=unreal.AssetRegistryHelpers.get_asset_registry()
sources=[pathlib.Path('F:/Unreal/desert/Content'),pathlib.Path('E:/myMCP_58/Content')]
pending=[]
for source,folders in [(sources[0],['Wildlife/Deer','Fab/Birds']),(sources[1],['Fab/Abandoned_House','Fab/Rustic_Medieval_Cliffside_House','Megaplant_Library/Tree_Ginkgo','Megaplant_Library/Tree_Dead_Pine'])]:
 for folder in folders:
  for p in (source/folder).rglob('*.uasset'):
   if any(w in str(p) for w in ['StaticMeshes','SkeletalMeshes']) or p.stem in ['Tree_Ginkgo_01_A','Tree_Ginkgo_01_B','Tree_Dead_Pine_A']:
    pending.append('/Game/'+p.relative_to(source).as_posix()[:-7])
opts=unreal.AssetRegistryDependencyOptions(include_soft_package_references=True,include_hard_package_references=True)
seen=set();missing=[];copied=0;total=0
while pending:
 package=str(pending.pop())
 if package in seen or not package.startswith('/Game/'):continue
 seen.add(package); rel=package[6:]+'.uasset';dst=root/'Content'/rel
 if not dst.exists():
  src=next((s/rel for s in sources if (s/rel).exists()),None)
  if not src:missing.append(package);continue
  total+=src.stat().st_size
  if total>2200000000:raise RuntimeError('Background import exceeded 2.2 GB safety cap')
  dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);copied+=1
  for ext in ['.ubulk','.uexp']:
   if src.with_suffix(ext).exists():shutil.copy2(src.with_suffix(ext),dst.with_suffix(ext))
 reg.scan_files_synchronous([str(dst)],force_rescan=True)
 pending.extend(str(p) for p in reg.get_dependencies(package,opts))
assets=[]
for package in sorted(seen):
 for a in reg.get_assets_by_package_name(package):
  cls=str(a.asset_class_path.asset_name)
  if cls in ['StaticMesh','SkeletalMesh','AnimSequence','Blueprint']:
   assets.append({'path':str(a.package_name),'class':cls})
AR_RESULT={'copied':copied,'bytes':total,'missing':missing,'assets':assets}
(root/'Saved'/'BackgroundAssetImport.json').write_text(json.dumps(AR_RESULT,indent=2))