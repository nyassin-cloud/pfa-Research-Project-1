import unreal,pathlib
r=pathlib.Path(unreal.Paths.project_dir());t=unreal.AssetImportTask();t.filename=str(r.parent/'SourceAssets/Audio/DesertChaseSuspense.wav');t.destination_path='/Game/ArabianRunner/Audio';t.automated=True;t.save=True;unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]);s=unreal.load_asset('/Game/ArabianRunner/Audio/DesertChaseSuspense');s.set_editor_property('looping',True);unreal.EditorAssetLibrary.save_loaded_asset(s,only_if_is_dirty=False)
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
 if 'AR_EerieScore' in [str(t) for t in a.tags]:a.audio_component.set_sound(s);a.audio_component.set_volume_multiplier(.23);a.set_actor_label('Hijaz chase suspense - 144 BPM')
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level();AR_RESULT={'chase_score_imported':True,'bpm':144,'volume':.23}
