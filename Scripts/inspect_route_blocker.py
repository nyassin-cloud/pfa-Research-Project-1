import unreal,json,pathlib
world=unreal.EditorLevelLibrary.get_game_world();result=[]
for a in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.Actor):
 if a.get_name()=='StaticMeshActor_280':
  o,e=a.get_actor_bounds(False);result.append({'name':a.get_name(),'label':a.get_actor_label(),'position':str(a.get_actor_location()),'bounds_center':str(o),'bounds_extent':str(e),'tags':[str(t) for t in a.tags],'meshes':[str(c.get_editor_property('static_mesh')) for c in a.get_components_by_class(unreal.StaticMeshComponent)]})
(pathlib.Path(unreal.Paths.project_dir())/'Saved'/'UnexpectedRouteBlocker.json').write_text(json.dumps(result,indent=2));AR_RESULT=result
