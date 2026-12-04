import unreal
cube=unreal.load_asset('/Engine/MapTemplates/Sky/DaylightAmbientCubemap')
if not cube:raise RuntimeError('Engine sky cubemap missing')
for w in [unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(),unreal.EditorLevelLibrary.get_game_world()]:
 if not w:continue
 for a in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.SkyLight):
  c=a.get_component_by_class(unreal.SkyLightComponent);c.set_editor_property('real_time_capture',False);c.set_editor_property('source_type',unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP);c.set_editor_property('cubemap',cube);c.set_editor_property('intensity',.75)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level();AR_RESULT={'stable_moonlit_ambient_saved':True}
