"""Layer existing authored plants into organic fantasy-desert colonies."""
import unreal,random,math,pathlib,json
root=pathlib.Path(unreal.Paths.project_dir())
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
rng=random.Random(8125232)
for a in actors.get_all_level_actors():
 if 'AR_OrganicGrowth' in [str(t) for t in a.tags]: actors.destroy_actor(a)
cls=unreal.EditorAssetLibrary.load_blueprint_class('/Game/ArabianRunner/Environment/BP_DenseInstances')
lib=unreal.MaterialEditingLibrary
count=0
centers=[]
for i in range(105):
 x=rng.uniform(-1800,38000)
 y=rng.choice([-1,1])*rng.uniform(700,5200)
 centers.append((x,y,rng.uniform(110,490)))
def height(x,y):
 w=1-math.exp(-max(0,abs(y)-550)**2/6500000)
 return w*(310+180*math.sin(x/4100+y/3200)+150*math.sin(y/2000-x/6300)+90*math.cos(x/1800+y/2600))+3*math.sin(x/250)*math.exp(-abs(y)/700)
for j,n in enumerate(['205','225','229']):
 mesh=unreal.load_asset('/Game/Plants/Geometries/SM_asset_'+n)
 actor=actors.spawn_actor_from_class(cls,unreal.Vector())
 actor.set_actor_label('Organic understory '+n)
 actor.tags=['AR_OrganicGrowth']; actor.set_folder_path('Dense Environment/Organic Colonies')
 comp=actor.get_component_by_class(unreal.InstancedStaticMeshComponent)
 comp.set_static_mesh(mesh);comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
 comp.set_cull_distances(16000,34000)
 parent=mesh.static_materials[0].material_interface
 name='MI_OrganicGlow_'+n
 mat=unreal.load_asset('/Game/ArabianRunner/Materials/'+name)
 if not mat:
  mat=unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,'/Game/ArabianRunner/Materials',unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
 lib.set_material_instance_parent(mat,parent)
 lib.set_material_instance_vector_parameter_value(mat,'Emissive_Color (2)',unreal.LinearColor(.0004,.0025,.0018,1))
 if 'Metallic (3)' in [str(p) for p in lib.get_scalar_parameter_names(parent)]: lib.set_material_instance_scalar_parameter_value(mat,'Metallic (3)',0)
 unreal.EditorAssetLibrary.save_loaded_asset(mat)
 comp.set_material(0,mat)
 b=mesh.get_bounds(); extent=max(b.box_extent.x,b.box_extent.y,b.box_extent.z)*2
 for cx,cy,radius in centers:
  for k in range(rng.randint(9,20)):
   angle=rng.uniform(0,math.tau); r=radius*math.sqrt(rng.random())
   x=cx+math.cos(angle)*r;y=cy+math.sin(angle)*r*.65
   if abs(y)<600:continue
   size=rng.uniform(14,65) if k>1 else rng.uniform(100,260)
   scale=size/max(extent,1)
   z=height(x,y)-(b.origin.z-b.box_extent.z)*scale-2
   comp.add_instance(unreal.Transform(location=unreal.Vector(x,y,z),rotation=unreal.Rotator(pitch=rng.uniform(-13,13),yaw=rng.uniform(-180,180),roll=rng.uniform(-7,7)),scale=unreal.Vector(scale*rng.uniform(.8,1.15),scale*rng.uniform(.8,1.15),scale)),world_space=True)
   count+=1
for a in actors.get_all_level_actors():
 if isinstance(a,unreal.DirectionalLight):
  a.set_actor_rotation(unreal.Rotator(pitch=-13,yaw=-35,roll=0),False)
  c=a.get_component_by_class(unreal.DirectionalLightComponent)
  c.set_editor_property('intensity',3.4)
  c.set_light_color(unreal.LinearColor(1,.69,.48,1))
 elif isinstance(a,unreal.SkyLight):
  c=a.get_component_by_class(unreal.SkyLightComponent)
  c.set_editor_property('intensity',1.65)
  c.set_light_color(unreal.LinearColor(.44,.69,1,1))
 elif isinstance(a,unreal.ExponentialHeightFog):
  c=a.get_component_by_class(unreal.ExponentialHeightFogComponent)
  c.set_editor_property('fog_density',.012)

actors.clear_actor_selection_set()
saved=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
AR_RESULT={'saved':saved,'additional_plants':count,'organic_colonies':len(centers),'palette':'amber dusk with cool ambient light and restrained turquoise plant emission'}
(root/'Saved'/'OrganicFantasyDressing.json').write_text(json.dumps(AR_RESULT,indent=2))