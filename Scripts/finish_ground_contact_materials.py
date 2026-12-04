import unreal,json,pathlib
sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);saved=set();buried=0
for a in sub.get_all_level_actors():
 for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
  for mat in c.get_materials():
   while isinstance(mat,unreal.MaterialInstanceConstant):mat=mat.get_editor_property('parent')
   if isinstance(mat,unreal.Material) and mat.get_path_name() not in saved:
    unreal.MaterialEditingLibrary.set_material_usage(mat,unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES);unreal.EditorAssetLibrary.save_loaded_asset(mat,only_if_is_dirty=False);saved.add(mat.get_path_name())
 if a.get_actor_label().startswith(('Scanned canyon','Scanned ledge')) and 'AR_FoundationSeated' not in [str(t) for t in a.tags]:
  o,e=a.get_actor_bounds(False);p=a.get_actor_location();p.z-=min(180,e.z*.25);a.set_actor_location(p,False,False);a.tags=list(a.tags)+['AR_FoundationSeated'];buried+=1
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level();AR_RESULT={'instanced_materials_force_saved':len(saved),'rock_foundations_seated':buried}
