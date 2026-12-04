import unreal,json,pathlib
world=unreal.EditorLevelLibrary.get_game_world();pawn=unreal.GameplayStatics.get_player_pawn(world,0);art=pawn.get_editor_property('art');result={'art':str(art),'ready':pawn.get_editor_property('art_ready')}
for n in ['meta_human','explorer','run','jump','slide']:result[n]=str(art.get_editor_property(n))
result['characters']=[{'name':a.get_name(),'hidden':a.get_editor_property('hidden'),'location':str(a.get_actor_location())} for a in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.Actor) if 'MH_Explorer' in a.get_class().get_name()]
(pathlib.Path(unreal.Paths.project_dir())/'Saved'/'PlayerRuntimeProbe.json').write_text(json.dumps(result,indent=2));AR_RESULT=result
