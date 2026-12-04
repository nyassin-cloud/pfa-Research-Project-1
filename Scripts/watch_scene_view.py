import unreal
if getattr(unreal,'_ar_view_restore_callback',None):
 try:unreal.unregister_slate_post_tick_callback(unreal._ar_view_restore_callback)
 except Exception:pass
state={'was_playing':bool(unreal.EditorLevelLibrary.get_game_world())}
def restore_camera():
 unreal.EditorLevelLibrary.set_level_viewport_camera_info(unreal.Vector(-1050,80,650),unreal.Rotator(pitch=-17,yaw=0));unreal.EditorLevelLibrary.editor_invalidate_viewports()
def watch(dt):
 playing=bool(unreal.EditorLevelLibrary.get_game_world())
 if state['was_playing'] and not playing:restore_camera()
 state['was_playing']=playing
unreal._ar_view_restore_callback=unreal.register_slate_post_tick_callback(watch)
if not state['was_playing']:restore_camera()
AR_RESULT={'entrance_view_restored':not state['was_playing'],'automatic_return_after_play':True}
