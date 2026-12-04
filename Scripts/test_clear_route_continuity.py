import unreal,time,pathlib,json
w=unreal.EditorLevelLibrary.get_game_world();p=unreal.GameplayStatics.get_player_pawn(w,0)
unreal.SystemLibrary.execute_console_command(w,'ar.qa.Action start')
s={'lane':0,'begin':time.monotonic(),'last_distance':0,'elapsed':0,'token':None}
r={'immunity_enabled':False,'complete':False,'damage_events':0};previous=[.22]
out=pathlib.Path(unreal.Paths.project_dir())/'Saved'/'RouteContinuityTest.json'
def tick(dt):
 try:
  d=p.get_editor_property('distance');v=p.get_editor_property('speed');s['elapsed']+=max(0,d-s['last_distance'])/v;s['last_distance']=d
  coins=[]
  for c in p.get_components_by_class(unreal.StaticMeshComponent):
   m=c.get_editor_property('static_mesh');t=c.get_editor_property('relative_location')
   if m and m.get_name()=='Sphere' and c.get_editor_property('relative_scale3d').x<.3 and t.x>250:coins.append(t)
  if coins:
   target=min(coins,key=lambda t:t.x);lane=round(target.y/260)
   while s['lane']<lane:unreal.SystemLibrary.execute_console_command(w,'ar.qa.Action right');s['lane']+=1
   while s['lane']>lane:unreal.SystemLibrary.execute_console_command(w,'ar.qa.Action left');s['lane']-=1
  pursuit=p.get_editor_property('pursuit')
  if pursuit-previous[0]>.15:r['damage_events']+=1
  previous[0]=pursuit
  r.update(distance_cm=d,elapsed_game_seconds=s['elapsed'],dead=p.get_editor_property('dead'),wall_seconds=time.monotonic()-s['begin'])
  if s['elapsed']>40 or r['dead'] or r['wall_seconds']>70:
   r['complete']=True;r['past_two_scene_repeats']=d>96000;unreal.SystemLibrary.execute_console_command(w,'ar.qa.Action pause');unreal.unregister_slate_post_tick_callback(s['token'])
  out.write_text(json.dumps(r,indent=2))
 except Exception as e:
  r['error']=str(e);out.write_text(json.dumps(r));unreal.unregister_slate_post_tick_callback(s['token'])
s['token']=unreal.register_slate_post_tick_callback(tick);unreal._mechanism_test_callback=s['token'];AR_RESULT={'route_test_started':True}
