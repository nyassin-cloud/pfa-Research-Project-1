import unreal,pathlib,json
mesh=unreal.load_asset('/Game/ArabianRunner/Environment/GoldenFungi/SM_GoldenFungi_Optimized')
wood=unreal.load_asset('/Game/ArabianRunner/Materials/M_GoldenFungiNatural_2');caps=unreal.load_asset('/Game/ArabianRunner/Materials/M_GoldenFungiNatural_1')
for i,slot in enumerate(mesh.static_materials):mesh.set_material(i,wood if 'bark' in str(slot.material_slot_name).lower() else caps)
unreal.EditorAssetLibrary.save_loaded_asset(mesh);unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
AR_RESULT={'saved':True,'bark_and_cap_maps_matched_to_named_slots':True}