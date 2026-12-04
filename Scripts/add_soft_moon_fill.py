import unreal
cube=unreal.load_asset('/Engine/MapTemplates/Sky/DaylightAmbientCubemap')
for w in [unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(),unreal.EditorLevelLibrary.get_game_world()]:
 if not w:continue
 for a in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.Actor):
  if isinstance(a,unreal.SkyLight):
   c=a.get_component_by_class(unreal.SkyLightComponent);c.set_mobility(unreal.ComponentMobility.MOVABLE);c.recapture_sky()
  if isinstance(a,unreal.PostProcessVolume):
   s=a.get_editor_property('settings');s.set_editor_property('ambient_cubemap',cube);s.set_editor_property('override_ambient_cubemap_intensity',True);s.set_editor_property('ambient_cubemap_intensity',.6)
   for k,v in [('color_gamma',unreal.Vector4(1,1,1,1.2)),('color_gain',unreal.Vector4(1,1,1,1.2))]:s.set_editor_property('override_'+k,True);s.set_editor_property(k,v)
   a.set_editor_property('settings',s)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level();AR_RESULT={'ambient_fill_saved':True}
