import unreal, pathlib, json, time
world=unreal.EditorLevelLibrary.get_game_world()
if not world: raise RuntimeError('Start Play before running this observer.')
pawn=unreal.GameplayStatics.get_player_pawn(world,0)
if not pawn: raise RuntimeError('No runtime pawn exists.')
report={'pawn_class':pawn.get_class().get_name(),'max_jump_height':0.0,'min_slide_height':0.0,'lanes_seen':[],'max_distance':0.0,'max_speed':0.0,'pause_seen':False,'game_over_seen':False,'restart_seen':False,'max_pursuit':0.0,'max_component_count':0}
state={'previous_distance':0.0,'started':time.monotonic(),'last_write':0.0,'token':None}
path=pathlib.Path(unreal.Paths.project_dir())/'Saved'/'GameplayAcceptance.json'
def sample(_delta):
    try:
        d=pawn.get_editor_property('distance')
        z=pawn.get_editor_property('explorer').get_editor_property('relative_location').z
        y=pawn.get_editor_property('explorer').get_editor_property('relative_location').y
        report['max_jump_height']=max(report['max_jump_height'],z)
        report['min_slide_height']=min(report['min_slide_height'],z)
        report['max_distance']=max(report['max_distance'],d)
        report['max_speed']=max(report['max_speed'],pawn.get_editor_property('speed'))
        report['max_pursuit']=max(report['max_pursuit'],pawn.get_editor_property('pursuit'))
        report['pause_seen'] |= pawn.get_editor_property('paused')
        report['game_over_seen'] |= pawn.get_editor_property('dead')
        lane=round(y/260)
        if lane not in report['lanes_seen']: report['lanes_seen'].append(lane)
        if state['previous_distance']>100 and d<state['previous_distance']-100: report['restart_seen']=True
        state['previous_distance']=d
        report['max_component_count']=max(report['max_component_count'],len(pawn.get_components_by_class(unreal.StaticMeshComponent)))
        now=time.monotonic()
        if now-state['last_write']>.5:
            path.write_text(json.dumps(report,indent=2))
            state['last_write']=now
        if now-state['started']>90:
            unreal.unregister_slate_post_tick_callback(state['token'])
    except Exception:
        if state['token']: unreal.unregister_slate_post_tick_callback(state['token'])
if hasattr(unreal,'_ar_acceptance_callback'):
    unreal.unregister_slate_post_tick_callback(unreal._ar_acceptance_callback)
state['token']=unreal.register_slate_post_tick_callback(sample)
unreal._ar_acceptance_callback=state['token']
AR_RESULT={'observing':True,'report':str(path)}
