import unreal,time,runpy,pathlib
start=time.monotonic();token=[None]
def tick(dt):
 w=unreal.EditorLevelLibrary.get_game_world()
 if w and unreal.GameplayStatics.get_player_pawn(w,0):
  unreal.unregister_slate_post_tick_callback(token[0]);unreal.SystemLibrary.execute_console_command(w,'ar.qa.Action run');unreal.SystemLibrary.execute_console_command(w,'ar.qa.Action release');runpy.run_path(str(pathlib.Path(unreal.Paths.project_dir())/'Scripts/test_jinn_gap.py'))
 elif time.monotonic()-start>20:unreal.unregister_slate_post_tick_callback(token[0])
token[0]=unreal.register_slate_post_tick_callback(tick);AR_RESULT={'waiting_for_play_world':True}
