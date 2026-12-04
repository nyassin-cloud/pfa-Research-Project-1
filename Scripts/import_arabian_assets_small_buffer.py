import unreal,json,pathlib
reg=unreal.AssetRegistryHelpers.get_asset_registry()
reg.scan_paths_synchronous(['/Game/MOUT_Arabian'],force_rescan=True)
assets=[]
for a in reg.get_assets_by_path('/Game/MOUT_Arabian',recursive=True):
 cls=str(a.asset_class_path.asset_name)
 if cls in ['StaticMesh','Blueprint']:assets.append({'path':str(a.package_name),'class':cls})
AR_RESULT={'scanned':True,'assets':assets}
(pathlib.Path(unreal.Paths.project_dir())/'Saved'/'ArabianAssetImport.json').write_text(json.dumps(AR_RESULT,indent=2))