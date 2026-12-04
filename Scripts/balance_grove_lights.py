import unreal,pathlib
root=pathlib.Path('F:/Unreal/desert/Content')
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
 if a.get_actor_label().startswith('Bioluminescent grove light'):
  a.get_component_by_class(unreal.PointLightComponent).set_editor_property('intensity',400)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
AR_RESULT={'folders':[p.name for p in root.iterdir() if p.is_dir()]}