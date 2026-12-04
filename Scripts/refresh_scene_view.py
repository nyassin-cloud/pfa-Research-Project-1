import unreal
unreal.EditorLevelLibrary.editor_invalidate_viewports()
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
AR_RESULT={'viewport_refreshed':True}
