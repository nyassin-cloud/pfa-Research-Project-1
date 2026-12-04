import unreal,math,json,pathlib
sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);cls=unreal.EditorAssetLibrary.load_blueprint_class('/Game/ArabianRunner/Environment/BP_DenseInstances');report={'sections':0,'instances_preserved':0,'single_actors':0}
for a in list(sub.get_all_level_actors()):
 tags=[str(t) for t in a.tags]
 if 'AR_LoopScenery' in tags:continue
 comps=a.get_components_by_class(unreal.InstancedStaticMeshComponent)
 if comps:
  if len(comps)!=1:continue
  c=comps[0];mesh=c.get_editor_property('static_mesh')
  if not mesh:continue
  groups={}
  for i in range(c.get_instance_count()):
   t=c.get_instance_transform(i,world_space=True);index=math.floor((t.translation.x+3000)/4000);groups.setdefault(index,[]).append(t)
  for index,transforms in groups.items():
   center=index*4000-1000
   if not -3000<=center<45000:continue
   b=sub.spawn_actor_from_class(cls,unreal.Vector(center,0,0));b.set_actor_label(a.get_actor_label()+' - section %02d'%index);b.tags=tags+['AR_LoopScenery'];b.set_folder_path('Arabian World/Sections/%02d'%index)
   dest=b.get_component_by_class(unreal.InstancedStaticMeshComponent);dest.set_static_mesh(mesh);dest.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
   for n,mat in enumerate(c.get_materials()):dest.set_material(n,mat)
   dest.set_cull_distances(0,45000)
   for t in transforms:dest.add_instance(t,world_space=True)
   report['sections']+=1;report['instances_preserved']+=len(transforms)
  # Keep any rare instances outside the looping segment in their original actor.
  outside=[t for index,ts in groups.items() if not -3000<=index*4000-1000<45000 for t in ts]
  if outside:
   c.clear_instances()
   for t in outside:c.add_instance(t,world_space=True)
  else:sub.destroy_actor(a)
 else:
  pos=a.get_actor_location();label=a.get_actor_label()
  if -3000<=pos.x<45000 and (a.get_components_by_class(unreal.StaticMeshComponent) or a.get_components_by_class(unreal.SkeletalMeshComponent)) and not any(k in label for k in ['dunes','Jinn']):
   a.tags=tags+['AR_LoopScenery'];report['single_actors']+=1
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level();AR_RESULT=report
(pathlib.Path(unreal.Paths.project_dir())/'Saved'/'ScenerySections.json').write_text(json.dumps(report,indent=2))
