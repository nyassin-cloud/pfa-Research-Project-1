import unreal,pathlib,json,math,random
root=pathlib.Path(unreal.Paths.project_dir());sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);tools=unreal.AssetToolsHelpers.get_asset_tools();rng=random.Random(7013)
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world();report={'warnings':[]}
# Import the real skull/jaw assembly, preserving a 7.4m clear broken lower opening.
t=unreal.AssetImportTask();t.filename=str(root.parent/'SourceAssets'/'Bones'/'SM_AncientOpenMaw.fbx');t.destination_path='/Game/ArabianRunner/Environment';t.automated=True;t.save=True;t.replace_existing=True
ui=unreal.FbxImportUI();ui.import_mesh=True;ui.import_as_skeletal=False;ui.import_materials=False;ui.import_textures=False;ui.static_mesh_import_data.combine_meshes=True;ui.static_mesh_import_data.auto_generate_collision=False;ui.static_mesh_import_data.build_nanite=False;ui.static_mesh_import_data.generate_lightmap_u_vs=False;ui.static_mesh_import_data.normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_COMPUTE_NORMALS;t.options=ui;tools.import_asset_tasks([t])
maw=next((unreal.load_asset(p) for p in t.imported_object_paths if isinstance(unreal.load_asset(p),unreal.StaticMesh)),None)
if not maw:raise RuntimeError('Animal jaw gate import failed')
bone=unreal.load_asset('/Game/ArabianRunner/Materials/M_WeatheredBone')
for i in range(len(maw.static_materials)):maw.set_material(i,bone)
bs=maw.get_editor_property('body_setup');bs.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
unreal.EditorAssetLibrary.save_loaded_asset(maw,only_if_is_dirty=False)
for a in list(sub.get_all_level_actors()):
 if a.get_actor_label()=='Half-buried distant gateway' or 'AR_OpenMawGate' in [str(v) for v in a.tags]:sub.destroy_actor(a)
a=sub.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(19000,0,0));a.static_mesh_component.set_static_mesh(maw);a.tags=['AR_LoopScenery','AR_OpenMawGate'];a.set_actor_label('Ancient beast - open fossil mouth gateway');a.set_folder_path('Arabian World/Architecture');report['maw_gateway']=True


unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
AR_RESULT=report
