import unreal
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
 if 'AR_JinnCreature' in [str(t) for t in a.tags]:
  a.set_actor_rotation(unreal.Rotator(pitch=0,yaw=-90,roll=0),False)
  p=a.get_actor_location();p.y=-130;a.set_actor_location(p,False,False)
 if 'AR_VolumeJinn' in [str(t) for t in a.tags]:a.set_actor_location(unreal.Vector(-164,-130,100),False,False)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
AR_RESULT={'editor_monster_straightened':True}
