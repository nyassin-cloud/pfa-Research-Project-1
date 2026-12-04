import unreal,pathlib,json
world=unreal.EditorLevelLibrary.get_game_world()
if not world:raise RuntimeError('No game world for solid collision checks')
unreal.SystemLibrary.execute_console_command(world,'ar.qa.Action probe');AR_RESULT={'probe_requested':True}
