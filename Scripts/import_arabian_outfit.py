import unreal,pathlib,json
root=pathlib.Path(unreal.Paths.project_dir());tools=unreal.AssetToolsHelpers.get_asset_tools();body=unreal.load_asset('/Game/ArabianRunner/Characters/Assembled/MH_Explorer/Body/SKM_MH_Explorer_BodyMesh')
task=unreal.AssetImportTask();task.filename='E:/ArabianRunner/SourceAssets/Character/SK_ArabianExplorer_Outfit.fbx';task.destination_path='/Game/ArabianRunner/Characters/Clothing';task.automated=True;task.save=True;task.replace_existing=True
ui=unreal.FbxImportUI();ui.import_mesh=True;ui.import_as_skeletal=True;ui.skeleton=body.get_editor_property('skeleton');ui.import_animations=False;ui.import_materials=False;ui.import_textures=False;ui.create_physics_asset=False;ui.skeletal_mesh_import_data.set_editor_property('normal_import_method',unreal.FBXNormalImportMethod.FBXNIM_COMPUTE_NORMALS);task.options=ui;tools.import_asset_tasks([task])
mesh=next((unreal.load_asset(p) for p in task.imported_object_paths if isinstance(unreal.load_asset(p),unreal.SkeletalMesh)),None)
if not mesh:raise RuntimeError('Outfit import failed')
lib=unreal.MaterialEditingLibrary
materials={}
for name,color in [('Linen',(.42,.29,.15)),('IvoryCloth',(.65,.59,.45)),('DarkCord',(.045,.028,.016))]:
 path='/Game/ArabianRunner/Materials/M_Explorer_'+name;m=unreal.load_asset(path)
 if not m:m=tools.create_asset('M_Explorer_'+name,'/Game/ArabianRunner/Materials',unreal.Material,unreal.MaterialFactoryNew())
 lib.delete_all_material_expressions(m)
 c=lib.create_material_expression(m,unreal.MaterialExpressionConstant3Vector,-400,0);c.constant=unreal.LinearColor(*color);lib.connect_material_property(c,'',unreal.MaterialProperty.MP_BASE_COLOR)
 rough=lib.create_material_expression(m,unreal.MaterialExpressionConstant,-400,150);rough.r=.92;lib.connect_material_property(rough,'',unreal.MaterialProperty.MP_ROUGHNESS)
 normal=unreal.load_asset('/Game/MOUT_Arabian/Textures/MarketStall/Cover/T_MarketStall_Covered_Cloth_NRM')
 if normal:
  uv=lib.create_material_expression(m,unreal.MaterialExpressionTextureCoordinate,-650,300);uv.set_editor_property('u_tiling',6);uv.set_editor_property('v_tiling',6)
  sample=lib.create_material_expression(m,unreal.MaterialExpressionTextureSample,-400,300);sample.texture=normal;sample.sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL;lib.connect_material_expressions(uv,'',sample,'UVs');lib.connect_material_property(sample,'RGB',unreal.MaterialProperty.MP_NORMAL)
 m.set_editor_property('two_sided',True);lib.set_material_usage(m,unreal.MaterialUsage.MATUSAGE_SKELETAL_MESH);lib.recompile_material(m);unreal.EditorAssetLibrary.save_loaded_asset(m,only_if_is_dirty=False);materials[name]=m
slots=list(mesh.get_editor_property('materials'))
for i,slot in enumerate(slots):
 name=str(slot.material_slot_name);mat=next((v for k,v in materials.items() if k.lower() in name.lower()),materials['Linen']);slot.set_editor_property('material_interface',mat);slots[i]=slot
mesh.set_editor_property('materials',slots)
unreal.EditorAssetLibrary.save_loaded_asset(mesh,only_if_is_dirty=False)
bp=unreal.load_asset('/Game/ArabianRunner/Characters/Assembled/MH_Explorer/BP_MH_Explorer');sub=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem);changed=[]
for handle in sub.k2_gather_subobject_data_for_blueprint(bp):
 data=unreal.SubobjectDataBlueprintFunctionLibrary.get_data(handle);obj=unreal.SubobjectDataBlueprintFunctionLibrary.get_object(data)
 if isinstance(obj,unreal.SkeletalMeshComponent) and 'SkeletalMesh' in obj.get_name() and 'Body' not in obj.get_name() and 'Face' not in obj.get_name():
  obj.set_skeletal_mesh_asset(mesh);obj.set_editor_property('override_materials',[]);changed.append(obj.get_name())
 if isinstance(obj,unreal.SceneComponent) and obj.get_name().lower().startswith('hair'):
  obj.set_editor_property('visible',False)
if not changed:raise RuntimeError('Could not find the outfit component template')
unreal.BlueprintEditorLibrary.compile_blueprint(bp);saved=unreal.EditorAssetLibrary.save_loaded_asset(bp,only_if_is_dirty=False)
for actor in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
 if 'AR_PlayerPreview' in [str(t) for t in actor.tags]:
  for c in actor.get_components_by_class(unreal.SkeletalMeshComponent):
   if c.get_name()=='SkeletalMesh':c.set_skeletal_mesh_asset(mesh);c.set_editor_property('override_materials',[])
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
AR_RESULT={'outfit':mesh.get_path_name(),'templates_updated':changed,'blueprint_saved':saved}
(root/'Saved'/'ArabianOutfitIntegration.json').write_text(json.dumps(AR_RESULT,indent=2))
