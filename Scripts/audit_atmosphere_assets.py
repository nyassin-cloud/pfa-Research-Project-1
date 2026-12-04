import unreal,json,pathlib
root=pathlib.Path(unreal.Paths.project_dir());reg=unreal.AssetRegistryHelpers.get_asset_registry()
result={'bones':[],'birds':[],'wildlife':[],'collision':[]}
for path in ['/Game/Fab/Animal_Carcasses_Pack/Deer_Skull_Low','/Game/Fab/Animal_Carcasses_Pack/Deer_Jaw_Low','/Game/Fab/Animal_Carcasses_Pack/Horn_Low']:
 m=unreal.load_asset(path);b=m.get_bounds();result['bones'].append({'path':path,'origin':list(b.origin.to_tuple()),'extent':list(b.box_extent.to_tuple())})
 out=root.parent/'SourceAssets'/'Bones';out.mkdir(exist_ok=True);t=unreal.AssetExportTask();t.object=m;t.filename=str(out/(m.get_name()+'.fbx'));t.automated=True;t.prompt=False;t.replace_identical=True;t.exporter=unreal.StaticMeshExporterFBX();t.options=unreal.FbxExportOption();t.options.level_of_detail=False;unreal.Exporter.run_asset_export_task(t)
for a in reg.get_assets_by_path('/Game/Fab/Birds',recursive=True):
 if str(a.asset_class_path.asset_name)=='AnimSequence':result['birds'].append(str(a.package_name))
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
 if a.get_actor_label().startswith(('Grazing wildlife','Sky wildlife')):result['wildlife'].append({'label':a.get_actor_label(),'position':str(a.get_actor_location()),'scale':str(a.get_actor_scale3d())})
for path in ['/Game/ArabianRunner/Environment/SM_WeatheredGateway','/Game/ArabianRunner/Traps/SM_Trap_DropGate']:
 m=unreal.load_asset(path)
 try:result['collision'].append({'path':path,'body_setup':str(m.get_editor_property('body_setup'))})
 except Exception as e:result['collision'].append({'path':path,'error':str(e)})
(root/'Saved'/'AtmosphereAssetAudit.json').write_text(json.dumps(result,indent=2));AR_RESULT=result
