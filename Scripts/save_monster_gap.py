import unreal
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
 if 'AR_JinnCreature' in [str(t) for t in a.tags]:
  b=a.skeletal_mesh_component.get_editor_property('skeletal_mesh_asset').get_bounds();scale=260/(b.box_extent.z*2);a.set_actor_scale3d(unreal.Vector(scale,scale,scale));a.set_actor_location(unreal.Vector(-365,-130,0),False,False)
 if 'AR_VolumeJinn' in [str(t) for t in a.tags]:a.set_actor_location(unreal.Vector(-365,-130,100),False,False)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level();AR_RESULT={'monster_gap_saved':True}
