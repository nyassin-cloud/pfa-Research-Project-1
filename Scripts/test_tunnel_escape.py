import unreal,time,pathlib,json
r=pathlib.Path(unreal.Paths.project_dir());s={'stage':0,'since':time.monotonic(),'token':None};report={'coins_positioned_at_199_for_boundary':True}
def action(w,a):unreal.SystemLibrary.execute_console_command(w,'ar.qa.Action '+a)
def tick(dt):
 try:
  w=unreal.EditorLevelLibrary.get_game_world()
  if not w:return
  p=unreal.GameplayStatics.get_player_pawn(w,0)
  if not p:return
  now=time.monotonic();age=now-s['since'];stage=s['stage']
  if stage==0:
   action(w,'start');p.set_editor_property('coins',199);cs=[c for c in p.get_components_by_class(unreal.StaticMeshComponent) if c.get_material(0) and c.get_material(0).get_name()=='M_RelicGold'];cs.sort(key=lambda c:c.get_editor_property('relative_location').x);lane=round(cs[0].get_editor_property('relative_location').y/260)
   if lane<0:action(w,'left')
   if lane>0:action(w,'right')
   s.update(stage=1,since=now)
  elif stage==1 and p.get_editor_property('escaping'):
   report['200_starts_escape_not_win']=p.get_editor_property('coins')==200 and not p.get_editor_property('won');report['tunnel_meshes']=len([c for c in p.get_components_by_class(unreal.StaticMeshComponent) if c.get_editor_property('static_mesh') and c.get_editor_property('static_mesh').get_name()=='SM_EscapeVault']);report['torch_lights']=len(p.get_components_by_class(unreal.PointLightComponent));report['run_continues']=p.get_editor_property('running');s.update(stage=2,since=now,entrance=p.get_editor_property('escape_entrance'),exit=p.get_editor_property('escape_exit'),health=p.get_editor_property('health'));unreal.SystemLibrary.execute_console_command(w,'HighResShot 1280x720')
  elif stage==2 and p.get_editor_property('distance')>s['entrance']+3000:
   report['entered_tunnel_before_win']=not p.get_editor_property('won');a=next(a for a in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.SkeletalMeshActor) if 'AR_JinnCreature' in [str(t) for t in a.tags]);report['jinn_stopped_outside']=a.get_actor_location().x<s['entrance'] and a.skeletal_mesh_component.get_editor_property('pause_anims');report['gate_closed']=all(min(abs(c.get_world_location().z-z) for z in [425,100,400,700])<1 for c in p.get_components_by_class(unreal.StaticMeshComponent) if c.get_material(0) and c.get_material(0).get_name()=='M_Trap_Iron' and abs(c.get_world_location().x-s['entrance']-80)<1);unreal.SystemLibrary.execute_console_command(w,'HighResShot 1280x720');s.update(stage=25,since=now)
  elif stage==25 and age>.4:
   action(w,'pause');s.update(stage=3,since=now,distance=p.get_editor_property('distance'))
  elif stage==3 and age>.5:
   report['escape_pause_works']=abs(p.get_editor_property('distance')-s['distance'])<1;action(w,'start');s.update(stage=4,since=now)
  elif stage==4 and p.get_editor_property('won'):
   report['victory_only_after_exit']=p.get_editor_property('distance')>=s['exit'];report['health_preserved']=p.get_editor_property('health')==s['health'];unreal.SystemLibrary.execute_console_command(w,'HighResShot 1280x720');s.update(stage=5,since=now)
  elif stage==5 and age>.6:
   action(w,'start');report['restart_cleans_tunnel']=len([c for c in p.get_components_by_class(unreal.StaticMeshComponent) if c.get_editor_property('static_mesh') and c.get_editor_property('static_mesh').get_name()=='SM_EscapeVault'])==0 and len(p.get_components_by_class(unreal.PointLightComponent))==0 and not p.get_editor_property('escaping');action(w,'pause');report['complete']=True;(r/'Saved/TunnelEscapeValidation.json').write_text(json.dumps(report,indent=2));unreal.unregister_slate_post_tick_callback(s['token'])
  elif age>40:raise RuntimeError('Tunnel test timed out at stage '+str(stage))
 except Exception as e:
  report['error']=str(e);(r/'Saved/TunnelEscapeValidation.json').write_text(json.dumps(report,indent=2));unreal.unregister_slate_post_tick_callback(s['token'])
s['token']=unreal.register_slate_post_tick_callback(tick);unreal._mechanism_test_callback=s['token'];AR_RESULT={'escape_test_started':True}
