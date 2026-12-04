import unreal,time,pathlib,json
r=pathlib.Path(unreal.Paths.project_dir());s={'stage':0,'since':time.monotonic(),'token':None};report={}
def action(w,a):unreal.SystemLibrary.execute_console_command(w,'ar.qa.Action '+a)
def tick(dt):
 try:
  w=unreal.EditorLevelLibrary.get_game_world()
  if not w:return
  p=unreal.GameplayStatics.get_player_pawn(w,0)
  if not p:return
  now=time.monotonic();stage=s['stage'];age=now-s['since']
  if stage==0:
   action(w,'start');action(w,'run');s.update(stage=1,since=now)
  elif stage==1 and age>1:
   report['held_w_advances']=p.get_editor_property('distance')>500;report['initial_bones']=p.get_editor_property('health');action(w,'release');s.update(stage=2,since=now)
  elif stage==2 and age>.3:
   s['stop_distance']=p.get_editor_property('distance');s['stop_pursuit']=p.get_editor_property('pursuit');s.update(stage=3,since=now)
  elif stage==3 and age>.5:
   report['release_stops_player']=abs(p.get_editor_property('distance')-s['stop_distance'])<1;report['jinn_closes_while_stopped']=p.get_editor_property('pursuit')>s['stop_pursuit'];action(w,'run');s.update(stage=4,since=now)
  elif stage==4 and age>.5:
   report['press_resumes']=p.get_editor_property('distance')>s['stop_distance']+500;action(w,'release');s.update(stage=5,since=now)
  elif stage==5 and p.get_editor_property('dead'):
   report['stopping_is_fatal']=True;report['catch_reason']=p.get_editor_property('prompt');report['bones_preserved_on_catch']=p.get_editor_property('health');action(w,'run');s.update(stage=6,since=now)
  elif stage==6:
   if p.get_editor_property('health')<3:
    report['real_trap_reduces_bones']=True;report['bones_after_hit']=p.get_editor_property('health');creatures=[a for a in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.SkeletalMeshActor) if 'AR_JinnCreature' in [str(t) for t in a.tags]]
    report['monster_rotation']=str(creatures[0].get_actor_rotation());report['monster_offset']=str(creatures[0].get_actor_location()-p.get_actor_location());unreal.SystemLibrary.execute_console_command(w,'HighResShot 1280x720');s.update(stage=7,since=now)
   elif age>35:raise RuntimeError('No trap hit within test window')
  elif stage==7 and age>.6:
   action(w,'pause');report['complete']=True;(r/'Saved/HeldRunBoneValidation.json').write_text(json.dumps(report,indent=2));unreal.unregister_slate_post_tick_callback(s['token'])
 except Exception as e:
  report['error']=str(e);(r/'Saved/HeldRunBoneValidation.json').write_text(json.dumps(report,indent=2));unreal.unregister_slate_post_tick_callback(s['token'])
s['token']=unreal.register_slate_post_tick_callback(tick);unreal._mechanism_test_callback=s['token'];AR_RESULT={'validation_started':True}
