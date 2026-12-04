import unreal, pathlib, json
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for actor in actors.get_all_level_actors():
    if isinstance(actor,unreal.ExponentialHeightFog):
        comp=actor.get_component_by_class(unreal.ExponentialHeightFogComponent)
        comp.set_editor_property('enable_volumetric_fog',True)
        comp.set_editor_property('volumetric_fog_scattering_distribution',.55)
        comp.set_editor_property('volumetric_fog_extinction_scale',.6)
terrain=unreal.load_asset('/Game/ArabianRunner/Environment/SM_SculptedDesert')
if terrain:
    body=terrain.get_editor_property('body_setup')
    if body:
        body.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        unreal.EditorAssetLibrary.save_loaded_asset(terrain)
root=pathlib.Path(unreal.Paths.project_dir())
source=pathlib.Path('F:/Unreal/desert/Content')
details={}
for name in ['Plants','Fab']:
    folder=source/name
    if folder.is_dir():
        details[name]=[str(p.relative_to(source)) for p in folder.rglob('*.uasset') if p.name.startswith(('SM_','S_'))][:200]
unreal.SystemLibrary.execute_console_command(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(),'ShowFlag.Grid 0')
saved=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
AR_RESULT={'saved':saved,'local_vegetation':details}
(root/'Saved'/'DesertPolish.json').write_text(json.dumps(AR_RESULT,indent=2))
