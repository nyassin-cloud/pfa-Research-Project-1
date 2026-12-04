import unreal,pathlib,json,time
w=unreal.EditorLevelLibrary.get_game_world();p=unreal.GameplayStatics.get_player_pawn(w,0)
a=next(a for a in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.SkeletalMeshActor) if 'AR_JinnCreature' in [str(t) for t in a.tags]);c=a.skeletal_mesh_component;b=c.get_editor_property('skeletal_mesh_asset').get_bounds();scale=260/(b.box_extent.z*2);a.set_actor_scale3d(unreal.Vector(scale,scale,scale))
unreal.SystemLibrary.execute_console_command(w,'ar.qa.Action release')
if p.get_editor_property('paused'):unreal.SystemLibrary.execute_console_command(w,'ar.qa.Action pause')
# End the previous run naturally before measuring a clean restart.
s={'stage':0,'since':time.monotonic(),'token':None};report={}
def action(a):unreal.SystemLibrary.execute_console_command(w,'ar.qa.Action '+a)
def tick(dt):
 try:
  age=time.monotonic()-s['since']
  if s['stage']==0 and p.get_editor_property('dead'):action('run');s.update(stage=1,since=time.monotonic())
  elif s['stage']==1 and age>1:
   offset=a.get_actor_location()-p.get_actor_location();report['running_gap_cm']=-offset.x;report['running_gap_clear']=offset.x < -330;action('release');s.update(stage=2,since=time.monotonic())
  elif s['stage']==2 and age>1:
   gap=-(a.get_actor_location()-p.get_actor_location()).x;report['closing_gap_cm']=gap;report['gap_closes']=gap<report['running_gap_cm'];report['still_separated']=gap>250;unreal.SystemLibrary.execute_console_command(w,'HighResShot 1280x720');s.update(stage=3,since=time.monotonic())
  elif s['stage']==3 and p.get_editor_property('dead'):
   s.update(stage=4,since=time.monotonic(),position=c.get_position());report['catch_gap_cm']=-(a.get_actor_location()-p.get_actor_location()).x
  elif s['stage']==4 and age>.5:
   report['stops_animating_after_catch']=abs(c.get_position()-s['position'])<.001;report['complete']=True;pathlib.Path(unreal.Paths.project_saved_dir()+'JinnGapValidation.json').write_text(json.dumps(report,indent=2));unreal.unregister_slate_post_tick_callback(s['token'])
 except Exception as e:
  report['error']=str(e);pathlib.Path(unreal.Paths.project_saved_dir()+'JinnGapValidation.json').write_text(json.dumps(report,indent=2));unreal.unregister_slate_post_tick_callback(s['token'])
s['token']=unreal.register_slate_post_tick_callback(tick);unreal._mechanism_test_callback=s['token'];AR_RESULT={'gap_test_started':True}
