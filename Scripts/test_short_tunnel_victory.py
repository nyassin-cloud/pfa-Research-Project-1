import unreal,time,pathlib,json
r=pathlib.Path(unreal.Paths.project_dir());s={'stage':0,'since':time.monotonic(),'token':None};report={'boundary_test_uses_199_initial_coins':True}
def action(w,a):unreal.SystemLibrary.execute_console_command(w,'ar.qa.Action '+a)
def tick(dt):
 try:
  w=unreal.EditorLevelLibrary.get_game_world()
  if not w:return
  p=unreal.GameplayStatics.get_player_pawn(w,0)
  if not p:return
  now=time.monotonic();age=now-s['since']
  if s['stage']==0:
   action(w,'start');p.set_editor_property('coins',199);cs=[c for c in p.get_components_by_class(unreal.StaticMeshComponent) if c.get_material(0) and c.get_material(0).get_name()=='M_RelicGold'];cs.sort(key=lambda c:c.get_editor_property('relative_location').x);lane=round(cs[0].get_editor_property('relative_location').y/260)
   if lane<0:action(w,'left')
   if lane>0:action(w,'right')
   s.update(stage=1,since=now)
  elif s['stage']==1 and p.get_editor_property('escaping'):
   report['200_starts_escape_not_win']=not p.get_editor_property('won');s.update(stage=2,since=now,entrance=p.get_editor_property('escape_entrance'))
  elif s['stage']==2 and p.get_editor_property('won'):
   depth=p.get_editor_property('distance')-s['entrance'];report['victory_inside_early']=2500<=depth<=4000;report['depth_into_tunnel_cm']=depth;report['far_end_not_required']=depth<16800;a=next(a for a in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.SkeletalMeshActor) if 'AR_JinnCreature' in [str(t) for t in a.tags]);report['jinn_stopped_outside']=a.get_actor_location().x<s['entrance'];unreal.SystemLibrary.execute_console_command(w,'HighResShot 1280x720');report['complete']=True;(r/'Saved/ShortTunnelVictoryValidation.json').write_text(json.dumps(report,indent=2));unreal.unregister_slate_post_tick_callback(s['token'])
  elif age>25:raise RuntimeError('Short escape timed out')
 except Exception as e:
  report['error']=str(e);(r/'Saved/ShortTunnelVictoryValidation.json').write_text(json.dumps(report,indent=2));unreal.unregister_slate_post_tick_callback(s['token'])
s['token']=unreal.register_slate_post_tick_callback(tick);unreal._mechanism_test_callback=s['token'];AR_RESULT={'short_escape_test_started':True}
