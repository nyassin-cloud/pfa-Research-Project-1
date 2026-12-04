import unreal,json,pathlib
sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
report={'moved':[]}
for a in sub.get_all_level_actors():
 for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
  m=c.get_editor_property('static_mesh')
  if not m or '/Foliage/' in m.get_path_name():continue
  b=m.get_bounds();o=b.origin;e=b.box_extent
  for i in range(c.get_instance_count()):
   t=c.get_instance_transform(i,True)
   pts=[unreal.MathLibrary.transform_location(t,unreal.Vector(o.x+dx*e.x,o.y+dy*e.y,o.z+dz*e.z)) for dx in [-1,1] for dy in [-1,1] for dz in [-1,1]]
   lo=min(p.y for p in pts);hi=max(p.y for p in pts)
   if lo<650 and hi>-650 and min(p.z for p in pts)<850 and max(p.z for p in pts)>0:
    p=t.translation;dy=650-lo if p.y>=0 else -650-hi;p.y+=dy;t.translation=p
    c.update_instance_transform(i,t,True,True,True)
    report['moved'].append({'actor':a.get_actor_label(),'mesh':m.get_name(),'index':i,'delta_y':dy})
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
unreal.EditorLevelLibrary.editor_invalidate_viewports()
(pathlib.Path(unreal.Paths.project_dir())/'Saved'/'RouteClearanceRepair.json').write_text(json.dumps(report,indent=2))
AR_RESULT={'moved_solid_instances':len(report['moved']),'plants_preserved':True}
