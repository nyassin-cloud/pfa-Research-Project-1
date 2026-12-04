import unreal,pathlib,json
root=pathlib.Path(unreal.Paths.project_dir());sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);contacts=json.loads((root.parent/'SourceAssets/Bones/ImpalaSupportContacts.json').read_text())
for a in sub.get_all_level_actors():
 if 'AR_OpenMawGate' in [str(t) for t in a.tags]:
  m=a.static_mesh_component.get_editor_property('static_mesh');b=m.get_bounds();s=1400/(b.box_extent.y*2);a.set_actor_scale3d(unreal.Vector(s,s,s));a.set_actor_rotation(unreal.Rotator(),False);a.set_actor_location(unreal.Vector(19000,0,365-(b.origin.z-b.box_extent.z)*s),False,False)
for a in sub.get_all_level_actors():
 if a.get_actor_label().startswith('Buried fossil gate foundation'):
  side=-1 if a.get_actor_label().endswith('-1') else 1;p=next(p for p in contacts if p['side']==side);b=a.static_mesh_component.get_editor_property('static_mesh').get_bounds();s=unreal.Vector(460/(b.box_extent.x*2),330/(b.box_extent.y*2),(p['z']+40)/(b.box_extent.z*2));a.set_actor_scale3d(s);a.set_actor_location(unreal.Vector(19000+p['x']-b.origin.x*s.x,p['y']-b.origin.y*s.y,-25-(b.origin.z-b.box_extent.z)*s.z),False,False)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level();unreal.EditorLevelLibrary.set_level_viewport_camera_info(unreal.Vector(15800,0,700),unreal.Rotator(pitch=0,yaw=0));unreal.EditorLevelLibrary.editor_invalidate_viewports();AR_RESULT={'front_facing_scan':True,'supports_fit_to_actual_bone_surface':contacts}
