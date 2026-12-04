import unreal,pathlib,json
for name in ['_ar_acceptance_callback','_trap_check','_mechanism_test_callback']:
 token=getattr(unreal,name,None)
 if token:
  try:unreal.unregister_slate_post_tick_callback(token)
  except Exception:pass
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()
AR_RESULT={'stop_requested':True,'test_callbacks_removed':True}
