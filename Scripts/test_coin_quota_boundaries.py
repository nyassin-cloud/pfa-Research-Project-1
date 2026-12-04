import unreal,time,json,pathlib
w=unreal.EditorLevelLibrary.get_game_world();p=unreal.GameplayStatics.get_player_pawn(w,0)
def action(n):unreal.SystemLibrary.execute_console_command(w,'ar.qa.Action '+n)
action('start');p.set_editor_property('distance',39980.0);p.set_editor_property('coins',19)
s={'stage':0,'start':time.monotonic(),'token':None};r={'test':'native checkpoint boundary conditions','state_positioned_for_boundary_test':True};out=pathlib.Path(unreal.Paths.project_dir())/'Saved/CoinQuotaValidation.json'
def tick(dt):
 try:
  if s['stage']==0 and p.get_editor_property('dead'):
   r['below_target_dies']=True;r['death_reason']=str(p.get_editor_property('prompt'));r['failure_distance']=p.get_editor_property('distance');action('start');p.set_editor_property('distance',39980.0);p.set_editor_property('coins',20);s['stage']=1
  elif s['stage']==1 and p.get_editor_property('distance')>40100:
   r['target_met_survives']=not p.get_editor_property('dead');r['coins']=p.get_editor_property('coins');r['complete']=True;action('start');action('pause');out.write_text(json.dumps(r,indent=2));unreal.unregister_slate_post_tick_callback(s['token'])
  if time.monotonic()-s['start']>12:
   r['error']='Boundary test timed out';out.write_text(json.dumps(r,indent=2));unreal.unregister_slate_post_tick_callback(s['token'])
 except Exception as e:r['error']=str(e);out.write_text(json.dumps(r,indent=2));unreal.unregister_slate_post_tick_callback(s['token'])
s['token']=unreal.register_slate_post_tick_callback(tick);unreal._mechanism_test_callback=s['token'];AR_RESULT={'boundary_test_started':True}
