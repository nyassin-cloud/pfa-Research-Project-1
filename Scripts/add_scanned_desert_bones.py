import unreal,random,math,pathlib,json
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mesh=unreal.load_asset('/Game/Fab/Megascans/3D/Grassland_African_Animal_Skull_Bone_Large_03_wjfqcf3/Mid/SM_wjfqcf3_tier_2/StaticMeshes/SM_wjfqcf3_tier_2')
if not mesh:raise RuntimeError('The scanned bone from the desert project was not found')
for a in actors.get_all_level_actors():
 if 'AR_ScannedBoneDetails' in [str(t) for t in a.tags]:actors.destroy_actor(a)
b=mesh.get_bounds();extent=max(b.box_extent.x,b.box_extent.y,b.box_extent.z)*2;rng=random.Random(4532)
def h(x,y):
 w=1-math.exp(-max(0,abs(y)-550)**2/6500000)
 return w*(310+180*math.sin(x/4100+y/3200)+150*math.sin(y/2000-x/6300)+90*math.cos(x/1800+y/2600))
for i,(x,y) in enumerate([(2500,-1300),(6500,1500),(10500,-1600),(15000,1900),(21000,-1800),(30000,2000),(38000,-1600),(42000,1800)]):
 size=rng.uniform(320,750);s=size/max(1,extent);z=h(x,y)-(b.origin.z-b.box_extent.z)*s-size*.06
 a=actors.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(x,y,z));a.static_mesh_component.set_static_mesh(mesh);a.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
 a.set_actor_scale3d(unreal.Vector(s,s,s));a.set_actor_rotation(unreal.Rotator(pitch=rng.uniform(-12,12),yaw=rng.uniform(-180,180),roll=rng.uniform(-15,15)),False)
 a.tags=['AR_ScannedBoneDetails'];a.set_actor_label('Desert project scanned bone %02d'%i);a.set_folder_path('Natural Arabian World/Scanned Bones')
actors.clear_actor_selection_set();saved=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
AR_RESULT={'saved':saved,'scanned_bone_placements':8,'original_scan_materials_preserved':True}
(pathlib.Path(unreal.Paths.project_dir())/'Saved'/'ScannedBoneDressing.json').write_text(json.dumps(AR_RESULT,indent=2))