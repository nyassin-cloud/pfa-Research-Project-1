import unreal,pathlib,json,math
sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);moved=[]
for a in sub.get_all_level_actors():
 for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
  mesh=c.get_editor_property('static_mesh')
  if not mesh or '/Foliage/' in mesh.get_path_name():continue
  b=mesh.get_bounds();o=b.origin;e=b.box_extent;changed=False
  for i in range(c.get_instance_count()):
   t=c.get_instance_transform(i,True);ps=[unreal.MathLibrary.transform_location(t,unreal.Vector(o.x+dx*e.x,o.y+dy*e.y,o.z+dz*e.z)) for dx in [-1,1] for dy in [-1,1] for dz in [-1,1]];lo=min(p.y for p in ps);hi=max(p.y for p in ps)
   if lo<750 and hi>-750 and min(p.z for p in ps)<650 and max(p.z for p in ps)>10:
    p=t.translation;dy=750-lo if p.y>=0 else -750-hi;p.y+=dy;t.translation=p;c.update_instance_transform(i,t,True,False,True);changed=True;moved.append({'actor':a.get_actor_label(),'index':i,'dy':dy})
  if changed and c.get_instance_count():
   t=c.get_instance_transform(0,True);c.update_instance_transform(0,t,True,True,True)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level();AR_RESULT={'moved_solid_instances':len(moved)};(pathlib.Path(unreal.Paths.project_saved_dir())/'FairRouteSolidClearance.json').write_text(json.dumps(moved,indent=2))
