import unreal,pathlib,json
root=pathlib.Path(unreal.Paths.project_dir());src=root.parent/'SourceAssets/MonsterTextures';folder='/Game/ArabianRunner/Characters/Monster';tools=unreal.AssetToolsHelpers.get_asset_tools();lib=unreal.MaterialEditingLibrary;sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);report={'textures':[],'materials':[]}
mesh=unreal.load_asset(folder+'/SKM_Monster');anim=unreal.load_asset(folder+'/Monster_MF_Unarmed_Jog_Fwd')
if not mesh or not anim:raise RuntimeError('Prepared Monster rig is missing')
def texture(part,role):
 suffix='SkinAll' if role in ['Normal','Occlusion'] else 'Skin2';file=src/('T_Monster_'+part+'_'+role+'_'+suffix+'.tga')
 if not file.exists() or file.stat().st_size<1000:raise RuntimeError('Texture bundle incomplete: '+str(file))
 name='T_Monster_'+part+'_'+role.replace('+','');t=unreal.AssetImportTask();t.filename=str(file);t.destination_path=folder+'/Textures';t.destination_name=name;t.automated=True;t.save=True;t.replace_existing=True;tools.import_asset_tasks([t]);tex=unreal.load_asset(folder+'/Textures/'+name)
 tex.set_editor_property('srgb',role=='Albedo')
 if role=='Normal':tex.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_NORMALMAP)
 unreal.EditorAssetLibrary.save_loaded_asset(tex,only_if_is_dirty=False);report['textures'].append(tex.get_path_name());return tex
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
for a in list(sub.get_all_level_actors()):
 if 'AR_JinnCreature' in [str(v) for v in a.tags]:sub.destroy_actor(a)
b=mesh.get_bounds();scale=260/(b.box_extent.z*2);base_z=-(b.origin.z-b.box_extent.z)*scale
a=sub.spawn_actor_from_class(unreal.SkeletalMeshActor,unreal.Vector(-164,-130,base_z),unreal.Rotator(yaw=-90));a.set_actor_label('Monster - smoky jinn pursuer');a.tags=['AR_JinnCreature'];a.set_folder_path('Gameplay/Pursuer');c=a.skeletal_mesh_component;c.set_skeletal_mesh_asset(mesh);c.set_mobility(unreal.ComponentMobility.MOVABLE);c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION);a.set_actor_enable_collision(False);a.set_actor_scale3d(unreal.Vector(scale,scale,scale));c.override_animation_data(anim,True,True,0,1.35)
for a in sub.get_all_level_actors():
 if 'AR_VolumeJinn' in [str(v) for v in a.tags]:a.set_actor_location(unreal.Vector(-164,-130,100),False,False);a.set_actor_scale3d(unreal.Vector(2.8,3.3,2.8))
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level();unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True);unreal.EditorLevelLibrary.editor_invalidate_viewports()
report.update(monster_placed=True,height_cm=260,smoke_retained=True,emissive_eyes=False,animation_serialized=True);(root/'Saved/MonsterChaseIntegration.json').write_text(json.dumps(report,indent=2));AR_RESULT=report
