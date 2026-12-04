import unreal,json,pathlib,time
w=unreal.EditorLevelLibrary.get_game_world();p=unreal.GameplayStatics.get_player_pawn(w,0)
unreal.SystemLibrary.execute_console_command(w,'ar.qa.Action start')
start=time.monotonic();token=[None]
def tick(dt):
 if time.monotonic()-start<1.5:return
 unreal.SystemLibrary.execute_console_command(w,'ar.qa.Action pause')
 camera=p.get_editor_property('camera');jinn=next((c for c in p.get_components_by_class(unreal.StaticMeshComponent) if c.get_editor_property('static_mesh') and c.get_editor_property('relative_scale3d').z==4),None)
 r={'camera':str(camera.get_editor_property('relative_location')),'fov':camera.field_of_view,'jinn':str(jinn.get_editor_property('relative_location')) if jinn else None,'art_ready':p.get_editor_property('art_ready'),'distance':p.get_editor_property('distance')}
 (pathlib.Path(unreal.Paths.project_dir())/'Saved'/'CloserCameraValidation.json').write_text(json.dumps(r,indent=2));unreal.unregister_slate_post_tick_callback(token[0])
token[0]=unreal.register_slate_post_tick_callback(tick);AR_RESULT={'framing_check_started':True}
