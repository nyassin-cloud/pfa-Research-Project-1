import unreal,pathlib,json
root=pathlib.Path(unreal.Paths.project_dir());tools=unreal.AssetToolsHelpers.get_asset_tools();lib=unreal.MaterialEditingLibrary;folder='/Game/ArabianRunner/Traps'
unreal.EditorAssetLibrary.make_directory(folder)
materials={'Sandstone':unreal.load_asset('/Game/ArabianRunner/Materials/M_ArabianMasonry_0')}
for name,color,metal,rough in [('Iron',(.055,.067,.072),.8,.38),('Bronze',(.29,.15,.052),.75,.4),('Timber',(.2,.09,.025),0,.8),('WarningOchre',(.58,.13,.018),.15,.7)]:
 path=folder+'/M_Trap_'+name;m=unreal.load_asset(path)
 if not m:m=tools.create_asset('M_Trap_'+name,folder,unreal.Material,unreal.MaterialFactoryNew())
 lib.delete_all_material_expressions(m)
 color_node=lib.create_material_expression(m,unreal.MaterialExpressionConstant3Vector,-400,0);color_node.constant=unreal.LinearColor(*color);lib.connect_material_property(color_node,'',unreal.MaterialProperty.MP_BASE_COLOR)
 for prop,value,y in [(unreal.MaterialProperty.MP_ROUGHNESS,rough,150),(unreal.MaterialProperty.MP_METALLIC,metal,250)]:
  n=lib.create_material_expression(m,unreal.MaterialExpressionConstant,-400,y);n.r=value;lib.connect_material_property(n,'',prop)
 if name=='Timber':
  uv=lib.create_material_expression(m,unreal.MaterialExpressionTextureCoordinate,-700,500);uv.u_tiling=2;uv.v_tiling=2
  for suffix,prop,stype in [('BC',unreal.MaterialProperty.MP_BASE_COLOR,unreal.MaterialSamplerType.SAMPLERTYPE_COLOR),('NRM',unreal.MaterialProperty.MP_NORMAL,unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)]:
   tex=unreal.load_asset('/Game/MOUT_Arabian/Textures/WoodenStakes/Planks/T_Planks_'+suffix)
   if tex:
    n=lib.create_material_expression(m,unreal.MaterialExpressionTextureSample,-400,500);n.texture=tex;n.sampler_type=stype;lib.connect_material_expressions(uv,'',n,'UVs');lib.connect_material_property(n,'RGB',prop)
 lib.recompile_material(m);unreal.EditorAssetLibrary.save_loaded_asset(m,only_if_is_dirty=False);materials[name]=m
report=[]
for file in sorted((root.parent/'SourceAssets'/'Traps').glob('SM_Trap_*.fbx')):
 t=unreal.AssetImportTask();t.filename=str(file);t.destination_path=folder;t.automated=True;t.save=True;t.replace_existing=True
 ui=unreal.FbxImportUI();ui.import_mesh=True;ui.import_as_skeletal=False;ui.import_materials=False;ui.import_textures=False;ui.static_mesh_import_data.set_editor_property('combine_meshes',True);ui.static_mesh_import_data.set_editor_property('auto_generate_collision',False);ui.static_mesh_import_data.set_editor_property('build_nanite',False);ui.static_mesh_import_data.set_editor_property('generate_lightmap_u_vs',False);ui.static_mesh_import_data.set_editor_property('normal_import_method',unreal.FBXNormalImportMethod.FBXNIM_COMPUTE_NORMALS);t.options=ui;tools.import_asset_tasks([t])
 mesh=next((unreal.load_asset(p) for p in t.imported_object_paths if isinstance(unreal.load_asset(p),unreal.StaticMesh)),None)
 if not mesh:raise RuntimeError('Trap mesh import failed: '+file.name)
 for i,slot in enumerate(mesh.static_materials):
  name=str(slot.material_slot_name);mat=next((mat for key,mat in materials.items() if key.lower() in name.lower()),materials['Iron']);mesh.set_material(i,mat)
 unreal.EditorAssetLibrary.save_loaded_asset(mesh,only_if_is_dirty=False);b=mesh.get_bounds();report.append({'mesh':mesh.get_path_name(),'extent':list(b.box_extent.to_tuple()),'origin':list(b.origin.to_tuple())})
(root/'Saved'/'TrapAssetImport.json').write_text(json.dumps(report,indent=2));AR_RESULT={'imported':len(report),'meshes':report}
