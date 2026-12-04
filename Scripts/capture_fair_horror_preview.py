import unreal,time
w=unreal.EditorLevelLibrary.get_game_world();p=unreal.GameplayStatics.get_player_pawn(w,0)
if not p.get_editor_property('won') and not p.get_editor_property('dead'):raise RuntimeError('Full run still active; preview not started')
unreal.SystemLibrary.execute_console_command(w,'ar.qa.Action start');s={'token':None,'since':time.monotonic(),'captured':False}
def tick(dt):
 age=time.monotonic()-s['since']
 if age>2 and not s['captured']:unreal.SystemLibrary.execute_console_command(w,'HighResShot 1280x720');s['captured']=True
 if age>2.7:unreal.SystemLibrary.execute_console_command(w,'ar.qa.Action pause');unreal.unregister_slate_post_tick_callback(s['token'])
s['token']=unreal.register_slate_post_tick_callback(tick);unreal._mechanism_test_callback=s['token'];AR_RESULT={'preview_started':True}
