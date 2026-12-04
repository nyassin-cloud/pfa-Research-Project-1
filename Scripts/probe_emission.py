import unreal
AR_RESULT=[]
for n in ['130','174','175']:
 m=unreal.load_asset('/Game/Plants/Materials/Mi_'+n)
 AR_RESULT.append({'name':n,'emissive':str(unreal.MaterialEditingLibrary.get_material_instance_vector_parameter_value(m,'Emissive_Color (2)'))})