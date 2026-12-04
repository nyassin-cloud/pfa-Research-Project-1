import unreal
rows=[]
for n in ['Explorer_MF_Unarmed_Jog_Fwd','Explorer_MM_Jump','Explorer_MM_Dash']:
 a=unreal.load_asset('/Game/ArabianRunner/Animations/'+n)
 rows.append({'name':n,'root_motion':a.get_editor_property('enable_root_motion'),'force_lock':a.get_editor_property('force_root_lock'),'lock':str(a.get_editor_property('root_motion_root_lock')),'length':a.get_play_length()})
AR_RESULT={'animations':rows,'library_api':[n for n in dir(unreal.AnimationLibrary) if 'bone_pose' in n or 'track' in n]}