import unreal,json,pathlib
world=unreal.EditorLevelLibrary.get_game_world()
pawn=unreal.GameplayStatics.get_player_pawn(world,0)
state={'samples':0,'max_trap_components':0,'tall_barrier_seen':False,'speed':0,'damage_suppressed_for_pattern_inspection':True}
path=pathlib.Path(unreal.Paths.project_dir())/'Saved'/'TrapRuntimeValidation.json'
def check(dt):
    pawn.set_editor_property('pursuit',.14)
    state['samples']+=1
    state['speed']=pawn.get_editor_property('speed')
    comps=pawn.get_components_by_class(unreal.StaticMeshComponent)
    state['max_trap_components']=max(state['max_trap_components'],len(comps))
    for c in comps:
        mesh=c.get_editor_property('static_mesh')
        if mesh:
            scale=c.get_editor_property('relative_scale3d')
            # The tall obstacle's authored height is 360cm; keep smoke/ground out.
            bounds=mesh.get_bounds()
            if abs(bounds.box_extent.z*2*scale.z-360)<1 and c.get_editor_property('relative_location').x>0:
                state['tall_barrier_seen']=True
    path.write_text(json.dumps(state,indent=2))
    if state['speed']>=2400 or pawn.get_editor_property('dead'):
        unreal.unregister_slate_post_tick_callback(unreal._trap_check)
unreal._trap_check=unreal.register_slate_post_tick_callback(check)
AR_RESULT={'inspection_started':True}
