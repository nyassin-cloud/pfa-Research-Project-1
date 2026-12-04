import unreal,math,pathlib,json
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);fixed=0
for a in actors.get_all_level_actors():
 if not a.get_actor_label().startswith('Arabian courtyard building'):continue
 bounds=[]
 for c in a.get_components_by_class(unreal.StaticMeshComponent):
  if c.get_editor_property('static_mesh'):
   origin,extent,radius=unreal.SystemLibrary.get_component_bounds(c);bounds.append(origin.z-extent.z)
 if not bounds:continue
 v=a.get_actor_location();w=1-math.exp(-max(0,abs(v.y)-550)**2/6500000)
 ground=w*(310+180*math.sin(v.x/4100+v.y/3200)+150*math.sin(v.y/2000-v.x/6300)+90*math.cos(v.x/1800+v.y/2600))
 delta=ground-min(bounds)-8
 if abs(delta)>3:a.set_actor_location(unreal.Vector(v.x,v.y,v.z+delta),False,False);fixed+=1
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
AR_RESULT={'grounded_buildings':fixed,'saved':True}
(pathlib.Path(unreal.Paths.project_dir())/'Saved'/'BuildingGrounding.json').write_text(json.dumps(AR_RESULT,indent=2))