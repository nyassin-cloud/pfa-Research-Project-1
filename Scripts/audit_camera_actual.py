import unreal
w=unreal.EditorLevelLibrary.get_game_world();p=unreal.GameplayStatics.get_player_pawn(w,0);rows=[]
for a in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.Actor):
 if 'BP_MH_Explorer' in a.get_class().get_name() and not a.get_editor_property('hidden'):
  rows.append({'location':str(a.get_actor_location()),'scale':str(a.get_actor_scale3d()),'bounds':str(a.get_actor_bounds(False))})
  for c in a.get_components_by_class(unreal.SkeletalMeshComponent):rows.append({'component':c.get_name(),'scale':str(c.get_world_scale()),'head':str(c.get_socket_location('head')),'location':str(c.get_world_location())})
pc=unreal.GameplayStatics.get_player_controller(w,0);cm=pc.player_camera_manager
AR_RESULT={'parts':rows,'view_location':str(cm.get_camera_location()),'pawn_location':str(p.get_actor_location()),'view_rotation':str(cm.get_camera_rotation()),'fov':cm.get_fov_angle()}
