import unreal,pathlib,json,math,random
root=pathlib.Path(unreal.Paths.project_dir());sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);tools=unreal.AssetToolsHelpers.get_asset_tools();rng=random.Random(7013)
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world();report={'warnings':[]}
# Import the real skull/jaw assembly, preserving a 7.4m clear broken lower opening.
t=unreal.AssetImportTask();t.filename=str(root.parent/'SourceAssets'/'Bones'/'SM_AncientOpenMaw.fbx');t.destination_path='/Game/ArabianRunner/Environment';t.automated=True;t.save=True;t.replace_existing=True
ui=unreal.FbxImportUI();ui.import_mesh=True;ui.import_as_skeletal=False;ui.import_materials=False;ui.import_textures=False;ui.static_mesh_import_data.combine_meshes=True;ui.static_mesh_import_data.auto_generate_collision=False;ui.static_mesh_import_data.build_nanite=False;ui.static_mesh_import_data.generate_lightmap_u_vs=False;ui.static_mesh_import_data.normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_COMPUTE_NORMALS;t.options=ui;tools.import_asset_tasks([t])
maw=next((unreal.load_asset(p) for p in t.imported_object_paths if isinstance(unreal.load_asset(p),unreal.StaticMesh)),None)
if not maw:raise RuntimeError('Animal jaw gate import failed')
bone=unreal.load_asset('/Game/ArabianRunner/Materials/M_WeatheredBone')
for i in range(len(maw.static_materials)):maw.set_material(i,bone)
bs=maw.get_editor_property('body_setup');bs.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
unreal.EditorAssetLibrary.save_loaded_asset(maw,only_if_is_dirty=False)
for a in list(sub.get_all_level_actors()):
 if a.get_actor_label()=='Half-buried distant gateway' or 'AR_OpenMawGate' in [str(v) for v in a.tags]:sub.destroy_actor(a)
a=sub.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(19000,0,0));a.static_mesh_component.set_static_mesh(maw);a.tags=['AR_LoopScenery','AR_OpenMawGate'];a.set_actor_label('Ancient beast - open fossil mouth gateway');a.set_folder_path('Arabian World/Architecture');report['maw_gateway']=True

def ground(x,y):
 w=1-math.exp(-max(0,abs(y)-550)**2/6500000)
 return w*(310+180*math.sin(x/4100+y/3200)+150*math.sin(y/2000-x/6300)+90*math.cos(x/1800+y/2600))
# Preserve current plant placement; only tag existing fauna and add small herds/flocks.
deer=unreal.load_asset('/Game/Wildlife/Deer/Deer_Rig/SkeletalMeshes/Deer_Rig');idle=unreal.load_asset('/Game/Wildlife/Deer/Deer_Rig/SkeletalMeshes/Deer_RigDeerIdle');walk=unreal.load_asset('/Game/Wildlife/Deer/Deer_Rig/SkeletalMeshes/Deer_RigDeerWalk')
for anim in [idle,walk]:
 anim.set_editor_property('enable_root_motion',False);anim.set_editor_property('force_root_lock',True);unreal.EditorAssetLibrary.save_loaded_asset(anim,only_if_is_dirty=False)
existing=[a for a in sub.get_all_level_actors() if a.get_actor_label().startswith('Grazing wildlife') or 'AR_RoamingDeer' in [str(v) for v in a.tags]]
while len(existing)<18:
 a=sub.spawn_actor_from_class(unreal.SkeletalMeshActor,unreal.Vector());a.skeletal_mesh_component.set_skeletal_mesh_asset(deer);a.set_actor_label('Roaming oasis deer %02d'%len(existing));existing.append(a)
for i,a in enumerate(existing):
 c=a.get_component_by_class(unreal.SkeletalMeshComponent);m=c.get_editor_property('skeletal_mesh_asset');b=m.get_bounds();s=(135+(i%5)*9)/max(1,b.box_extent.z*2)
 x=2200+(i//2)*4200+rng.uniform(-200,200);y=(-1 if i%2 else 1)*rng.uniform(1350,1650)
 a.set_actor_scale3d(unreal.Vector(s,s,s));a.set_actor_location(unreal.Vector(x,y,ground(x,y)-(b.origin.z-b.box_extent.z)*s),False,False);a.set_folder_path('Arabian World/Wildlife');a.tags=list(set([str(v) for v in a.tags]+['AR_RoamingDeer','AR_LoopScenery']+(['AR_FacingY'] if b.box_extent.y>b.box_extent.x else [])));c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION);c.play_animation(idle,True)
