import unreal,pathlib,json
root=pathlib.Path(unreal.Paths.project_dir());src=root.parent/'SourceAssets/MonsterTextures';folder='/Game/ArabianRunner/Characters/Monster';tools=unreal.AssetToolsHelpers.get_asset_tools();lib=unreal.MaterialEditingLibrary;sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);report={'textures':[],'materials':[]}
mesh=unreal.load_asset(folder+'/SKM_Monster');anim=unreal.load_asset(folder+'/Monster_MF_Unarmed_Jog_Fwd')
if not mesh or not anim:raise RuntimeError('Prepared Monster rig is missing')
def texture(part,role):
 name='T_Monster_'+part+'_'+role.replace('+','')
 return unreal.load_asset(folder+'/Textures/'+name)
materials={}
for part in ['Body','Armor']:
 name='M_JinnMonster_'+part;m=unreal.load_asset(folder+'/'+name) or tools.create_asset(name,folder,unreal.Material,unreal.MaterialFactoryNew());lib.delete_all_material_expressions(m);samples={}
 for i,role in enumerate(['Albedo','Normal','Metalness+Gloss','Occlusion']):
  tex=texture(part,role);n=lib.create_material_expression(m,unreal.MaterialExpressionTextureSample,-600,i*210);n.texture=tex
  n.set_editor_property('sampler_type',unreal.MaterialSamplerType.SAMPLERTYPE_COLOR if role=='Albedo' else unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL if role=='Normal' else unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR);samples[role]=n
 tint=lib.create_material_expression(m,unreal.MaterialExpressionConstant3Vector,-600,-150);tint.set_editor_property('constant',unreal.LinearColor(.8,.8,.8));mul=lib.create_material_expression(m,unreal.MaterialExpressionMultiply,-250,0);lib.connect_material_expressions(samples['Albedo'],'RGB',mul,'A');lib.connect_material_expressions(tint,'',mul,'B');lib.connect_material_property(mul,'',unreal.MaterialProperty.MP_BASE_COLOR)
 lib.connect_material_property(samples['Normal'],'RGB',unreal.MaterialProperty.MP_NORMAL);lib.connect_material_property(samples['Metalness+Gloss'],'R',unreal.MaterialProperty.MP_METALLIC);lib.connect_material_property(samples['Occlusion'],'R',unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
 gloss=lib.create_material_expression(m,unreal.MaterialExpressionMultiply,-250,420);gloss.set_editor_property('const_b',.604 if part=='Body' else .8);lib.connect_material_expressions(samples['Metalness+Gloss'],'A',gloss,'A');rough=lib.create_material_expression(m,unreal.MaterialExpressionOneMinus,0,420);lib.connect_material_expressions(gloss,'',rough,'');lib.connect_material_property(rough,'',unreal.MaterialProperty.MP_ROUGHNESS)
 lib.recompile_material(m);unreal.EditorAssetLibrary.save_loaded_asset(m,only_if_is_dirty=False);materials[part]=m;report['materials'].append(m.get_path_name())
slots=list(mesh.materials)
for slot in slots:slot.set_editor_property('material_interface',materials['Armor' if 'Armor' in str(slot.material_slot_name) else 'Body'])
mesh.set_editor_property('materials',slots);unreal.EditorAssetLibrary.save_loaded_asset(mesh,only_if_is_dirty=False)

AR_RESULT={"materials_repaired":True}
