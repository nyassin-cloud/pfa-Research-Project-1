import unreal
m=unreal.load_asset('/Game/ArabianRunner/Environment/GoldenFungi/SM_GoldenFungi_Optimized')
AR_RESULT=[{'slot':str(s.material_slot_name),'material':s.material_interface.get_path_name() if s.material_interface else None} for s in m.static_materials]