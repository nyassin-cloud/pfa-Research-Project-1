import unreal
path='/Game/ArabianRunner/Materials/M_InfiniteSand'
mat=unreal.load_asset(path)
if not mat:
    mat=unreal.EditorAssetLibrary.duplicate_asset('/Game/ArabianRunner/Materials/M_DuneSand',path)
lib=unreal.MaterialEditingLibrary
uv=lib.create_material_expression(mat,unreal.MaterialExpressionTextureCoordinate,-900,0)
uv.set_editor_property('u_tiling',43.0)
uv.set_editor_property('v_tiling',43.0)
for expression in lib.get_material_expressions(mat):
    if isinstance(expression,unreal.MaterialExpressionTextureSample):
        lib.connect_material_expressions(uv,'',expression,'')
lib.recompile_material(mat)
unreal.EditorAssetLibrary.save_loaded_asset(mat)
AR_RESULT={'saved':mat.get_path_name()}
