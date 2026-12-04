import unreal
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
location,rotation=unreal.EditorLevelLibrary.get_level_viewport_camera_info()
AR_RESULT={'world':world.get_path_name(),'actors':len(actors),'camera_before':str(location),'rotation_before':str(rotation)}
if len(actors)>100:
    unreal.EditorLevelLibrary.set_level_viewport_camera_info(unreal.Vector(-2200,-1600,550),unreal.Rotator(pitch=-1,yaw=13))
    AR_RESULT['camera_restored']=True
