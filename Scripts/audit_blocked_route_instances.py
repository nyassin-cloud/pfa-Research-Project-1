import unreal,pathlib,json
r=[]
for w in [unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(),unreal.EditorLevelLibrary.get_game_world()]:
 if not w:continue
 for a in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.Actor):
  if a.get_name()!='BP_DenseInstances_C_3':continue
  for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
   m=c.get_editor_property('static_mesh');rows=[]
   for i in range(c.get_instance_count()):
    t=c.get_instance_transform(i,True);p=t.translation
    if abs(((p.x+3000)%48000)-3000-18700)<800 and abs(p.y)<1800:rows.append({'index':i,'transform':str(t)})
   r.append({'actor':a.get_actor_label(),'mesh':m.get_path_name() if m else None,'collision':str(c.get_collision_enabled()),'bounds':str(m.get_bounds()) if m else None,'near_stop':rows})
(pathlib.Path(unreal.Paths.project_saved_dir())/'BlockedRouteInstanceAudit.json').write_text(json.dumps(r,indent=2));AR_RESULT={'audited':len(r)}

