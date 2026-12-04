import unreal
rows=[]
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
 if isinstance(a,(unreal.DirectionalLight,unreal.SkyLight,unreal.PostProcessVolume,unreal.ExponentialHeightFog)):
  row={'label':a.get_actor_label(),'class':a.get_class().get_name(),'rotation':str(a.get_actor_rotation())}
  if isinstance(a,unreal.DirectionalLight):
   c=a.get_component_by_class(unreal.DirectionalLightComponent)
   for k in ['intensity','light_color','temperature','use_temperature','light_source_angle','cast_shadows','indirect_lighting_intensity']:row[k]=str(c.get_editor_property(k))
  if isinstance(a,unreal.SkyLight):
   c=a.get_component_by_class(unreal.SkyLightComponent)
   for k in ['intensity','light_color','real_time_capture','lower_hemisphere_color']:row[k]=str(c.get_editor_property(k))
  if isinstance(a,unreal.PostProcessVolume):
   s=a.get_editor_property('settings')
   for k in ['auto_exposure_method','auto_exposure_bias','auto_exposure_min_brightness','auto_exposure_max_brightness','film_slope','color_contrast','color_saturation','bloom_intensity','ambient_occlusion_intensity']:row[k]=str(s.get_editor_property(k))
  rows.append(row)
AR_RESULT=rows
