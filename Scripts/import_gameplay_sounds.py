import unreal,pathlib
root=pathlib.Path(unreal.Paths.project_dir());paths=[]
for name in ['SandFootstep','StoneMechanism','DartRelease','PendulumCreak']:
 t=unreal.AssetImportTask();t.filename=str(root.parent/'SourceAssets'/'Audio'/(name+'.wav'));t.destination_path='/Game/ArabianRunner/Audio';t.automated=True;t.save=True;t.replace_existing=True;unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]);paths.extend(t.imported_object_paths)
AR_RESULT={'gameplay_sound_assets':paths}
