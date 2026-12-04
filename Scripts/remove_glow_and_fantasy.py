import unreal,pathlib,json
root=pathlib.Path(unreal.Paths.project_dir());actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
layout=[];removed=0
for a in list(actors.get_all_level_actors()):
 label=a.get_actor_label();tags=[str(t) for t in a.tags]
 plant=(('AR_TitanFungi' in tags and ('mushroom' in label.lower() or 'fungal' in label.lower())) or 'AR_OrganicGrowth' in tags or ('AR_DenseDressing' in tags and label.startswith('Vegetation')))
 if plant:
  c=a.get_component_by_class(unreal.InstancedStaticMeshComponent)
  if c:
   m=c.get_editor_property('static_mesh');b=m.get_bounds();extent=max(b.box_extent.x,b.box_extent.y,b.box_extent.z)*2
   for i in range(c.get_instance_count()):
    t=c.get_instance_transform(i,world_space=True);v=t.translation;s=t.scale3d;layout.append([v.x,v.y,extent*s.z])
  actors.destroy_actor(a);removed+=1
 elif label.startswith(('Bioluminescent grove light','Canopy ','Ancient trunk ')):
  actors.destroy_actor(a);removed+=1
 elif isinstance(a,unreal.DirectionalLight):
  a.set_actor_rotation(unreal.Rotator(pitch=-27,yaw=-35),False);c=a.get_component_by_class(unreal.DirectionalLightComponent);c.set_editor_property('intensity',8);c.set_light_color(unreal.LinearColor(1,.91,.77,1))
 elif isinstance(a,unreal.SkyLight):
  c=a.get_component_by_class(unreal.SkyLightComponent);c.set_editor_property('intensity',1.35);c.set_light_color(unreal.LinearColor(.82,.9,1,1));c.recapture_sky()
 elif isinstance(a,unreal.ExponentialHeightFog):a.get_component_by_class(unreal.ExponentialHeightFogComponent).set_editor_property('fog_density',.003)
if layout:(root/'Saved'/'NaturalPlantLayout.json').write_text(json.dumps(layout))
actors.clear_actor_selection_set();unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level();unreal.SystemLibrary.collect_garbage()
AR_RESULT={'removed_groups':removed,'plant_positions_preserved':len(layout),'saved':True}