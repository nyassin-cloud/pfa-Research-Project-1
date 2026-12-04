import unreal,json,pathlib
rows=[]
for name in ['Explorer_MF_Unarmed_Jog_Fwd','Explorer_MM_Jump','Explorer_MM_Dash']:
 path='/Game/ArabianRunner/Animations/'+name;a=unreal.load_asset(path)
 backup='/Game/ArabianRunner/Animations/BeforeInPlace/'+name
 if not unreal.EditorAssetLibrary.does_asset_exist(backup):unreal.EditorAssetLibrary.duplicate_asset(path,backup)
 count=round(a.get_play_length()*30)+1;c=a.controller
 c.add_bone_track('root',should_transact=False)
 ok=c.set_bone_track_keys('root',[unreal.Vector(0,0,0)]*count,[unreal.Quat(0,0,0,1)]*count,[unreal.Vector(1,1,1)]*count,should_transact=False)
 if not ok:raise RuntimeError('Could not remove locomotion root track: '+name)
 a.set_editor_property('enable_root_motion',False);a.set_editor_property('force_root_lock',True);unreal.EditorAssetLibrary.save_loaded_asset(a,only_if_is_dirty=False)
 rows.append({'name':name,'keys':count,'root_mid':str(unreal.AnimationLibrary.get_bone_pose_for_time(a,'root',a.get_play_length()*.5,False))})
AR_RESULT={'in_place_tracks':rows};(pathlib.Path(unreal.Paths.project_dir())/'Saved/InPlaceAnimationRepair.json').write_text(json.dumps(AR_RESULT,indent=2))
