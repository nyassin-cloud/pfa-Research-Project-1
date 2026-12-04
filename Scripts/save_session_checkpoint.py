import unreal,pathlib,json
if unreal.EditorLevelLibrary.get_game_world():raise RuntimeError('Play session has not ended yet; scene was not saved from PIE.')
levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
saved=levels.save_current_level()
unreal.EditorLevelLibrary.set_level_viewport_camera_info(unreal.Vector(-1050,80,650),unreal.Rotator(pitch=-17,yaw=0));unreal.EditorLevelLibrary.editor_invalidate_viewports()
AR_RESULT={'scene_saved':saved,'play_stopped':True}
