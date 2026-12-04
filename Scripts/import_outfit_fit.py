import unreal,json,pathlib
root=pathlib.Path(unreal.Paths.project_dir());tools=unreal.AssetToolsHelpers.get_asset_tools();original=unreal.load_asset('/Game/ArabianRunner/Characters/Assembled/MH_Explorer/Body/SKM_MH_Explorer_BodyMesh')
folder='/Game/ArabianRunner/Characters/Clothing';source=root.parent/'SourceAssets'/'Character'
def import_skin(name):
 t=unreal.AssetImportTask();t.filename=str(source/(name+'.fbx'));t.destination_path=folder;t.automated=True;t.save=True;t.replace_existing=True
 opts=unreal.FbxImportUI();opts.import_mesh=True;opts.import_as_skeletal=True;opts.import_materials=False;opts.import_textures=False;opts.import_animations=False;opts.create_physics_asset=False;opts.skeleton=original.get_editor_property('skeleton');opts.skeletal_mesh_import_data.set_editor_property('normal_import_method',unreal.FBXNormalImportMethod.FBXNIM_COMPUTE_NORMALS);t.options=opts;tools.import_asset_tasks([t])
 mesh=next((unreal.load_asset(p) for p in t.imported_object_paths if isinstance(unreal.load_asset(p),unreal.SkeletalMesh)),None)
 if not mesh:raise RuntimeError('Failed to import '+name)
 return mesh
outfit=import_skin('SK_ArabianExplorer_Outfit_Fitted');body=import_skin('SK_Explorer_UncoveredBody')
for mesh in [outfit,body]:
 slots=list(mesh.get_editor_property('materials'));original_slots=list(original.get_editor_property('materials'))
 for i,slot in enumerate(slots):
  name=str(slot.material_slot_name)
  if mesh==outfit:
   suffix=next((s for s in ['IvoryCloth','DarkCord','Linen'] if s.lower() in name.lower()),'Linen');mat=unreal.load_asset('/Game/ArabianRunner/Materials/M_Explorer_'+suffix)
  else:mat=next((s.material_interface for s in original_slots if str(s.material_slot_name)==name),original_slots[min(i,len(original_slots)-1)].material_interface)
  slot.material_interface=mat;slots[i]=slot
 mesh.set_editor_property('materials',slots);unreal.EditorAssetLibrary.save_loaded_asset(mesh,only_if_is_dirty=False)
bp=unreal.load_asset('/Game/ArabianRunner/Characters/Assembled/MH_Explorer/BP_MH_Explorer');sys=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem);changed=[]
def update(c):
 name=c.get_name()
 if not isinstance(c,unreal.SkeletalMeshComponent):return
 if name.startswith('Body'):c.set_skeletal_mesh_asset(body);c.set_editor_property('override_materials',[]);changed.append(name)
 elif name.startswith('SkeletalMesh'):c.set_skeletal_mesh_asset(outfit);c.set_editor_property('override_materials',[]);changed.append(name)
for handle in sys.k2_gather_subobject_data_for_blueprint(bp):
 data=unreal.SubobjectDataBlueprintFunctionLibrary.get_data(handle);update(unreal.SubobjectDataBlueprintFunctionLibrary.get_object(data))
unreal.BlueprintEditorLibrary.compile_blueprint(bp);saved=unreal.EditorAssetLibrary.save_loaded_asset(bp,only_if_is_dirty=False)
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
 if 'AR_PlayerPreview' in [str(t) for t in a.tags]:
  for c in a.get_components_by_class(unreal.SkeletalMeshComponent):update(c)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
AR_RESULT={'blueprint_saved':saved,'updated':changed,'covered_body_geometry_removed':True,'fitted_outfit':outfit.get_path_name(),'visible_body':body.get_path_name()}
(root/'Saved'/'OutfitFitIntegration.json').write_text(json.dumps(AR_RESULT,indent=2))
