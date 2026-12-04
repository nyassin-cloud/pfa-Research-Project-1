import unreal,pathlib,json
root=pathlib.Path(unreal.Paths.project_dir());lib=unreal.MaterialEditingLibrary
source=(root/'Scripts'/'build_desert_scene.py').read_text().split("surface='/Game/")[0].replace("'const_alpha',.72","'const_alpha',.16")
ns={};exec(source,ns);base='/Game/MOUT_Arabian/Materials/SubstanceTilingMaterials/'
for i,(folder,prefix,color) in enumerate([('M_StoneWall1_SBSAR','stonewall_INST',(.65,.48,.28)),('M_StoneWall2_SBSAR','stonewall2_INST',(.57,.40,.23))]):
 mat=ns['material']('M_ArabianMasonry_'+str(i),color,unreal.load_asset(base+folder+'/'+prefix+'_basecolor'),unreal.load_asset(base+folder+'/'+prefix+'_normal'))
 tex=unreal.load_asset(base+folder+'/'+prefix+'_roughness');node=lib.create_material_expression(mat,unreal.MaterialExpressionTextureSample,-500,600);node.set_editor_property('texture',tex);node.set_editor_property('sampler_type',unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE);lib.connect_material_property(node,'R',unreal.MaterialProperty.MP_ROUGHNESS);lib.recompile_material(mat);unreal.EditorAssetLibrary.save_loaded_asset(mat)
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);saved_bases=set()
for a in actors.get_all_level_actors():
 for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
  for i in range(c.get_num_materials()):
   mat=c.get_material(i)
   while isinstance(mat,unreal.MaterialInstanceConstant):mat=mat.get_editor_property('parent')
   if isinstance(mat,unreal.Material) and mat.get_path_name() not in saved_bases:
    lib.set_material_usage(mat,unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES);unreal.EditorAssetLibrary.save_loaded_asset(mat);saved_bases.add(mat.get_path_name())
unreal.EditorLevelLibrary.set_level_viewport_camera_info(unreal.Vector(-2400,0,1100),unreal.Rotator(pitch=-8,yaw=0))
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level();unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
AR_RESULT={'repaired_masonry_samplers':2,'instanced_materials_saved':len(saved_bases),'saved':True}
(root/'Saved'/'MaterialFinishValidation.json').write_text(json.dumps(AR_RESULT,indent=2))