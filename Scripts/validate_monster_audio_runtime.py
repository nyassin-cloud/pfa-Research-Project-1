import unreal,time,pathlib,json
root=pathlib.Path(unreal.Paths.project_dir());s={'token':None,'begin':time.monotonic(),'started':False,'capture':False};report={}
def tick(dt):
 try:
  w=unreal.EditorLevelLibrary.get_game_world()
  if not w:
   if time.monotonic()-s['begin']>20:raise RuntimeError('Play world did not initialize')
   return
  p=unreal.GameplayStatics.get_player_pawn(w,0)
  if not p:return
  if not s['started']:
   unreal.SystemLibrary.execute_console_command(w,'ar.qa.Action start');s['started']=True;s['run_begin']=time.monotonic();s['first_distance']=p.get_editor_property('distance')
  if time.monotonic()-s['run_begin']>2 and not s['capture']:
   report['eyes_standins']=sum(1 for c in p.get_components_by_class(unreal.StaticMeshComponent) if abs(c.get_editor_property('relative_scale3d').x-.035)<.0001)
   creatures=[a for a in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.Actor) if 'AR_JinnCreature' in [str(t) for t in a.tags]]
   report['creature_count']=len(creatures)
   for a in creatures:
    c=a.get_component_by_class(unreal.SkeletalMeshComponent);report['mesh']=c.get_editor_property('skeletal_mesh_asset').get_path_name();report['chase_offset']=str(a.get_actor_location()-p.get_actor_location());report['animation_playing']=c.is_playing();report['materials']=[c.get_material(i).get_name() for i in range(c.get_num_materials())]
   for a in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.AmbientSound):
    if 'AR_EerieScore' in [str(t) for t in a.tags]:report['music_playing']=a.audio_component.is_playing();report['music_volume']=a.audio_component.get_editor_property('volume_multiplier');report['music_looping']=a.audio_component.get_editor_property('sound').get_editor_property('looping')
   report['smoke_components']=sum(1 for c in p.get_components_by_class(unreal.StaticMeshComponent) if c.get_material(0) and c.get_material(0).get_name()=='M_JinnVolume')
   report['muted_audio']={n:unreal.load_asset('/Game/ArabianRunner/Audio/'+n).get_editor_property('volume') for n in ['DartRelease','PendulumCreak']};report['advanced_distance_cm']=p.get_editor_property('distance')-s['first_distance'];unreal.SystemLibrary.execute_console_command(w,'HighResShot 1280x720');s['capture']=True;s['capture_time']=time.monotonic()
  if s['capture'] and time.monotonic()-s['capture_time']>.5:
   unreal.SystemLibrary.execute_console_command(w,'ar.qa.Action pause');report['complete']=True;(root/'Saved/MonsterAudioRuntimeValidation.json').write_text(json.dumps(report,indent=2));unreal.unregister_slate_post_tick_callback(s['token'])
 except Exception as e:
  report['error']=str(e);(root/'Saved/MonsterAudioRuntimeValidation.json').write_text(json.dumps(report,indent=2));unreal.unregister_slate_post_tick_callback(s['token'])
s['token']=unreal.register_slate_post_tick_callback(tick);unreal._mechanism_test_callback=s['token'];AR_RESULT={'runtime_validation_started':True}
