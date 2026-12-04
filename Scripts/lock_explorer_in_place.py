import unreal
rows=[]
for n in ['Explorer_MF_Unarmed_Jog_Fwd','Explorer_MM_Jump','Explorer_MM_Dash']:
 a=unreal.load_asset('/Game/ArabianRunner/Animations/'+n)
 a.set_editor_property('enable_root_motion',True);a.set_editor_property('force_root_lock',True);a.set_editor_property('root_motion_root_lock',unreal.RootMotionRootLock.REF_POSE)
 unreal.EditorAssetLibrary.save_loaded_asset(a,only_if_is_dirty=False);rows.append(n)
AR_RESULT={'root_reference_lock_saved':rows}
