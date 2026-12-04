import unreal,json,pathlib
sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
report={'warnings':[]}
def setp(obj,k,v):
 try:obj.set_editor_property(k,v)
 except Exception as e:report['warnings'].append(k+': '+str(e))
for a in sub.get_all_level_actors():
 if isinstance(a,unreal.DirectionalLight):
  a.set_actor_rotation(unreal.Rotator(pitch=-32,yaw=-55),False);c=a.get_component_by_class(unreal.DirectionalLightComponent)
  for k,v in [('intensity',7.2),('light_color',unreal.Color(255,255,255,255)),('use_temperature',True),('temperature',4700.0),('light_source_angle',1.15),('contact_shadow_length',.08),('indirect_lighting_intensity',1.0),('volumetric_scattering_intensity',.65)]:setp(c,k,v)
 if isinstance(a,unreal.SkyLight):
  c=a.get_component_by_class(unreal.SkyLightComponent);setp(c,'intensity',1.3);setp(c,'light_color',unreal.Color(222,236,255,255))
 if isinstance(a,unreal.ExponentialHeightFog):
  c=a.get_component_by_class(unreal.ExponentialHeightFogComponent)
  for k,v in [('fog_density',.003),('start_distance',1400.0),('volumetric_fog_scattering_distribution',.65)]:setp(c,k,v)
 if isinstance(a,unreal.PostProcessVolume):
  s=a.get_editor_property('settings')
  for k,v in [('auto_exposure_bias',-.25),('auto_exposure_min_brightness',1.0),('auto_exposure_max_brightness',1.0),('color_contrast',unreal.Vector4(1.05,1.05,1.05,1.05)),('color_saturation',unreal.Vector4(.98,.98,.98,.98)),('bloom_intensity',0.0),('ambient_occlusion_intensity',.7),('ambient_occlusion_radius',120.0),('vignette_intensity',.15)]:
   setp(s,'override_'+k,True);setp(s,k,v)
  a.set_editor_property('settings',s);setp(a,'unbound',True)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level();unreal.EditorLevelLibrary.editor_invalidate_viewports()
report.update(sun_elevation=32,sun_temperature=4700,sky_fill=.95,exposure_bias=-.25)
(pathlib.Path(unreal.Paths.project_dir())/'Saved'/'LightingDepthPass.json').write_text(json.dumps(report,indent=2));AR_RESULT=report
