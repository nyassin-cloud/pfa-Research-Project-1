import unreal,time,pathlib,json
w=unreal.EditorLevelLibrary.get_game_world();p=unreal.GameplayStatics.get_player_pawn(w,0)
try:unreal.get_default_object(unreal.EditorPerformanceSettings).set_editor_property('throttle_cpu_when_not_foreground',False)
except:pass
def act(n):unreal.SystemLibrary.execute_console_command(w,'ar.qa.Action '+n)
act('start');s={'lane':0,'begin':time.monotonic(),'token':None,'acted':set(),'previous_pursuit':.22};r={'immunity_enabled':False,'complete':False,'damage_events':0,'full_width_waves_seen':0,'wave_actions':0,'max_speed':0,'trap_types':[]};out=pathlib.Path(unreal.Paths.project_dir())/'Saved/ChallengeCoinRun.json'
def tick(dt):
 try:
  d=p.get_editor_property('distance');v=p.get_editor_property('speed');r['max_speed']=max(r['max_speed'],v);coins=[];rows={}
  for c in p.get_components_by_class(unreal.StaticMeshComponent):
   m=c.get_editor_property('static_mesh');t=c.get_editor_property('relative_location')
   if not m:continue
   name=m.get_name()
   if name=='Sphere' and c.get_editor_property('relative_scale3d').x<.3 and t.x>200:coins.append(t)
   if name in ['SM_Trap_RetractingSpikes','SM_Trap_DropGate','SM_Trap_DartVolley','SM_Trap_CrescentPendulum']:
    if name not in r['trap_types']:r['trap_types'].append(name)
    if t.x>0 and name in ['SM_Trap_RetractingSpikes','SM_Trap_DropGate']:rows.setdefault((name,round(t.x/50)),[]).append((c,t))
  if coins:
   lane=round(min(coins,key=lambda t:t.x).y/260)
   while s['lane']<lane:act('right');s['lane']+=1
   while s['lane']>lane:act('left');s['lane']-=1
  for (name,_),row in rows.items():
   if len(set(round(t.y/260) for c,t in row))==3:
    key='|'.join(sorted(c.get_name() for c,t in row))
    if key not in s['acted'] and 0<row[0][1].x/v<.30:
     act('jump' if name=='SM_Trap_RetractingSpikes' else 'slide');s['acted'].add(key);r['full_width_waves_seen']+=1;r['wave_actions']+=1
  pursuit=p.get_editor_property('pursuit')
  if pursuit-s['previous_pursuit']>.15:r['damage_events']+=1
  s['previous_pursuit']=pursuit;r.update(distance_cm=d,coins=p.get_editor_property('coins'),dead=p.get_editor_property('dead'),reason=str(p.get_editor_property('prompt')),wall_seconds=time.monotonic()-s['begin'])
  if r['wall_seconds']>42 or r['dead']:
   r['complete']=True;r['checkpoints_cleared']=int(d/40000) if not r['dead'] else max(0,int(d/40000)-(1 if r['reason'].startswith('COIN') else 0));act('pause');unreal.unregister_slate_post_tick_callback(s['token'])
  out.write_text(json.dumps(r,indent=2))
 except Exception as e:r['error']=str(e);out.write_text(json.dumps(r,indent=2));unreal.unregister_slate_post_tick_callback(s['token'])
s['token']=unreal.register_slate_post_tick_callback(tick);unreal._mechanism_test_callback=s['token'];AR_RESULT={'challenge_test_started':True}
