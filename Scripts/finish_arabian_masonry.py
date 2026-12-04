import unreal,pathlib,json,math
root=pathlib.Path(unreal.Paths.project_dir());lib=unreal.MaterialEditingLibrary
source=(root/'Scripts'/'build_desert_scene.py').read_text().split("surface='/Game/")[0].replace("'const_alpha',.72","'const_alpha',.16")
ns={};exec(source,ns)
base='/Game/MOUT_Arabian/Materials/SubstanceTilingMaterials/'
materials=[]
for folder,prefix,color in [('M_StoneWall1_SBSAR','stonewall_INST',(.65,.48,.28)),('M_StoneWall2_SBSAR','stonewall2_INST',(.57,.40,.23))]:
 texture=unreal.load_asset(base+folder+'/'+prefix+'_basecolor');normal=unreal.load_asset(base+folder+'/'+prefix+'_normal')
 if not texture:raise RuntimeError('Missing baked masonry textures: '+folder)
 mat=ns['material']('M_ArabianMasonry_'+str(len(materials)),color,texture,normal)
 rough=unreal.load_asset(base+folder+'/'+prefix+'_roughness')
 if rough:
  node=lib.create_material_expression(mat,unreal.MaterialExpressionTextureSample,-500,600);node.set_editor_property('texture',rough);node.set_editor_property('sampler_type',unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE)
  lib.connect_material_property(node,'R',unreal.MaterialProperty.MP_ROUGHNESS);lib.recompile_material(mat);unreal.EditorAssetLibrary.save_loaded_asset(mat)
 materials.append(mat)
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);replaced=0;moved=0
for a in actors.get_all_level_actors():
 if not a.get_actor_label().startswith('Arabian courtyard building'):continue
 for c in a.get_components_by_class(unreal.StaticMeshComponent):
  for i in range(c.get_num_materials()):
   old=c.get_material(i)
   if old and 'Stonewall' in old.get_name():
    c.set_material(i,materials[1 if '02' in old.get_name() else 0]);replaced+=1
 origin,extent=a.get_actor_bounds(False);loc=a.get_actor_location()
 clearance=extent.y+1000
 if abs(origin.y)<clearance:
  sign=1 if loc.y>=0 else -1;delta=sign*clearance-origin.y
  a.set_actor_location(unreal.Vector(loc.x,loc.y+delta,loc.z),False,False);moved+=1
actors.clear_actor_selection_set()
unreal.EditorLevelLibrary.set_level_viewport_camera_info(unreal.Vector(-2200,-1000,650),unreal.Rotator(pitch=-3,yaw=10))
saved=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level();unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
AR_RESULT={'saved':saved,'masonry_slots_textured':replaced,'buildings_set_back_from_route':moved}
(root/'Saved'/'ArabianMasonryFinish.json').write_text(json.dumps(AR_RESULT,indent=2))