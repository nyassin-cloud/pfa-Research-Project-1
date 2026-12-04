"""Creates persistent runtime materials. No editor Python is required by the packaged game."""
import unreal, pathlib, json

ROOT = pathlib.Path(unreal.Paths.project_dir())
LIB = unreal.MaterialEditingLibrary
DEST = '/Game/ArabianRunner/Materials'
unreal.EditorAssetLibrary.make_directory(DEST)
unreal.EditorAssetLibrary.make_directory('/Game/ArabianRunner/Textures')
smoke_texture_path = '/Game/ArabianRunner/Textures/T_JinnSmoke'
if not unreal.EditorAssetLibrary.does_asset_exist(smoke_texture_path):
    unreal.EditorAssetLibrary.duplicate_asset('/Engine/Tutorial/SubEditors/TutorialAssets/T_soft_smoke', smoke_texture_path)
smoke_texture = unreal.load_asset(smoke_texture_path)
if not smoke_texture:
    raise RuntimeError('Could not create the cookable project smoke texture.')
unreal.EditorAssetLibrary.save_loaded_asset(smoke_texture)

def make(name, color, glow=0, smoke=False):
    path = DEST + '/' + name
    existing = unreal.load_asset(path)
    if existing:
        if smoke:
            for expression in LIB.get_material_expressions(existing):
                if isinstance(expression, unreal.MaterialExpressionTextureSample):
                    expression.set_editor_property('texture', smoke_texture)
            LIB.recompile_material(existing)
            unreal.EditorAssetLibrary.save_loaded_asset(existing)
        return existing
    material = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, DEST, unreal.Material, unreal.MaterialFactoryNew())
    material.set_editor_property('two_sided', True)
    value = LIB.create_material_expression(material, unreal.MaterialExpressionConstant3Vector, -400, 0)
    value.set_editor_property('constant', unreal.LinearColor(*color, 1))
    LIB.connect_material_property(value, '', unreal.MaterialProperty.MP_BASE_COLOR)
    if glow:
        emission = LIB.create_material_expression(material, unreal.MaterialExpressionConstant3Vector, -400, 150)
        emission.set_editor_property('constant', unreal.LinearColor(color[0]*glow, color[1]*glow, color[2]*glow, 1))
        LIB.connect_material_property(emission, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    if smoke:
        material.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT)
        texture = smoke_texture
        if not texture:
            raise RuntimeError('The engine soft smoke texture is missing.')
        sample = LIB.create_material_expression(material, unreal.MaterialExpressionTextureSample, -650, 300)
        sample.set_editor_property('texture', texture)
        amount = LIB.create_material_expression(material, unreal.MaterialExpressionMultiply, -200, 300)
        amount.set_editor_property('const_b', .20)
        LIB.connect_material_expressions(sample, 'R', amount, 'A')
        LIB.connect_material_property(amount, '', unreal.MaterialProperty.MP_OPACITY)
    else:
        roughness = LIB.create_material_expression(material, unreal.MaterialExpressionConstant, -200, 400)
        roughness.set_editor_property('r', .65)
        LIB.connect_material_property(roughness, '', unreal.MaterialProperty.MP_ROUGHNESS)
    LIB.recompile_material(material)
    unreal.EditorAssetLibrary.save_loaded_asset(material)
    return material

materials = {}
for name, color, glow, smoke in [
    ('M_JinnSmoke', (.009,.012,.017), 0, True),
    ('M_JinnEyes', (1,.22,.025), 8, False),
    ('M_DartWarning', (1,.08,.015), 3, False),
    ('M_RelicGold', (.85,.52,.12), .2, False),
]:
    materials[name] = make(name, color, glow, smoke).get_path_name()
AR_RESULT = {'materials':materials, 'production_character_ready':False}
(ROOT/'Saved'/'RuntimeArtReport.json').write_text(json.dumps(AR_RESULT,indent=2))
