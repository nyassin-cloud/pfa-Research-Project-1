import unreal,pathlib,json,math
root=pathlib.Path(unreal.Paths.project_dir());src=root.parent/'SourceAssets/FabCache/Animal_Bones_Skull_Impala_02-1e0fe4e2/fbx/mid';dest='/Game/ArabianRunner/Environment/ImpalaGate';tools=unreal.AssetToolsHelpers.get_asset_tools();sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
unreal.EditorAssetLibrary.make_directory(dest)
t=unreal.AssetImportTask();t.filename=str(next(src.glob('*.fbx')));t.destination_path=dest;t.destination_name='SM_ImpalaSkull';t.automated=True;t.save=True;t.replace_existing=True
ui=unreal.FbxImportUI();ui.import_as_skeletal=False;ui.import_materials=False;ui.import_textures=False;ui.static_mesh_import_data.combine_meshes=True;ui.static_mesh_import_data.auto_generate_collision=False;ui.static_mesh_import_data.build_nanite=True;t.options=ui;tools.import_asset_tasks([t]);mesh=unreal.load_asset(dest+'/SM_ImpalaSkull')
if not mesh:raise RuntimeError('Impala scan import failed')
textures={}
for role in ['BaseColor','Normal','Roughness','AO']:
 t=unreal.AssetImportTask();t.filename=str(next(src.glob('*_'+role+'.jpg')));t.destination_path=dest;t.destination_name='T_Impala_'+role;t.automated=True;t.save=True;t.replace_existing=True;tools.import_asset_tasks([t]);tex=unreal.load_asset(dest+'/T_Impala_'+role)
 if role!='BaseColor':tex.set_editor_property('srgb',False)
 if role=='Normal':tex.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_NORMALMAP)
 unreal.EditorAssetLibrary.save_loaded_asset(tex,only_if_is_dirty=False);textures[role]=tex
m=unreal.load_asset(dest+'/M_ImpalaScan') or tools.create_asset('M_ImpalaScan',dest,unreal.Material,unreal.MaterialFactoryNew());lib=unreal.MaterialEditingLibrary;lib.delete_all_material_expressions(m)
for i,(role,prop) in enumerate([('BaseColor',unreal.MaterialProperty.MP_BASE_COLOR),('Normal',unreal.MaterialProperty.MP_NORMAL),('Roughness',unreal.MaterialProperty.MP_ROUGHNESS),('AO',unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)]):
 n=lib.create_material_expression(m,unreal.MaterialExpressionTextureSample,-350,i*180);n.texture=textures[role]
 if role=='Normal':n.set_editor_property('sampler_type',unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
 elif role!='BaseColor':n.set_editor_property('sampler_type',unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
 lib.connect_material_property(n,'RGB' if role in ['BaseColor','Normal'] else 'R',prop)
lib.recompile_material(m);unreal.EditorAssetLibrary.save_loaded_asset(m,only_if_is_dirty=False)
for i in range(len(mesh.static_materials)):mesh.set_material(i,m)
mesh.get_editor_property('body_setup').set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);unreal.EditorAssetLibrary.save_loaded_asset(mesh,only_if_is_dirty=False)
# Keep the original jaw fossil at ground level; replace its upper skull with the selected scan.
for a in list(sub.get_all_level_actors()):
 if 'AR_OpenMawGate' in [str(v) for v in a.tags] or 'AR_ImpalaGate' in [str(v) for v in a.tags]:sub.destroy_actor(a)
b=mesh.get_bounds();scale=1400/(b.box_extent.x*2)
a=sub.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(19000,0,365-(b.origin.z-b.box_extent.z)*scale),unreal.Rotator(yaw=-90));a.static_mesh_component.set_static_mesh(mesh);a.set_actor_scale3d(unreal.Vector(scale,scale,scale));a.set_actor_label('Ancient impala skull - bone mouth gateway');a.tags=['AR_LoopScenery','AR_OpenMawGate','AR_ImpalaGate'];a.set_folder_path('Arabian World/Architecture')
# Scanned rock abutments carry the lateral horns, with the central 9.2m opening clear.
rock=None
for actor in sub.get_all_level_actors():
 if actor.get_actor_label().startswith('Scanned canyon'):
  c=actor.get_component_by_class(unreal.StaticMeshComponent)
  if c and c.get_editor_property('static_mesh'):rock=c.get_editor_property('static_mesh');break
if not rock:raise RuntimeError('No scanned rock available for gate foundations')
b=rock.get_bounds()
for side in [-1,1]:
 s=unreal.Vector(420/(b.box_extent.x*2),330/(b.box_extent.y*2),750/(b.box_extent.z*2));p=unreal.Vector(19040-b.origin.x*s.x,side*650-b.origin.y*s.y,-25-(b.origin.z-b.box_extent.z)*s.z)
 a=sub.spawn_actor_from_class(unreal.StaticMeshActor,p);a.static_mesh_component.set_static_mesh(rock);a.set_actor_scale3d(s);a.tags=['AR_LoopScenery','AR_ImpalaGate'];a.set_actor_label('Buried fossil gate foundation '+str(side));a.set_folder_path('Arabian World/Architecture')
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level();unreal.EditorLevelLibrary.set_level_viewport_camera_info(unreal.Vector(16600,0,650),unreal.Rotator(pitch=-2,yaw=0));unreal.EditorLevelLibrary.editor_invalidate_viewports()
AR_RESULT={'selected_scan_imported':mesh.get_path_name(),'original_scan_textures':4,'grounded_abutments':2,'lowest_bone_clearance':365,'bounds':str(mesh.get_bounds())};(root/'Saved/ImpalaGateIntegration.json').write_text(json.dumps(AR_RESULT,indent=2))
