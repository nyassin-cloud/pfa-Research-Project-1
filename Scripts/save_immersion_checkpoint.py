import unreal
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
AR_RESULT={'saved':True}
