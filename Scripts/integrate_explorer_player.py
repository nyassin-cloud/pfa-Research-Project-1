import unreal,json,pathlib
root=pathlib.Path(unreal.Paths.project_dir());art=unreal.load_asset('/Game/ArabianRunner/Data/DA_RunnerArt');bp='/Game/ArabianRunner/Characters/Assembled/MH_Explorer/BP_MH_Explorer';cls=unreal.EditorAssetLibrary.load_blueprint_class(bp)
if not cls:raise RuntimeError('MetaHuman Blueprint is not compiled')
art.set_editor_property('meta_human',cls)
for key,name in [('run','Explorer_MF_Unarmed_Jog_Fwd'),('jump','Explorer_MM_Jump'),('slide','Explorer_MM_Dash')]:
 anim=unreal.load_asset('/Game/ArabianRunner/Animations/'+name)
 if not anim:raise RuntimeError('Missing retargeted animation: '+name)
 anim.set_editor_property('enable_root_motion',False);anim.set_editor_property('force_root_lock',True)
 unreal.EditorAssetLibrary.save_loaded_asset(anim);art.set_editor_property(key,anim)
unreal.EditorAssetLibrary.save_loaded_asset(art,only_if_is_dirty=False)
actor=unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_class(cls,unreal.Vector(0,0,0))
parts=[{'name':c.get_name(),'mesh':str(c.get_editor_property('skeletal_mesh_asset')),'rotation':str(c.get_editor_property('relative_rotation'))} for c in actor.get_components_by_class(unreal.SkeletalMeshComponent)]
AR_RESULT={'metahuman':bp,'parts':parts,'assigned':True,'slide_animation':'Retargeted low dash; dedicated slide animation still needs visual review'}
(root/'Saved'/'PlayerIntegration.json').write_text(json.dumps(AR_RESULT,indent=2))
