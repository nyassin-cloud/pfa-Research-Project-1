import unreal,time
w=unreal.EditorLevelLibrary.get_game_world();unreal.SystemLibrary.execute_console_command(w,'ar.qa.Action pause');s={'token':None,'since':time.monotonic(),'capture':False}
def tick(dt):
 age=time.monotonic()-s['since']
 if age>.3 and not s['capture']:unreal.SystemLibrary.execute_console_command(w,'HighResShot 1280x720');s['capture']=True
 if age>.9:unreal.SystemLibrary.execute_console_command(w,'ar.qa.Action pause');unreal.unregister_slate_post_tick_callback(s['token'])
s['token']=unreal.register_slate_post_tick_callback(tick);unreal._mechanism_test_callback=s['token'];AR_RESULT={'recapture_started':True}
