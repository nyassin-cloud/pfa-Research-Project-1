"""Saved art preview, hidden during play so the runtime jinn is not duplicated."""
import unreal, math
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for actor in actors.get_all_level_actors():
    if 'AR_JinnPreview' in [str(tag) for tag in actor.tags]:
        actors.destroy_actor(actor)
plane=unreal.load_asset('/Engine/BasicShapes/Plane')
sphere=unreal.load_asset('/Engine/BasicShapes/Sphere')
smoke=unreal.load_asset('/Game/ArabianRunner/Materials/M_JinnSmoke')
eyes=unreal.load_asset('/Game/ArabianRunner/Materials/M_JinnEyes')
if not all([plane,sphere,smoke,eyes]):
    raise RuntimeError('Prepare runtime smoke materials before the jinn preview.')
count=0
def card(location, size, label):
    global count
    actor=actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*location))
    actor.set_actor_label(label)
    actor.tags=['AR_JinnPreview']
    actor.set_folder_path('Art Preview/Jinn')
    actor.set_actor_hidden_in_game(True)
    actor.static_mesh_component.set_static_mesh(plane)
    actor.static_mesh_component.set_material(0,smoke)
    actor.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    actor.static_mesh_component.set_editor_property('cast_shadow',False)
    actor.set_actor_rotation(unreal.Rotator(pitch=90,yaw=0,roll=0),False)
    actor.set_actor_scale3d(unreal.Vector(size,size,size))
    count+=1
for i in range(64):
    group=i%8
    seed=i*2.399963
    if group<4:
        h=(i/8)/8
        location=(-430+math.sin(seed)*28,math.cos(seed)*(20+h*38),70+h*260)
        size=1.4+h
    elif group==4:
        location=(-430+math.sin(seed)*14,math.cos(seed)*20,380+math.sin(seed)*10)
        size=1.15
    elif group<7:
        side=-1 if group==5 else 1
        location=(-430+math.sin(seed)*15,side*(75+(i/8)*12),320-(i/8)*16)
        size=1.35
    else:
        location=(-470-i*3,math.sin(seed)*70,40+math.cos(seed)*15)
        size=2
    card(location,size,'Jinn smoke wisp %02d'%i)
for i in range(2):
    actor=actors.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(-475,-13 if i==0 else 13,382))
    actor.set_actor_label('Jinn ember eye')
    actor.tags=['AR_JinnPreview']
    actor.set_folder_path('Art Preview/Jinn')
    actor.set_actor_hidden_in_game(True)
    actor.static_mesh_component.set_static_mesh(sphere)
    actor.static_mesh_component.set_material(0,eyes)
    actor.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    actor.set_actor_scale3d(unreal.Vector(.035,.1,.035))
unreal.EditorLevelLibrary.set_level_viewport_camera_info(unreal.Vector(-1150,0,690),unreal.Rotator(pitch=-15,yaw=0))
AR_RESULT={'preview_smoke_cards':count,'saved':unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(),'runtime_tested':False}
