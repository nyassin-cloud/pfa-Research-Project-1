import unreal,pathlib
sub=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem);character=unreal.load_asset('/Game/ArabianRunner/Characters/Source/MH_Explorer')
if sub.is_object_added_for_editing(character):sub.remove_object_to_edit(character)
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
 if a.get_class().get_name()=='BP_MH_Explorer_C':unreal.get_editor_subsystem(unreal.EditorActorSubsystem).destroy_actor(a)
character=None
unreal.SystemLibrary.collect_garbage()
loaded=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/ArabianRunner/Maps/ArabianDesert')
unreal.EditorLevelLibrary.set_level_viewport_camera_info(unreal.Vector(-1700,0,1000),unreal.Rotator(pitch=-15,yaw=0))
unreal.EditorLevelLibrary.editor_invalidate_viewports()
AR_RESULT={'scene_loaded':loaded}
