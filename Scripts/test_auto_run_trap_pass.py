import unreal,time,pathlib,json
r=pathlib.Path(unreal.Paths.project_dir());s={'stage':0,'since':time.monotonic(),'token':None};report={}
def action(w,a):unreal.SystemLibrary.execute_console_command(w,'ar.qa.Action '+a)
def tick(dt):
 try:
  w=unreal.EditorLevelLibrary.get_game_world()
  if not w:return
  p=unreal.GameplayStatics.get_player_pawn(w,0)
  if not p:return
  now=time.monotonic();age=now-s['since'];stage=s['stage']
  if stage==0:
   action(w,'start');s.update(stage=1,since=now)
  elif stage==1 and age>.7:
   report['auto_run_without_w']=p.get_editor_property('distance')>500 and p.get_editor_property('run_held');action(w,'pause');s.update(stage=2,since=now)
  elif stage==2 and age>.3:
   action(w,'start');report['enter_action_resumes']=not p.get_editor_property('paused');action(w,'slide');s.update(stage=3,since=now)
  elif stage==3 and age>.7:
   report['longer_slide_active']=p.get_editor_property('explorer').get_editor_property('relative_location').z < -20; s.update(stage=4,since=now)
  elif stage==4 and age>.4:
   action(w,'jump');s.update(stage=5,since=now)
  elif stage==5 and age>.55:
   report['longer_jump_active']=p.get_editor_property('explorer').get_editor_property('relative_location').z>30;s.update(stage=6,since=now)
  elif stage==6:
   if p.get_editor_property('health')<3:
    report['bone_after_trap']=p.get_editor_property('health');report['red_flash_active']=p.get_editor_property('hit_flash')>0;s.update(stage=7,since=now,hit_distance=p.get_editor_property('distance'),health=p.get_editor_property('health'));unreal.SystemLibrary.execute_console_command(w,'HighResShot 1280x720')
   elif p.get_editor_property('dead') or age>30:raise RuntimeError('No real trap hit during test')
  elif stage==7 and p.get_editor_property('distance')>s['hit_distance']+1300:
   report['passes_through_trap_without_sticking']=True;report['one_bone_for_hit']=s['health']==2 and p.get_editor_property('health')==2
   report['music_playing']=any(a.audio_component.is_playing() and 'DesertChaseSuspense' in a.audio_component.get_editor_property('sound').get_name() for a in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.AmbientSound) if 'AR_EerieScore' in [str(t) for t in a.tags]);action(w,'release');s.update(stage=8,since=now)
  elif stage==8:
   report['stop_caught_immediately']=p.get_editor_property('dead');report['footstep_muted']=unreal.load_asset('/Game/ArabianRunner/Audio/SandFootstep').get_editor_property('volume')==0;report['complete']=True;(r/'Saved/AutoRunTrapPassValidation.json').write_text(json.dumps(report,indent=2));unreal.unregister_slate_post_tick_callback(s['token'])
 except Exception as e:
  report['error']=str(e);(r/'Saved/AutoRunTrapPassValidation.json').write_text(json.dumps(report,indent=2));unreal.unregister_slate_post_tick_callback(s['token'])
s['token']=unreal.register_slate_post_tick_callback(tick);unreal._mechanism_test_callback=s['token'];AR_RESULT={'test_started':True}
