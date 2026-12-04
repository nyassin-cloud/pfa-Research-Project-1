import unreal,math,pathlib,json
sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
def old_height(x,y):
 w=1-math.exp(-max(0,abs(y)-550)**2/6500000)
 return w*(310+180*math.sin(x/4100+y/3200)+150*math.sin(y/2000-x/6300)+90*math.cos(x/1800+y/2600))+3*math.sin(x/250)*math.exp(-abs(y)/700)
def height(x,y):
 x=(x+3000)%48000-3000;edge=min(x+3000,45000-x)
 if edge>=2000:return old_height(x,y)
 t=max(0,min(1,edge/2000));t=t*t*(3-2*t);seam=(old_height(-3000,y)+old_height(45000,y))*.5
 return old_height(x,y)*t+seam*(1-t)
path='/Game/ArabianRunner/Environment/SM_DesertRouteTile';mesh=unreal.load_asset(path)
if not mesh:
 nx,ny=145,129;vertices=[];triangles=[];uvs=[]
 for j in range(ny):
  y=-28000+j*56000/(ny-1)
  for i in range(nx):
   x=-3000+i*48000/(nx-1);vertices.append(unreal.Vector(x,y,height(x,y)));uvs.append(unreal.Vector2D(x/280,y/280))
 for j in range(ny-1):
  for i in range(nx-1):
   a=j*nx+i;b=a+1;c=a+nx;d=c+1;triangles.extend([unreal.IntVector(a,b,d),unreal.IntVector(a,d,c)])
 buffers=unreal.GeometryScriptSimpleMeshBuffers();buffers.vertices=vertices;buffers.triangles=triangles;buffers.uv0=uvs;dynamic=unreal.DynamicMesh();dynamic.append_buffers_to_mesh(buffers)
 options=unreal.GeometryScriptCreateNewStaticMeshAssetOptions();options.enable_recompute_normals=True;options.enable_recompute_tangents=True;options.enable_collision=True
 result=unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dynamic,path,options);mesh=result[0] if isinstance(result,tuple) else result
 if not mesh:raise RuntimeError('Could not create a repeatable terrain section')
 mesh.set_material(0,unreal.load_asset('/Game/ArabianRunner/Materials/M_DuneSand'));mesh.get_editor_property('body_setup').set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);unreal.EditorAssetLibrary.save_loaded_asset(mesh,only_if_is_dirty=False)
actors=sub.get_all_level_actors();terrain=next((a for a in actors if a.get_actor_label()=='Wind-sculpted dunes'),None)
if not terrain:raise RuntimeError('Original terrain actor missing')
terrain.static_mesh_component.set_static_mesh(mesh);terrain.tags=list(set([str(t) for t in terrain.tags]+['AR_LoopTerrain']));terrain.set_actor_location(unreal.Vector(),False,False)
for a in list(actors):
 if a.get_actor_label()=='Continuing desert terrain':sub.destroy_actor(a)
a=sub.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(48000,0,0));a.static_mesh_component.set_static_mesh(mesh);a.tags=['AR_LoopTerrain'];a.set_actor_label('Continuing desert terrain');a.set_folder_path('Landscape')
# Only adjust contact height in seam bands. All planting XY positions stay fixed.
count=0
for a in sub.get_all_level_actors():
 if 'AR_TerrainSeamAdjusted' in [str(t) for t in a.tags]:continue
 for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
  for i in range(c.get_instance_count()):
   t=c.get_instance_transform(i,world_space=True);p=t.translation;delta=height(p.x,p.y)-old_height(p.x,p.y)
   if abs(delta)>.1:p.z+=delta;t.translation=p;c.update_instance_transform(i,t,world_space=True,mark_render_state_dirty=True,teleport=True);count+=1
 if a.get_components_by_class(unreal.InstancedStaticMeshComponent):a.tags=list(a.tags)+['AR_TerrainSeamAdjusted']
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level();unreal.EditorLevelLibrary.editor_invalidate_viewports();AR_RESULT={'terrain_sections':2,'seam_contact_adjustments':count,'plant_xy_layout_preserved':True}
(pathlib.Path(unreal.Paths.project_dir())/'Saved'/'ContinuousTerrain.json').write_text(json.dumps(AR_RESULT,indent=2))
