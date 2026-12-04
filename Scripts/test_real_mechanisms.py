"""Exercise real input actions against spawned trap components, without immunity."""
import unreal,pathlib,json,time,math
world=unreal.EditorLevelLibrary.get_game_world()
try:unreal.get_default_object(unreal.EditorPerformanceSettings).set_editor_property('throttle_cpu_when_not_foreground',False)
except Exception:pass
if not world:raise RuntimeError('No play world')
pawn=unreal.GameplayStatics.get_player_pawn(world,0)
def action(name):unreal.SystemLibrary.execute_console_command(world,'ar.qa.Action '+name)
action('start')
report={'trap_meshes_seen':[],'passed':{'spikes':0,'gate':0,'darts':0,'pendulum':0},'actions':{'jump':0,'slide':0,'left':0,'right':0},'gate_z_min':999,'gate_z_max':0,'spike_extension_min':1,'spike_extension_max':0,'pendulum_roll_min':0,'pendulum_roll_max':0,'damage_events':0,'max_speed':0,'max_height':0,'lowest_head_during_slide':999,'avatar_meshes':[],'damage_trace':[],'immunity_enabled':False,'complete':False}
started_at=time.monotonic()
state={'target':None,'target_kind':None,'commanded_lane':0,'acted':set(),'pursuit':.22,'distance':0,'elapsed':0,'token':None}
path=pathlib.Path(unreal.Paths.project_dir())/'Saved'/'MechanismFunctionalTest.json'
kind_names={'SM_Trap_RetractingSpikes':'spikes','SM_Trap_DropGate':'gate','SM_Trap_DartVolley':'darts','SM_Trap_CrescentPendulum':'pendulum'}
for a in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.Actor):
 if 'BP_MH_Explorer' in a.get_class().get_name() and not a.get_editor_property('hidden'):
  for c in a.get_components_by_class(unreal.SkeletalMeshComponent):
   m=c.get_editor_property('skeletal_mesh_asset')
   if m:report['avatar_meshes'].append(m.get_name())
def move_to(lane):
 while state['commanded_lane']<lane:action('right');report['actions']['right']+=1;state['commanded_lane']+=1
 while state['commanded_lane']>lane:action('left');report['actions']['left']+=1;state['commanded_lane']-=1
def sample(dt):
 try:
  speed=pawn.get_editor_property('speed');distance=pawn.get_editor_property('distance');state['elapsed']+=max(0,distance-state['distance'])/max(1,speed);state['distance']=distance
  report['max_speed']=max(report['max_speed'],speed);pursuit=pawn.get_editor_property('pursuit')
  if pursuit-state['pursuit']>.15:
   report['damage_events']+=1;report['damage_trace'].append({'kind':state['target_kind'],'target':state['target'],'previous_sample':state.get('previous_sample',{}),'distance':distance})
  state['pursuit']=pursuit
  z=pawn.get_editor_property('explorer').get_editor_property('relative_location').z;report['max_height']=max(report['max_height'],z)
  if z<0:
   for a in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.Actor):
    if 'BP_MH_Explorer' in a.get_class().get_name() and not a.get_editor_property('hidden'):
     for c in a.get_components_by_class(unreal.SkeletalMeshComponent):
      if c.get_name()=='Body':report['lowest_head_during_slide']=min(report['lowest_head_during_slide'],c.get_socket_location('head').z-pawn.get_actor_location().z)
  candidates=[]
  for c in pawn.get_components_by_class(unreal.StaticMeshComponent):
   m=c.get_editor_property('static_mesh')
   if not m:continue
   n=m.get_name()
   if n not in kind_names:continue
   if n not in report['trap_meshes_seen']:report['trap_meshes_seen'].append(n)
   p=c.get_editor_property('relative_location');key=c.get_name();kind=kind_names[n]
   if kind=='gate':report['gate_z_min']=min(report['gate_z_min'],p.z);report['gate_z_max']=max(report['gate_z_max'],p.z)
   if kind=='spikes':
    scale=c.get_editor_property('relative_scale3d').z;report['spike_extension_min']=min(report['spike_extension_min'],scale);report['spike_extension_max']=max(report['spike_extension_max'],scale)
   if kind=='pendulum':
    roll=c.get_editor_property('relative_rotation').roll;report['pendulum_roll_min']=min(report['pendulum_roll_min'],roll);report['pendulum_roll_max']=max(report['pendulum_roll_max'],roll)
   if p.x>-260:candidates.append((p.x/(speed+(1800 if kind=='darts' else 0)),key,c,kind))
  if state['target']:
   existing=next((row for row in candidates if row[1]==state['target']),None)
   if existing is None:
    report['passed'][state['target_kind']]+=1;state['target']=None
  if not state['target'] and candidates:
   chosen=min(candidates,key=lambda row:row[0]);state['target']=chosen[1];state['target_kind']=chosen[3]
  chosen=next((row for row in candidates if row[1]==state['target']),None)
  if chosen:
   eta,key,c,kind=chosen;p=c.get_editor_property('relative_location');lane=round(p.y/260)
   if kind=='pendulum':move_to(1 if lane==0 else 0)
   else:
    move_to(lane)
    if key not in state['acted'] and 0<eta<.28:
     command='jump' if kind=='spikes' else 'slide';action(command);report['actions'][command]+=1;state['acted'].add(key)
  state['previous_sample']={'height':z,'lateral':pawn.get_editor_property('explorer').get_editor_property('relative_location').y,'target_x':chosen[2].get_editor_property('relative_location').x if chosen else None}
  report['elapsed_game_seconds']=state['elapsed'];report['dead']=pawn.get_editor_property('dead')
  report['wall_seconds']=time.monotonic()-started_at
  report['distance_cm']=distance
  done=state['elapsed']>36 or report['dead'] or report['wall_seconds']>90
  if done:
   report['complete']=True;report['all_four_types_passed']=all(report['passed'][k]>0 for k in report['passed']);action('pause');unreal.unregister_slate_post_tick_callback(state['token'])
  path.write_text(json.dumps(report,indent=2))
 except Exception as e:
  report['error']=str(e);path.write_text(json.dumps(report,indent=2));unreal.unregister_slate_post_tick_callback(state['token'])
state['token']=unreal.register_slate_post_tick_callback(sample);unreal._mechanism_test_callback=state['token'];AR_RESULT={'test_started':True,'report':str(path)}
