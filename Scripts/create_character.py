"""Create an editable MetaHuman source asset; never substitute a mannequin.

Rigging, texture acquisition, wardrobe and runtime assembly are separate steps.
This script does not contact MetaHuman Cloud or open authentication dialogs.
"""
import unreal

if not hasattr(unreal, 'MetaHumanCharacterFactoryNew'):
    raise RuntimeError('MetaHuman Creator plugin is not loaded.')
garment_path = '/MetaHumanCharacter/Optional/Clothing/WI_DefaultGarment'
if not unreal.EditorAssetLibrary.does_asset_exist(garment_path):
    raise RuntimeError('MetaHuman Creator Core Data is missing. Install the optional '
                       'engine component before creating the production character. '
                       'No placeholder character was generated.')

asset_path = '/Game/ArabianRunner/Characters/Source/MH_Runner'
character = unreal.load_asset(asset_path) if unreal.EditorAssetLibrary.does_asset_exist(asset_path) else None
if character is None:
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    character = tools.create_asset('MH_Runner', '/Game/ArabianRunner/Characters/Source',
                                   unreal.MetaHumanCharacter,
                                   unreal.new_object(type=unreal.MetaHumanCharacterFactoryNew))
if character is None:
    raise RuntimeError('MetaHuman source creation failed. Check editor logs.')
unreal.EditorAssetLibrary.save_loaded_asset(character)
AR_RESULT = {'source_asset': character.get_path_name(), 'rigged': False,
             'wardrobe_finished': False, 'runtime_assembled': False,
             'cloud_requests_made': False,
             'next': 'Author appearance and wardrobe, rig, acquire production textures, then assemble.'}
