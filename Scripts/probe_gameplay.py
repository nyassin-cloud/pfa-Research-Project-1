import unreal,json,pathlib
world=unreal.EditorLevelLibrary.get_game_world()
if not world: raise RuntimeError('No play world is active.')
pawn=unreal.GameplayStatics.get_player_pawn(world,0)
if not pawn: raise RuntimeError('No player pawn exists.')
result={'class':pawn.get_class().get_name(),'world_position':str(pawn.get_actor_location())}
for name in ['distance','speed','pursuit','coins','score','best','running','dead','paused','art_ready']:
    result[name]=pawn.get_editor_property(name)
result['explorer_relative_position']=str(pawn.get_editor_property('explorer').get_editor_property('relative_location'))
path=pathlib.Path(unreal.Paths.project_dir())/'Saved'/'GameplayProbes'
path.mkdir(exist_ok=True)
name=globals().get('AR_REQUEST',{}).get('probe','state')
(path/(name+'.json')).write_text(json.dumps(result,indent=2))
AR_RESULT=result
