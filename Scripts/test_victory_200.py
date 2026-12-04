import unreal,time,json,pathlib
r=pathlib.Path(unreal.Paths.project_dir());s={'stage':0,'since':time.monotonic(),'token':None};report={'test':'199-to-200 real pickup boundary, restart, and missing checkpoint','coins_positioned_for_boundary':True}
def action(w,a):unreal.SystemLibrary.execute_console_command(w,'ar.qa.Action '+a)
def prepare(w,p):
 action(w,'start');p.set_editor_property('coins',199)
 coins=[c for c in p.get_components_by_class(unreal.StaticMeshComponent) if c.get_material(0) and c.get_material(0).get_name()=='M_RelicGold' and c.get_editor_property('relative_location').x>0]
 coins.sort(key=lambda c:c.get_editor_property('relative_location').x)
 report['scatter_multiple_lanes']=len(set(round(c.get_editor_property('relative_location').y/260) for c in coins))>1
 report['scatter_longitudinal_span_cm']=max(c.get_editor_property('relative_location').x for c in coins)-min(c.get_editor_property('relative_location').x for c in coins)
 lane=round(coins[0].get_editor_property('relative_location').y/260)
 if lane<0:action(w,'left')
 if lane>0:action(w,'right')
 report['not_won_at_199']=not p.get_editor_property('won')
def tick(dt):
 try:
  w=unreal.EditorLevelLibrary.get_game_world()
  if not w:return
  p=unreal.GameplayStatics.get_player_pawn(w,0)
  if not p:return
  now=time.monotonic();age=now-s['since'];stage=s['stage']
  if stage==0:prepare(w,p);s.update(stage=1,since=now)
  elif stage==1 and p.get_editor_property('won'):
   report['won_at_200']=p.get_editor_property('coins')==200;report['win_is_not_death']=not p.get_editor_property('dead');report['chase_ended']=not p.get_editor_property('running');s.update(stage=2,since=now,distance=p.get_editor_property('distance'));unreal.SystemLibrary.execute_console_command(w,'HighResShot 1280x720')
  elif stage==2 and age>.7:
   report['victory_stops_distance']=abs(p.get_editor_property('distance')-s['distance'])<1;action(w,'start');report['enter_restarts_cleanly']=p.get_editor_property('running') and not p.get_editor_property('won') and p.get_editor_property('coins')==0;p.set_editor_property('distance',39980);p.set_editor_property('coins',19);s.update(stage=3,since=now)
  elif stage==3 and p.get_editor_property('dead'):
   report['missing_checkpoint_still_caught']='COIN TRIBUTE MISSED' in p.get_editor_property('prompt');prepare(w,p);s.update(stage=4,since=now)
  elif stage==4 and p.get_editor_property('won'):
   report['complete']=True;(r/'Saved/Victory200Validation.json').write_text(json.dumps(report,indent=2));unreal.unregister_slate_post_tick_callback(s['token'])
  elif age>20:raise RuntimeError('Victory boundary test timed out at stage '+str(stage))
 except Exception as e:
  report['error']=str(e);(r/'Saved/Victory200Validation.json').write_text(json.dumps(report,indent=2));unreal.unregister_slate_post_tick_callback(s['token'])
s['token']=unreal.register_slate_post_tick_callback(tick);unreal._mechanism_test_callback=s['token'];AR_RESULT={'victory_test_started':True}