report['roaming_animals']=len(existing)
registry=unreal.AssetRegistryHelpers.get_asset_registry();data=registry.get_assets_by_path('/Game/Fab/Birds/scene/SkeletalMeshes',recursive=True);meshes=[d.get_asset() for d in data if str(d.asset_class_path.asset_name)=='SkeletalMesh'];anims=[d.get_asset() for d in data if str(d.asset_class_path.asset_name)=='AnimSequence']
birds=[a for a in sub.get_all_level_actors() if a.get_actor_label().startswith('Sky wildlife') or 'AR_FlyingBird' in [str(v) for v in a.tags]]
while len(birds)<26:
 a=sub.spawn_actor_from_class(unreal.SkeletalMeshActor,unreal.Vector());a.skeletal_mesh_component.set_skeletal_mesh_asset(meshes[len(birds)%len(meshes)]);a.set_actor_label('Crossing desert bird %02d'%len(birds));birds.append(a)
for i,a in enumerate(birds):
 c=a.get_component_by_class(unreal.SkeletalMeshComponent);mesh=c.get_editor_property('skeletal_mesh_asset');b=mesh.get_bounds();s=(85+(i%5)*12)/max(.001,b.box_extent.z*2);a.set_actor_scale3d(unreal.Vector(s,s,s));a.set_actor_location(unreal.Vector(2500+(i%13)*3300,(-1 if i%2 else 1)*(900+(i%4)*500),2200+(i%5)*350),False,False);a.tags=list(set([str(v) for v in a.tags]+['AR_FlyingBird','AR_LoopScenery']));a.set_folder_path('Arabian World/Wildlife');c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
 anim=next((v for v in anims if v.get_editor_property('skeleton')==mesh.get_editor_property('skeleton')),None)
 if anim:c.play_animation(anim,True)
report['flying_birds']=len(birds)
# Gentle volumetric sand haze, with natural daytime colors and no emission.
for a in sub.get_all_level_actors():
 if isinstance(a,unreal.ExponentialHeightFog):
  c=a.get_component_by_class(unreal.ExponentialHeightFogComponent)
  for name,value in [('fog_density',.0045),('fog_height_falloff',.16),('volumetric_fog',True),('fog_inscattering_color',unreal.LinearColor(.57,.49,.37))]:
   try:c.set_editor_property(name,value)
   except Exception as e:report['warnings'].append(name+': '+str(e))
# Original, quiet environmental wind and distant stereo bird calls.
for a in list(sub.get_all_level_actors()):
 if 'AR_DesertAmbience' in [str(v) for v in a.tags]:sub.destroy_actor(a)
for file,volume in [('DesertWind',.2),('DistantDesertBirds',.18)]:
 t=unreal.AssetImportTask();t.filename=str(root.parent/'SourceAssets'/'Audio'/(file+'.wav'));t.destination_path='/Game/ArabianRunner/Audio';t.automated=True;t.save=True;t.replace_existing=True;tools.import_asset_tasks([t]);sound=next((unreal.load_asset(p) for p in t.imported_object_paths if isinstance(unreal.load_asset(p),unreal.SoundWave)),None)
 if not sound:raise RuntimeError('Sound import failed '+file)
 sound.set_editor_property('looping',True);unreal.EditorAssetLibrary.save_loaded_asset(sound,only_if_is_dirty=False)
 a=sub.spawn_actor_from_class(unreal.AmbientSound,unreal.Vector());a.set_actor_label(file+' ambience');a.tags=['AR_DesertAmbience'];a.set_folder_path('Arabian World/Atmosphere');c=a.audio_component;c.set_sound(sound);c.set_volume_multiplier(volume);c.set_editor_property('allow_spatialization',False);c.set_editor_property('auto_activate',True)
report['ambient_audio_loops']=2
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level();unreal.EditorLevelLibrary.editor_invalidate_viewports()
(root/'Saved'/'MawWildlifeAtmosphere.json').write_text(json.dumps(report,indent=2));AR_RESULT=report
