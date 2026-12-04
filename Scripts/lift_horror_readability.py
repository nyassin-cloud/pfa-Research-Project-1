import unreal,pathlib,json
worlds=[unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(),unreal.EditorLevelLibrary.get_game_world()]
for w in worlds:
 if not w:continue
 for a in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.Actor):
  if isinstance(a,unreal.DirectionalLight):a.get_component_by_class(unreal.DirectionalLightComponent).set_editor_property('intensity',4.5)
  if isinstance(a,unreal.SkyLight):
   c=a.get_component_by_class(unreal.SkyLightComponent);c.set_editor_property('intensity',2.0);c.recapture_sky()
  if isinstance(a,unreal.SkyAtmosphere):a.get_component_by_class(unreal.SkyAtmosphereComponent).set_editor_property('sky_luminance_factor',unreal.LinearColor(.2,.25,.35))
  if isinstance(a,unreal.PostProcessVolume):
   s=a.get_editor_property('settings');s.set_editor_property('override_auto_exposure_bias',True);s.set_editor_property('auto_exposure_bias',.7);s.set_editor_property('vignette_intensity',.3);a.set_editor_property('settings',s)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level();AR_RESULT={'readability_lift_saved':True}
