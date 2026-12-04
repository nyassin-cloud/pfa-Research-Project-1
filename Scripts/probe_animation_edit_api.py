import unreal
AR_RESULT={'pose':str(unreal.AnimationLibrary.get_bone_pose_for_time.__doc__),'positions':str(unreal.AnimationLibrary.get_raw_track_position_data.__doc__),'sequence_members':[n for n in dir(unreal.AnimSequence) if any(k in n for k in ['controller','data_model','bone_track'])]}
