import unreal,pathlib,json
art=unreal.load_asset('/Game/ArabianRunner/Data/DA_RunnerArt')
cls=unreal.EditorAssetLibrary.load_blueprint_class('/Game/ArabianRunner/Characters/Assembled/MH_Explorer/BP_MH_Explorer');art.set_editor_property('meta_human',cls)
for key,name in [('run','Explorer_MF_Unarmed_Jog_Fwd'),('jump','Explorer_MM_Jump'),('slide','Explorer_MM_Dash')]:
 a=unreal.load_asset('/Game/ArabianRunner/Animations/'+name)
 if not a:raise RuntimeError('Missing animation: '+name)
 art.set_editor_property(key,a)
result={'saved':unreal.EditorAssetLibrary.save_loaded_asset(art,only_if_is_dirty=False),'meta_human':str(art.get_editor_property('meta_human')),'run':str(art.get_editor_property('run'))}
if not result['saved']:raise RuntimeError('Player art data asset did not save')
AR_RESULT=result
