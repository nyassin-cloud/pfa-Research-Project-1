import unreal,math,json,pathlib
sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
report={'arches':[],'moved_route_intrusions':0,'grounded_instances':0,'grounded_actors':0,'replaced_collision_visuals':0}
def h(x,y):
 w=1-math.exp(-max(0,abs(y)-550)**2/6500000)
 return w*(310+180*math.sin(x/4100+y/3200)+150*math.sin(y/2000-x/6300)+90*math.cos(x/1800+y/2600))+3*math.sin(x/250)*math.exp(-abs(y)/700)
def corners(mesh,t):
 b=mesh.get_bounds();o=b.origin;e=b.box_extent
 return [unreal.MathLibrary.transform_location(t,unreal.Vector(o.x+dx*e.x,o.y+dy*e.y,o.z+dz*e.z)) for dx in [-1,1] for dy in [-1,1] for dz in [-1,1]]
for a in sub.get_all_level_actors():
 label=a.get_actor_label();tags=[str(t) for t in a.tags]
 if 'gateway' in label.lower():
  v=a.get_actor_location();a.set_actor_location(unreal.Vector(v.x,0,h(v.x,0)-8),False,False)
  a.set_actor_rotation(unreal.Rotator(),False);a.set_actor_scale3d(unreal.Vector(1,1,1))
  report['arches'].append(label);continue
 for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
  mesh=c.get_editor_property('static_mesh')
  if not mesh:continue
  if 'Collision' in mesh.get_name():
   import re
   match=re.search(r'Tree-(\d+)',mesh.get_name())
   if match:
    replacement=unreal.load_asset('/Game/MOUT_Arabian/Meshes/Props/Foliage/DesertTree/SM_Desert_Tree_'+match.group(1))
    if replacement:c.set_static_mesh(replacement);mesh=replacement;report['replaced_collision_visuals']+=c.get_instance_count()
  vegetation=any(k in mesh.get_name() for k in ['Shrub','Palm','Tree','Bush'])
  for i in range(c.get_instance_count()):
   t=c.get_instance_transform(i,world_space=True);p=t.translation
   if vegetation:
    # Keep roots clear of all three lanes; crowns may overhang above the route.
    if abs(p.y)<850:
     p.y=(-1 if p.y<0 else 1)*850;t.translation=p
    b=mesh.get_bounds();z=h(p.x,p.y)-(b.origin.z-b.box_extent.z)*t.scale3d.z-8
   else:
    pts=corners(mesh,t);lo=min(v.y for v in pts);hi=max(v.y for v in pts)
    if lo<480 and hi>-480 and min(v.z for v in pts)<260:
     p.y+= (480-lo) if p.y>=0 else (-480-hi);t.translation=p;pts=corners(mesh,t);report['moved_route_intrusions']+=1
    bottom=min(v.z for v in pts)
    ground=min(h(v.x,v.y) for v in pts)
    z=p.z+ground-bottom-6
   if abs(z-p.z)>2 or abs(t.translation.y-p.y)>0:
    p.z=z;t.translation=p;report['grounded_instances']+=1
   c.update_instance_transform(i,t,world_space=True,mark_render_state_dirty=i==c.get_instance_count()-1,teleport=True)
 # Single placed props, bones and cliffs: ground using rotated component bounds.
 if a.get_components_by_class(unreal.InstancedStaticMeshComponent):continue
 if not (label.startswith(('Scanned canyon','Scanned ledge','Abandoned clay','Desert project scanned'))):continue
 o,e=a.get_actor_bounds(False);v=a.get_actor_location()
 if o.y-e.y<480 and o.y+e.y>-480 and o.z-e.z<260:
  dy=(480-(o.y-e.y)) if o.y>=0 else (-480-(o.y+e.y));v.y+=dy;o.y+=dy;report['moved_route_intrusions']+=1
 ground=min(h(o.x+dx*e.x,o.y+dy*e.y) for dx in [-1,0,1] for dy in [-1,0,1])
 v.z+=ground-(o.z-e.z)-8;a.set_actor_location(v,False,False);report['grounded_actors']+=1
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
unreal.EditorLevelLibrary.editor_invalidate_viewports()
(pathlib.Path(unreal.Paths.project_dir())/'Saved'/'RouteRepair.json').write_text(json.dumps(report,indent=2))
AR_RESULT=report
