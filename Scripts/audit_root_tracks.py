import unreal
rows=[]
for n in ['Explorer_MF_Unarmed_Jog_Fwd','Explorer_MM_Jump','Explorer_MM_Dash']:
 a=unreal.load_asset('/Game/ArabianRunner/Animations/'+n);r={'name':n,'poses':[]}
 for bone in ['root','pelvis']:
  r['poses'].append({'bone':bone,'raw_positions':[str(p) for p in unreal.AnimationLibrary.get_raw_track_position_data(a,bone)[:3]],'pose0':str(unreal.AnimationLibrary.get_bone_pose_for_time(a,bone,0,False)),'pose_mid':str(unreal.AnimationLibrary.get_bone_pose_for_time(a,bone,a.get_play_length()*.5,False))})
 rows.append(r)
AR_RESULT={'tracks':rows,'set_keys_api':str(a.controller.set_bone_track_keys.__doc__)}
