import unreal,pathlib,json
editors=unreal.get_editor_subsystem(unreal.AssetEditorSubsystem)
old=unreal.load_asset('/Game/ArabianRunner/Characters/Source/MH_Runner')
if old: editors.close_all_editors_for_asset(old)
source='/MetaHumanCharacter/Optional/Presets/Lorenzo'
dest='/Game/ArabianRunner/Characters/Source/MH_Explorer'
character=unreal.load_asset(dest)
if not character:
    character=unreal.EditorAssetLibrary.duplicate_asset(source,dest)
if not character: raise RuntimeError('The Epic character preset could not be duplicated.')
unreal.EditorAssetLibrary.save_loaded_asset(character)
editors.open_editor_for_assets([character])
AR_RESULT={'character':dest,'preset':source,'saved':True}
(pathlib.Path(unreal.Paths.project_dir())/'Saved'/'ExplorerPreset.json').write_text(json.dumps(AR_RESULT,indent=2))
