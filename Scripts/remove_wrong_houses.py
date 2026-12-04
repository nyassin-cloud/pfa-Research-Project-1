import unreal
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
removed=0
for a in actors.get_all_level_actors():
 if 'AR_LivingBackdrop' in [str(t) for t in a.tags] and a.get_actor_label().startswith('Settlement dwelling'):
  actors.destroy_actor(a);removed+=1
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
AR_RESULT={'removed_inappropriate_houses':removed,'saved':True}