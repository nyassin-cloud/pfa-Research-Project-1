import unreal,pathlib
root=pathlib.Path(unreal.Paths.project_dir());out=root.parent/'SourceAssets'/'Character';out.mkdir(exist_ok=True)
t=unreal.AssetExportTask();t.object=unreal.load_asset('/Game/ArabianRunner/Characters/Assembled/MH_Explorer/Body/SKM_MH_Explorer_BodyMesh');t.filename=str(out/'ExplorerBody.fbx');t.automated=True;t.prompt=False;t.replace_identical=True;t.exporter=unreal.SkeletalMeshExporterFBX();t.options=unreal.FbxExportOption();t.options.ascii=False;t.options.level_of_detail=False
ok=unreal.Exporter.run_asset_export_task(t);AR_RESULT={'exported':ok,'file':t.filename}
