"""Create and assemble an actual Epic MetaHuman; no geometric avatar substitutes."""
import unreal, pathlib, json
ROOT=pathlib.Path(unreal.Paths.project_dir())
request=globals().get('AR_REQUEST',{})
action=request.get('character_action','create')
path='/Game/ArabianRunner/Characters/Source/MH_Explorer'
if not unreal.EditorAssetLibrary.does_asset_exist('/MetaHumanCharacter/Optional/Clothing/WI_DefaultGarment'):
    raise RuntimeError('MetaHuman Creator Core Data has not been mounted.')
character=unreal.load_asset(path)
if not character:
    unreal.EditorAssetLibrary.make_directory('/Game/ArabianRunner/Characters/Source')
    character=unreal.AssetToolsHelpers.get_asset_tools().create_asset('MH_Runner','/Game/ArabianRunner/Characters/Source',unreal.MetaHumanCharacter,unreal.MetaHumanCharacterFactoryNew())
    if not character: raise RuntimeError('MetaHuman source creation failed.')
    unreal.EditorAssetLibrary.save_loaded_asset(character)
sub=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
if action!='create' and not sub.is_object_added_for_editing(character):
    if not sub.try_add_object_to_edit(character):
        raise RuntimeError('MetaHuman editing registration failed. Inspect the character editor.')
result={'source':path,'action':action,'high_resolution_textures':character.get_editor_property('has_high_resolution_textures')}
if action=='create':
    if sub.is_object_added_for_editing(character):
        sub.remove_object_to_edit(character)
    unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([character])
elif action=='rig':
    params=unreal.MetaHumanCharacterAutoRiggingRequestParams()
    params.set_editor_property('blocking',False)
    sub.request_auto_rigging(character,params)
    result['rig_requested']=True
elif action=='textures':
    params=unreal.MetaHumanCharacterTextureRequestParams()
    params.set_editor_property('blocking',False)
    sub.request_texture_sources(character,params)
    result['textures_requested']=True
elif action=='assemble':
    if not sub.can_build_meta_human(character,True):
        raise RuntimeError('MetaHuman is not ready for assembly; inspect the character editor status.')
    params=unreal.MetaHumanCharacterEditorBuildParameters()
    params.set_editor_property('pipeline_type',unreal.MetaHumanDefaultPipelineType.OPTIMIZED)
    params.set_editor_property('pipeline_quality',unreal.MetaHumanQualityLevel.HIGH)
    params.set_editor_property('absolute_build_path','/Game/ArabianRunner/Characters/Assembled')
    params.set_editor_property('common_folder_path','/Game/ArabianRunner/Characters/Common')
    params.set_editor_property('animation_system_name','AnimBP')
    sub.build_meta_human(character,params)
    result['assembly_requested']=True
elif action=='status':
    result['can_build']=sub.can_build_meta_human(character,True)
    result['properties']=[name for name in dir(character) if any(w in name for w in ['rig','texture','skin','wardrobe','assembly'])]
else:
    raise RuntimeError('Unsupported MetaHuman action.')
unreal.EditorAssetLibrary.save_loaded_asset(character)
(ROOT/'Saved'/'MetaHumanProgress.json').write_text(json.dumps(result,indent=2))
AR_RESULT=result
