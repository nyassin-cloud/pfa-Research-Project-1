import unreal,pathlib,json
root=pathlib.Path(unreal.Paths.project_dir());sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
# Reduce direct glare while retaining cooler fill for shaded traps.
for a in sub.get_all_level_actors():
 if isinstance(a,unreal.DirectionalLight):a.get_component_by_class(unreal.DirectionalLightComponent).set_editor_property('intensity',7.2)
 if isinstance(a,unreal.PostProcessVolume):
  s=a.get_editor_property('settings')
  for k,v in [('auto_exposure_bias',-.25),('bloom_intensity',0.0),('color_contrast',unreal.Vector4(1.025,1.025,1.025,1.025))]:s.set_editor_property('override_'+k,True);s.set_editor_property(k,v)
  a.set_editor_property('settings',s)
# The old decorative preview also had separate glowing oval eyes.
removed=[]
for a in list(sub.get_all_level_actors()):
 if 'jinn' in a.get_actor_label().lower() and 'eye' in a.get_actor_label().lower():removed.append(a.get_actor_label());sub.destroy_actor(a)
# Import original quiet music, with a restrained stereo loop.
t=unreal.AssetImportTask();t.filename=str(root.parent/'SourceAssets/Audio/EerieDesertScore.wav');t.destination_path='/Game/ArabianRunner/Audio';t.automated=True;t.save=True;t.replace_existing=True;unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]);sound=unreal.load_asset('/Game/ArabianRunner/Audio/EerieDesertScore');sound.set_editor_property('looping',True);unreal.EditorAssetLibrary.save_loaded_asset(sound,only_if_is_dirty=False)
for a in list(sub.get_all_level_actors()):
 if 'AR_EerieScore' in [str(v) for v in a.tags]:sub.destroy_actor(a)
a=sub.spawn_actor_from_class(unreal.AmbientSound,unreal.Vector());a.set_actor_label('Faint Hijaz desert score');a.tags=['AR_EerieScore'];a.set_folder_path('Arabian World/Atmosphere');c=a.audio_component;c.set_sound(sound);c.set_volume_multiplier(.12);c.set_editor_property('allow_spatialization',False);c.set_editor_property('auto_activate',True)
# Clamp old dart and repeated swing sound assets as well as removing native calls.
for name in ['DartRelease','PendulumCreak']:
 s=unreal.load_asset('/Game/ArabianRunner/Audio/'+name)
 if s:s.set_editor_property('volume',0.0);s.set_editor_property('looping',False);unreal.EditorAssetLibrary.save_loaded_asset(s,only_if_is_dirty=False)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level();unreal.EditorLevelLibrary.editor_invalidate_viewports()
AR_RESULT={'sun_intensity':7.2,'exposure_bias':-.25,'bloom':0,'music_volume':.12,'muted':['DartRelease','PendulumCreak'],'removed_eye_previews':removed};(root/'Saved/RequestedAudioLightingPass.json').write_text(json.dumps(AR_RESULT,indent=2))
