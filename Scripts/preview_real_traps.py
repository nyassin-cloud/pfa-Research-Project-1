import unreal,json,pathlib
sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in sub.get_all_level_actors():
 if 'AR_TrapPreview' in [str(t) for t in a.tags]:sub.destroy_actor(a)
count=0
def prop(name,label,x,y,z=0,roll=0):
 global count
 m=unreal.load_asset('/Game/ArabianRunner/Traps/'+name)
 if not m:raise RuntimeError('Missing mechanism mesh '+name)
 a=sub.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(x,y,z),unreal.Rotator(roll=roll));a.static_mesh_component.set_static_mesh(m);a.set_actor_scale3d(unreal.Vector(1,.48 if name in ['SM_Trap_CounterweightFrame','SM_Trap_PendulumPortal'] else .55 if name=='SM_Trap_DropGate' else 1,1));a.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION);a.tags=['AR_TrapPreview'];a.set_actor_label(label+' - editor preview');a.set_folder_path('Gameplay/Trap Previews');count+=1
prop('SM_Trap_SpikeCassette','Retracting spike cassette',1700,-260)
prop('SM_Trap_RetractingSpikes','Raised spike bank',1700,-260,10)
prop('SM_Trap_CounterweightFrame','Counterweighted gate frame',3600,260)
prop('SM_Trap_DropGate','Drop gate - slide opening',3600,260,125)
prop('SM_Trap_PendulumPortal','Pendulum portal',7300,0)
prop('SM_Trap_CrescentPendulum','Suspended crescent blade',7300,0,416,12)
prop('SM_Trap_DartBattery','Twin dart launchers',10300,-260)
prop('SM_Trap_WarningPlate','Dart warning plate',10130,-260)
unreal.get_editor_subsystem(unreal.EditorActorSubsystem).clear_actor_selection_set()
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level();unreal.EditorLevelLibrary.editor_invalidate_viewports()
AR_RESULT={'new_trap_preview_parts':count,'old_rock_standins_removed':True}
