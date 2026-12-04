import unreal,pathlib
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
unreal.SystemLibrary.execute_console_command(world,'r.Nanite.Foliage 1')
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
 if isinstance(a,unreal.DirectionalLight):
  c=a.get_component_by_class(unreal.DirectionalLightComponent);c.set_editor_property('intensity',4.0)
 if isinstance(a,unreal.SkyLight):
  c=a.get_component_by_class(unreal.SkyLightComponent);c.set_editor_property('intensity',3.0);c.recapture_sky()
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
AR_RESULT={'saved':True}