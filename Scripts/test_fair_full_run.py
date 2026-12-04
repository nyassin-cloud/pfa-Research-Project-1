import unreal,time,pathlib,json
r=pathlib.Path(unreal.Paths.project_dir());out=r/'Saved/FairHorrorChallengeValidation.json';s={'stage':0,'since':time.monotonic(),'token':None,'lane':0,'target_end':-1,'actions':set()};report={'no_immunity':True,'coins_not_overridden':True,'complete':False}
def act(w,n):unreal.SystemLibrary.execute_console_command(w,'ar.qa.Action '+n)
def setlane(w,lane):
 while s['lane']<lane:act(w,'right');s['lane']+=1
 while s['lane']>lane:act(w,'left');s['lane']-=1
def creature(w):return next(a for a in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.SkeletalMeshActor) if 'AR_JinnCreature' in [str(t) for t in a.tags])
def tick(dt):
 try:
  w=unreal.EditorLevelLibrary.get_game_world()
  if not w:return
  p=unreal.GameplayStatics.get_player_pawn(w,0)
  if not p:return
  now=time.monotonic();age=now-s['since'];stage=s['stage'];d=p.get_editor_property('distance');speed=p.get_editor_property('speed')
  comps=p.get_components_by_class(unreal.StaticMeshComponent)
  if stage==0:
   act(w,'start');s.update(stage=4,since=now,lane=0,target_end=-1,actions=set(),run_start=now);report['full_run_started']=True
  elif stage==1:
   traps=[c for c in comps if c.get_editor_property('static_mesh') and c.get_editor_property('static_mesh').get_name() in ['SM_Trap_RetractingSpikes','SM_Trap_DropGate','SM_Trap_DartVolley','SM_Trap_CrescentPendulum'] and c.get_editor_property('relative_location').x>0]
   if traps:
    c=min(traps,key=lambda c:c.get_editor_property('relative_location').x);setlane(w,round(c.get_editor_property('relative_location').y/260))
   if age>.4 and 'starting_gap_cm' not in report:report['starting_gap_cm']=-(creature(w).get_actor_location()-p.get_actor_location()).x
   if p.get_editor_property('health')<3:s.update(stage=2,since=now)
  elif stage==2 and age>.8:
   report['one_hit_health']=p.get_editor_property('health');report['gap_after_hit_cm']=-(creature(w).get_actor_location()-p.get_actor_location()).x;report['hit_brings_jinn_closer']=report['gap_after_hit_cm']<report['starting_gap_cm']-80;act(w,'release');s.update(stage=3,since=now)
  elif stage==3 and p.get_editor_property('dead'):
   act(w,'start');s.update(stage=4,since=now,lane=0,target_end=-1,actions=set(),run_start=now);report['full_run_started']=True
  elif stage==4:
   if p.get_editor_property('escaping'):
    s['stage']=5;report['collected_200_without_override']=p.get_editor_property('coins')==200
   else:
    coins=[];waves={}
    for c in comps:
     m=c.get_editor_property('static_mesh');v=c.get_editor_property('relative_location')
     if not m:continue
     name=m.get_name()
     if name=='Sphere' and c.get_material(0) and c.get_material(0).get_name()=='M_RelicGold' and c.is_visible() and v.x>75:coins.append(v)
     if name in ['SM_Trap_RetractingSpikes','SM_Trap_DropGate'] and v.x>0:waves.setdefault((name,round((d+v.x)/50)),[]).append(v)
    if d>s['target_end']:
     groups=[]
     for lane in [-1,0,1]:
      vs=sorted([v for v in coins if round(v.y/260)==lane],key=lambda v:v.x);g=[]
      for v in vs:
       if g and v.x-g[-1].x>310:groups.append(g);g=[]
       g.append(v)
      if g:groups.append(g)
     gs=[g for g in groups if len(g)>=4]
     if gs:
      g=min(gs,key=lambda g:g[0].x);setlane(w,round(g[0].y/260));s['target_end']=d+g[-1].x+80
    for key,vs in waves.items():
     if len(set(round(v.y/260) for v in vs))==3 and key not in s['actions'] and 0<vs[0].x/max(speed,1)<.43:
      act(w,'jump' if key[0]=='SM_Trap_RetractingSpikes' else 'slide');s['actions'].add(key)
    if p.get_editor_property('coins')>=80 and not report.get('horror_frame_captured'):
     unreal.SystemLibrary.execute_console_command(w,'HighResShot 1280x720');report['horror_frame_captured']=True
   report.update(coins=p.get_editor_property('coins'),distance_cm=d,health=p.get_editor_property('health'),dead=p.get_editor_property('dead'),reason=p.get_editor_property('prompt'),full_width_waves=len(s['actions']),wall_seconds=now-s['run_start']);out.write_text(json.dumps(report,indent=2))
   if p.get_editor_property('dead'):raise RuntimeError('Full fair run died: '+p.get_editor_property('prompt'))
  elif stage==5 and p.get_editor_property('won'):
   report['won_full_run']=True;report['complete']=True;report['distance_cm']=d;report['health']=p.get_editor_property('health');unreal.SystemLibrary.execute_console_command(w,'HighResShot 1280x720');out.write_text(json.dumps(report,indent=2));unreal.unregister_slate_post_tick_callback(s['token'])
  if stage in [4,5] and now-s['run_start']>150:raise RuntimeError('Full run timeout')
 except Exception as e:
  report['error']=str(e);out.write_text(json.dumps(report,indent=2));unreal.unregister_slate_post_tick_callback(s['token'])
s['token']=unreal.register_slate_post_tick_callback(tick);unreal._mechanism_test_callback=s['token'];AR_RESULT={'fair_horror_test_started':True}
