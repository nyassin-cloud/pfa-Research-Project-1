import unreal,time,pathlib,json
r=pathlib.Path(unreal.Paths.project_dir());w=unreal.EditorLevelLibrary.get_game_world();p=unreal.GameplayStatics.get_player_pawn(w,0);a=next(a for a in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.SkeletalMeshActor) if 'AR_JinnCreature' in [str(t) for t in a.tags]);c=a.skeletal_mesh_component
if not p.get_editor_property('paused'):unreal.SystemLibrary.execute_console_command(w,'ar.qa.Action pause')
s={'begin':time.monotonic(),'stage':0,'token':None};report={}
def tick(dt):
 try:
  age=time.monotonic()-s['begin']
  if s['stage']==0 and age>.3:s.update(stage=1,begin=time.monotonic(),position=c.get_position())
  elif s['stage']==1 and age>.7:
   report['paused_animation_frozen']=abs(c.get_position()-s['position'])<.0001;report['paused_flag']=c.get_editor_property('pause_anims');unreal.SystemLibrary.execute_console_command(w,'ar.qa.Action pause');unreal.SystemLibrary.execute_console_command(w,'ar.qa.Action run');s.update(stage=2,begin=time.monotonic(),position=c.get_position())
  elif s['stage']==2 and age>.7:
   report['resumed_animation_advances']=abs(c.get_position()-s['position'])>.001;unreal.SystemLibrary.execute_console_command(w,'ar.qa.Action pause');report['complete']=True;(r/'Saved/JinnPauseValidation.json').write_text(json.dumps(report,indent=2));unreal.unregister_slate_post_tick_callback(s['token'])
 except Exception as e:
  report['error']=str(e);(r/'Saved/JinnPauseValidation.json').write_text(json.dumps(report,indent=2));unreal.unregister_slate_post_tick_callback(s['token'])
s['token']=unreal.register_slate_post_tick_callback(tick);unreal._mechanism_test_callback=s['token'];AR_RESULT={'test_started':True}
