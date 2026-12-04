import unreal
for w in [unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(),unreal.EditorLevelLibrary.get_game_world()]:
 if not w:continue
 for a in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.PostProcessVolume):
  s=a.get_editor_property('settings');s.set_editor_property('ambient_cubemap_intensity',.24);s.set_editor_property('override_ambient_cubemap_tint',True);s.set_editor_property('ambient_cubemap_tint',unreal.LinearColor(.65,.75,1));a.set_editor_property('settings',s)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level();AR_RESULT={'moon_fill_balanced':True}
