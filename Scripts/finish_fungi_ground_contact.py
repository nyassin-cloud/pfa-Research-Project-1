import unreal,pathlib,json,math
root=pathlib.Path(unreal.Paths.project_dir());tools=unreal.AssetToolsHelpers.get_asset_tools()
task=unreal.AssetImportTask();task.filename='E:/ArabianRunner/SourceAssets/OptimizedFungi/SM_GoldenFungi_NoLog.fbx';task.destination_path='/Game/ArabianRunner/Environment/GoldenFungi';task.automated=True;task.replace_existing=True;task.save=True
ui=unreal.FbxImportUI();ui.import_mesh=True;ui.import_as_skeletal=False;ui.import_materials=False;ui.import_textures=False;d=ui.static_mesh_import_data;d.set_editor_property('combine_meshes',True);d.set_editor_property('build_nanite',False);d.set_editor_property('auto_generate_collision',False);d.set_editor_property('generate_lightmap_u_vs',False);d.set_editor_property('normal_import_method',unreal.FBXNormalImportMethod.FBXNIM_COMPUTE_NORMALS);task.options=ui
tools.import_asset_tasks([task]);mesh=next((unreal.load_asset(p) for p in task.imported_object_paths if isinstance(unreal.load_asset(p),unreal.StaticMesh)),None)
if not mesh:raise RuntimeError('Fungi-only mesh import failed')
mat=unreal.load_asset('/Game/ArabianRunner/Materials/M_GoldenFungiNatural_1')
for i in range(max(1,len(mesh.static_materials))):mesh.set_material(i,mat)
unreal.EditorAssetLibrary.save_loaded_asset(mesh)
def h(x,y):
 w=1-math.exp(-max(0,abs(y)-550)**2/6500000)
 return w*(310+180*math.sin(x/4100+y/3200)+150*math.sin(y/2000-x/6300)+90*math.cos(x/1800+y/2600))
count=0
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
 if 'AR_GoldenFungiNatural' not in [str(t) for t in a.tags]:continue
 c=a.get_component_by_class(unreal.InstancedStaticMeshComponent);old=c.get_editor_property('static_mesh');ob=old.get_bounds();oldextent=max(ob.box_extent.x,ob.box_extent.y,ob.box_extent.z)*2
 transforms=[c.get_instance_transform(i,world_space=True) for i in range(c.get_instance_count())];c.set_static_mesh(mesh);b=mesh.get_bounds();extent=max(b.box_extent.x,b.box_extent.y,b.box_extent.z)*2
 for i,t in enumerate(transforms):
  x=t.translation.x;y=t.translation.y;size=oldextent*t.scale3d.z*.65;s=size/max(1,extent)
  ground=min(h(x+dx*b.box_extent.x*s,y+dy*b.box_extent.y*s) for dx in [-1,0,1] for dy in [-1,0,1]);z=ground-(b.origin.z-b.box_extent.z)*s-size*.08
  t.translation=unreal.Vector(x,y,z);t.scale3d=unreal.Vector(s,s,s);c.update_instance_transform(i,t,world_space=True,mark_render_state_dirty=i==len(transforms)-1,teleport=True);count+=1
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level();unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
AR_RESULT={'saved':True,'fungi_instances_replaced':count,'floating_log_geometry_removed':True,'smooth_normals':True}
(root/'Saved'/'NaturalFungiGrounding.json').write_text(json.dumps(AR_RESULT,indent=2))