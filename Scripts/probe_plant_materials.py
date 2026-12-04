import unreal,json,pathlib
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors.clear_actor_selection_set()
result=[]
for n in ['205','225','229']:
 mesh=unreal.load_asset('/Game/Plants/Geometries/SM_asset_'+n)
 mats=[]
 for slot in mesh.static_materials:
  mat=slot.material_interface
  mats.append({'path':mat.get_path_name(),'vectors':[str(x) for x in unreal.MaterialEditingLibrary.get_vector_parameter_names(mat)],'scalars':[str(x) for x in unreal.MaterialEditingLibrary.get_scalar_parameter_names(mat)]})
 result.append({'mesh':n,'materials':mats})
AR_RESULT=result