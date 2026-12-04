import unreal,pathlib,json
lib=unreal.MaterialEditingLibrary;tools=unreal.AssetToolsHelpers.get_asset_tools();sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in sub.get_all_level_actors():
 if isinstance(a,unreal.ExponentialHeightFog):
  c=a.get_component_by_class(unreal.ExponentialHeightFogComponent);c.set_volumetric_fog(True);c.set_editor_property('fog_inscattering_luminance',unreal.LinearColor(.57,.49,.37));c.set_editor_property('volumetric_fog_emissive',unreal.LinearColor(0,0,0))
path='/Game/ArabianRunner/Materials/M_WindblownSand';m=unreal.load_asset(path)
if not m:m=tools.create_asset('M_WindblownSand','/Game/ArabianRunner/Materials',unreal.Material,unreal.MaterialFactoryNew())
lib.delete_all_material_expressions(m);m.set_editor_property('blend_mode',unreal.BlendMode.BLEND_TRANSLUCENT);m.set_editor_property('two_sided',True)
color=lib.create_material_expression(m,unreal.MaterialExpressionConstant3Vector,-400,0);color.constant=unreal.LinearColor(.48,.36,.22);lib.connect_material_property(color,'',unreal.MaterialProperty.MP_BASE_COLOR)
uv=lib.create_material_expression(m,unreal.MaterialExpressionTextureCoordinate,-650,200);clock=lib.create_material_expression(m,unreal.MaterialExpressionTime,-650,350);n=lib.create_material_expression(m,unreal.MaterialExpressionCustom,-350,200);n.set_editor_property('output_type',unreal.CustomMaterialOutputType.CMOT_FLOAT1)
inputs=[]
for name in ['UV','T']:
 i=unreal.CustomInput();i.set_editor_property('input_name',name);inputs.append(i)
n.set_editor_property('inputs',inputs);n.set_editor_property('code','float2 p=UV*float2(8,3)+float2(T*0.045,T*0.009); float v=0.5+0.22*sin(p.x*2.1+sin(p.y*3.7))+0.14*sin(p.x*4.7-p.y*2.8); float e=saturate(UV.x*(1-UV.x)*UV.y*(1-UV.y)*16); return saturate(v-0.25)*e*e*0.035;');lib.connect_material_expressions(uv,'',n,'UV');lib.connect_material_expressions(clock,'',n,'T');lib.connect_material_property(n,'',unreal.MaterialProperty.MP_OPACITY)
rough=lib.create_material_expression(m,unreal.MaterialExpressionConstant,-350,450);rough.r=1;lib.connect_material_property(rough,'',unreal.MaterialProperty.MP_ROUGHNESS);lib.recompile_material(m);unreal.EditorAssetLibrary.save_loaded_asset(m,only_if_is_dirty=False)
for a in list(sub.get_all_level_actors()):
 if 'AR_AtmosphericDust' in [str(t) for t in a.tags]:sub.destroy_actor(a)
plane=unreal.load_asset('/Engine/BasicShapes/Plane')
for i in range(10):
 a=sub.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(3000+i*4500,(-1 if i%2 else 1)*300,140),unreal.Rotator(pitch=90));c=a.static_mesh_component;c.set_static_mesh(plane);c.set_material(0,m);c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION);c.set_editor_property('cast_shadow',False);a.set_actor_scale3d(unreal.Vector(3,45,1));a.tags=['AR_AtmosphericDust','AR_LoopScenery'];a.set_actor_label('Windblown sand veil %02d'%i);a.set_folder_path('Arabian World/Atmosphere')
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level();AR_RESULT={'volumetric_sand_haze':True,'windblown_dust_veils':10,'emissive_glow':False}
