import unreal,pathlib,json
sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in sub.get_all_level_actors():
 if any(t in [str(v) for v in a.tags] for t in ['AR_PlayerPreview','AR_TrapPreview']):sub.destroy_actor(a)
cls=unreal.EditorAssetLibrary.load_blueprint_class('/Game/ArabianRunner/Characters/Assembled/MH_Explorer/BP_MH_Explorer')
if not cls:raise RuntimeError('Saved MetaHuman Blueprint missing')
player=sub.spawn_actor_from_class(cls,unreal.Vector(0,0,0),unreal.Rotator(yaw=-90));player.set_actor_label('Player - assembled MetaHuman (editor preview)');player.tags=['AR_PlayerPreview'];player.set_folder_path('Gameplay/Editor Previews')
anim=unreal.load_asset('/Game/ArabianRunner/Animations/Explorer_MF_Unarmed_Jog_Fwd')
for c in player.get_components_by_class(unreal.SkeletalMeshComponent):
 if c.get_name()=='Body':c.play_animation(anim,True)
art=unreal.load_asset('/Game/ArabianRunner/Data/DA_RunnerArt');rock=art.get_editor_property('rock').load_synchronous() if hasattr(art.get_editor_property('rock'),'load_synchronous') else unreal.load_asset('/Game/Scene_QuarrySlate/Assets/MS/3D/Qua_Sla_Rock_M_01/SM_Qua_Sla_Rock_M_01')
ledge=unreal.load_asset('/Game/Scene_QuarrySlate/Assets/MS/3D/Qua_Sla_Ledge_Rock_L_01/SM_Qua_Sla_Ledge_Rock_L_01')
def prop(mesh,label,x,y,z,sx,sy,sz):
 b=mesh.get_bounds();s=unreal.Vector(sx/max(1,2*b.box_extent.x),sy/max(1,2*b.box_extent.y),sz/max(1,2*b.box_extent.z));p=unreal.Vector(x-b.origin.x*s.x,y-b.origin.y*s.y,z-b.origin.z*s.z)
 a=sub.spawn_actor_from_class(unreal.StaticMeshActor,p);a.static_mesh_component.set_static_mesh(mesh);a.set_actor_scale3d(s);a.tags=['AR_TrapPreview'];a.set_actor_label(label+' (editor preview)');a.set_folder_path('Gameplay/Editor Previews')
prop(rock,'Jump rock',3200,-260,52,170,180,105)
prop(ledge,'Slide lintel',9000,260,165,160,235,65)
for side in [-1,1]:prop(ledge,'Slide lintel support',9000,260+side*112,90,100,30,180)
prop(rock,'Tall dodge barrier',12000,0,180,170,180,360)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
unreal.EditorLevelLibrary.set_level_viewport_camera_info(unreal.Vector(-1050,80,650),unreal.Rotator(pitch=-17,yaw=0));unreal.EditorLevelLibrary.editor_invalidate_viewports()
AR_RESULT={'player_preview':True,'trap_previews':5,'scene_saved':True}
