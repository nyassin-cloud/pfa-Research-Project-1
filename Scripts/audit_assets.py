"""Local-only asset/API audit. No cloud rigging, downloads or GUI operations."""
import json
import pathlib
import traceback
import unreal

root = pathlib.Path(unreal.Paths.project_dir())
destination = root / 'Saved' / 'BackgroundAudit' / 'asset-audit.json'
destination.parent.mkdir(parents=True, exist_ok=True)
report = {
    'engine_version': unreal.SystemLibrary.get_engine_version(),
    'project_dir': str(root),
    'mode': 'unattended commandlet; NullRHI; no screen control',
    'network_operations': [],
    'character_complete': False,
    'realism_verified': False,
    'errors': [],
}

def save():
    destination.write_text(json.dumps(report, indent=2), encoding='utf-8')

save()
try:
    registry = unreal.AssetRegistryHelpers.get_asset_registry()
    registry.search_all_assets(True)
    report['metahuman_api'] = {
        name: hasattr(unreal, name) for name in (
            'MetaHumanCharacter', 'MetaHumanCharacterFactoryNew',
            'MetaHumanCharacterEditorSubsystem', 'MetaHumanCharacterAutoRiggingRequestParams',
            'MetaHumanCharacterEditorBuildParameters', 'NiagaraSystem',
            'BlueprintEditorLibrary', 'SubobjectDataSubsystem',
        )
    }
    assets = registry.get_assets_by_path('/MetaHumanCharacter', recursive=True)
    report['metahuman_asset_count'] = len(assets)
    report['metahuman_assets'] = [str(a.package_name) for a in assets]
    report['wardrobe_candidates'] = [str(a.package_name) for a in assets if any(
        word in str(a.asset_name).lower() for word in ('garment', 'outfit', 'preset', 'wardrobe'))]
    report['base_meshes'] = {}
    for path in (
        '/MetaHumanCharacter/Body/IdentityTemplate/SKM_Body',
        '/MetaHumanCharacter/Face/SKM_Face',
        '/MetaHumanCharacter/Optional/Clothing/WI_DefaultGarment',
    ):
        report['base_meshes'][path] = unreal.EditorAssetLibrary.does_asset_exist(path)
    if hasattr(unreal, 'MetaHumanCharacterEditorSubsystem'):
        subsystem = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
        report['subsystem_available'] = subsystem is not None
        report['subsystem_methods'] = [x for x in dir(subsystem) if not x.startswith('_')]
    report['editor_scripting_methods'] = [x for x in dir(unreal.BlueprintEditorLibrary) if not x.startswith('_')]
    report['level_api'] = [name for name in dir(unreal) if any(word in name for word in ('Landscape', 'Fbx', 'MaterialEditing', 'EditorLevel', 'StaticMeshEditor', 'Interchange'))]
    report['finished'] = True
except Exception:
    report['errors'].append(traceback.format_exc())
    report['finished'] = False
finally:
    save()
unreal.log('Arabian Runner local audit saved to ' + str(destination))

# Read-only inventory of existing user projects; never change the source folders.
request = globals().get('AR_REQUEST', {})
if request.get('inspect_sources'):
    sources = []
    for folder in ('F:/Unreal/desert', 'F:/Unreal/AfricanQuarry', 'E:/myMCP_58'):
        entry = {'folder': folder, 'available': False}
        try:
            content = pathlib.Path(folder) / 'Content'
            entry['available'] = content.is_dir()
            if entry['available']:
                entry['top_folders'] = [p.name for p in content.iterdir() if p.is_dir()]
                entry['maps'] = [str(p.relative_to(content)) for p in content.rglob('*.umap')][:30]
                entry['static_mesh_candidates'] = [str(p.relative_to(content)) for p in content.rglob('*.uasset') if p.name.startswith(('SM_', 'S_', 'SK_', 'SKM_'))][:100]
        except Exception as error:
            entry['error'] = str(error)
        sources.append(entry)
    report['source_projects'] = sources
    save()
    AR_RESULT = {'source_projects': sources}

if request.get('build_starter_level'):
    import runpy
    namespace = runpy.run_path(str(root / 'Scripts' / 'build_starter_level.py'))
    AR_RESULT = namespace.get('AR_RESULT', {})
if request.get('scene_action'):
    import runpy
    namespace = runpy.run_path(str(root / 'Scripts' / 'build_starter_level.py'), init_globals={'AR_REQUEST': request})
    AR_RESULT = namespace['AR_RESULT']

if request.get('game_action'):
    import runpy
    namespace = runpy.run_path(str(root / 'Scripts' / request['game_action']), init_globals={'AR_REQUEST':request})
    AR_RESULT = namespace.get('AR_RESULT', {})
