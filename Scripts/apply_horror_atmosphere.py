import unreal,pathlib,json
r=pathlib.Path(unreal.Paths.project_dir());sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);warnings=[]
def setp(o,k,v):
 try:o.set_editor_property(k,v)
 except Exception as e:warnings.append(k+': '+str(e))
for a in sub.get_all_level_actors():
 if isinstance(a,unreal.DirectionalLight):
  a.set_actor_rotation(unreal.Rotator(pitch=-14,yaw=-65),False);c=a.get_component_by_class(unreal.DirectionalLightComponent)
  for k,v in [('intensity',4.5),('light_color',unreal.Color(175,199,242,255)),('use_temperature',False),('light_source_angle',.65)]:setp(c,k,v)
 if isinstance(a,unreal.SkyLight):
  c=a.get_component_by_class(unreal.SkyLightComponent);c.set_mobility(unreal.ComponentMobility.MOVABLE);setp(c,'real_time_capture',False);setp(c,'source_type',unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP);setp(c,'cubemap',unreal.load_asset('/Engine/MapTemplates/Sky/DaylightAmbientCubemap'));setp(c,'intensity',.75);setp(c,'light_color',unreal.Color(153,178,216,255))
 if isinstance(a,unreal.SkyAtmosphere):
  c=a.get_component_by_class(unreal.SkyAtmosphereComponent);setp(c,'sky_luminance_factor',unreal.LinearColor(.2,.25,.35))
 if isinstance(a,unreal.ExponentialHeightFog):
  c=a.get_component_by_class(unreal.ExponentialHeightFogComponent)
  for k,v in [('fog_density',.008),('start_distance',2200.0),('fog_inscattering_luminance',unreal.LinearColor(.13,.17,.22)),('volumetric_fog_scattering_distribution',.55)]:setp(c,k,v)
 if isinstance(a,unreal.PostProcessVolume):
  s=a.get_editor_property('settings')
  for k,v in [('auto_exposure_bias',.7),('color_saturation',unreal.Vector4(.8,.8,.8,.8)),('color_contrast',unreal.Vector4(1.05,1.05,1.05,1.05)),('vignette_intensity',.3),('bloom_intensity',0.0),('motion_blur_amount',.08)]:setp(s,'override_'+k,True);setp(s,k,v)
  setp(s,'ambient_cubemap',unreal.load_asset('/Engine/MapTemplates/Sky/DaylightAmbientCubemap'))
  for k,v in [('ambient_cubemap_intensity',.24),('ambient_cubemap_tint',unreal.LinearColor(.65,.75,1)),('color_gamma',unreal.Vector4(1,1,1,1.2)),('color_gain',unreal.Vector4(1,1,1,1.2))]:setp(s,'override_'+k,True);setp(s,k,v)
  a.set_editor_property('settings',s)
for name in ['JinnBreath','JinnLunge']:
 t=unreal.AssetImportTask();t.filename=str(r.parent/'SourceAssets/Audio'/(name+'.wav'));t.destination_path='/Game/ArabianRunner/Audio';t.automated=True;t.save=True;t.replace_existing=True;unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]);s=unreal.load_asset('/Game/ArabianRunner/Audio/'+name);s.set_editor_property('looping',name=='JinnBreath');unreal.EditorAssetLibrary.save_loaded_asset(s,only_if_is_dirty=False)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level();AR_RESULT={'horror_lighting_saved':True,'audio_imported':True,'warnings':warnings};(r/'Saved/HorrorAtmospherePass.json').write_text(json.dumps(AR_RESULT,indent=2))
