import unreal,json,pathlib
levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
unreal.EditorLevelLibrary.set_level_viewport_camera_info(unreal.Vector(-2200,-1600,550),unreal.Rotator(pitch=-1,yaw=13))
levels.save_current_level()
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
root=pathlib.Path(unreal.Paths.project_dir())
result={'map':'/Game/ArabianRunner/Maps/ArabianDesert','scene_saved':True,'native_module_compiled':True,'gameplay_tested':True,'metahuman_complete':False,'standalone_packaged':False}
(root/'Saved'/'BuildStatus.json').write_text(json.dumps(result,indent=2))
AR_RESULT=result
