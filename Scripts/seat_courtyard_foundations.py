import unreal,math,json,pathlib
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);fixed=0
def h(x,y):
 w=1-math.exp(-max(0,abs(y)-550)**2/6500000)
 return w*(310+180*math.sin(x/4100+y/3200)+150*math.sin(y/2000-x/6300)+90*math.cos(x/1800+y/2600))
for a in actors.get_all_level_actors():
 if not a.get_actor_label().startswith('Arabian courtyard building'):continue
 boxes=[];walls=[]
 for c in a.get_components_by_class(unreal.StaticMeshComponent):
  m=c.get_editor_property('static_mesh')
  if not m:continue
  o,e,r=unreal.SystemLibrary.get_component_bounds(c);boxes.append((o,e))
  if 'VillageKit' in m.get_name() and 'Floor' not in m.get_name():walls.append(o.z-e.z)
 if not boxes:continue
 x0=min(o.x-e.x for o,e in boxes);x1=max(o.x+e.x for o,e in boxes);y0=min(o.y-e.y for o,e in boxes);y1=max(o.y+e.y for o,e in boxes)
 floor=min(walls) if walls else min(o.z-e.z for o,e in boxes)
 ground=min(h(x,y) for x in [x0,(x0+x1)/2,x1] for y in [y0,(y0+y1)/2,y1]);v=a.get_actor_location()
 a.set_actor_location(unreal.Vector(v.x,v.y,v.z+ground-floor-12),False,False);fixed+=1
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
AR_RESULT={'grounded_to_lowest_terrain_under_walls':fixed,'saved':True}