"""Run after the native module is compiled and the editor restarted."""
import unreal, pathlib, json
ROOT = pathlib.Path(unreal.Paths.project_dir())
art_class = getattr(unreal, 'RunnerArt', None)
if not art_class:
    raise RuntimeError('Build the ArabianRunnerEditor module and restart Unreal first.')
folder = '/Game/ArabianRunner/Data'
unreal.EditorAssetLibrary.make_directory(folder)
art = unreal.load_asset(folder + '/DA_RunnerArt')
if not art:
    factory = unreal.DataAssetFactory()
    factory.set_editor_property('data_asset_class', art_class)
    art = unreal.AssetToolsHelpers.get_asset_tools().create_asset('DA_RunnerArt', folder, art_class, factory)
paths = {
    'ground':'/Game/Scene_QuarrySlate/Assets/Custom/Qua_Sla_Ground_01/SM_Qua_Sla_Ground_01',
    'rock':'/Game/Scene_QuarrySlate/Assets/MS/3D/Qua_Sla_Rock_M_01/SM_Qua_Sla_Rock_M_01',
    'ledge':'/Game/Scene_QuarrySlate/Assets/MS/3D/Qua_Sla_Ledge_Rock_L_01/SM_Qua_Sla_Ledge_Rock_L_01',
    'smoke':'/Game/ArabianRunner/Materials/M_JinnSmoke',
    'smoke_volume':'/Game/ArabianRunner/Materials/M_JinnVolume',
    'eye_glow':'/Game/ArabianRunner/Materials/M_JinnEyes',
    'warning':'/Game/ArabianRunner/Materials/M_DartWarning',
    'gold':'/Game/ArabianRunner/Materials/M_RelicGold',
}
for key, path in paths.items():
    asset = unreal.load_asset(path)
    if not asset:
        raise RuntimeError('Missing required runtime asset: ' + path)
    art.set_editor_property(key, asset)
unreal.EditorAssetLibrary.save_loaded_asset(art)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
world.get_world_settings().set_editor_property('default_game_mode', unreal.RunnerGameMode.static_class())
saved = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
AR_RESULT = {'saved':saved, 'art':art.get_path_name(), 'character_ready':False}
(ROOT/'Saved'/'RuntimeConfiguration.json').write_text(json.dumps(AR_RESULT, indent=2))
