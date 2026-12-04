import unreal,pathlib,json
lib=unreal.MaterialEditingLibrary;base='/Game/MOUT_Arabian/Materials/SubstanceTilingMaterials/'
fixed=[]
for folder,name,index in [('M_StoneWall1_SBSAR','M_Stonewall',0),('M_StoneWall2_SBSAR','M_Stonewall_02',1)]:
 mat=unreal.load_asset(base+folder+'/'+name);parent=unreal.load_asset('/Game/ArabianRunner/Materials/M_ArabianMasonry_'+str(index))
 if not mat or not parent:raise RuntimeError('Missing masonry material')
 lib.set_material_instance_parent(mat,parent);unreal.EditorAssetLibrary.save_loaded_asset(mat);fixed.append(mat.get_path_name())
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
AR_RESULT={'materials_repaired':fixed,'uses_baked_textures_without_substance_runtime':True}
(pathlib.Path(unreal.Paths.project_dir())/'Saved'/'MasonryMaterialRepair.json').write_text(json.dumps(AR_RESULT,indent=2))