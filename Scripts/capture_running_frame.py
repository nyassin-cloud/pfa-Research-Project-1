import unreal,time
w=unreal.EditorLevelLibrary.get_game_world();unreal.SystemLibrary.execute_console_command(w,'ar.qa.Action pause');start=time.monotonic();token=[None];taken=[False]
def tick(dt):
 if time.monotonic()-start>.1 and not taken[0]:unreal.SystemLibrary.execute_console_command(w,'HighResShot 1280x720');taken[0]=True
 if time.monotonic()-start>.5:unreal.SystemLibrary.execute_console_command(w,'ar.qa.Action pause');unreal.unregister_slate_post_tick_callback(token[0])
token[0]=unreal.register_slate_post_tick_callback(tick);AR_RESULT={'unpaused_capture_requested':True}
