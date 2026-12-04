"""Densely dress the saved environment using the user's scanned vegetation and props."""
import unreal,pathlib,shutil,random,json,math
root=pathlib.Path(unreal.Paths.project_dir())
source=pathlib.Path('F:/Unreal/desert/Content')
registry=unreal.AssetRegistryHelpers.get_asset_registry()
pending=['/Game/Plants/Geometries/SM_asset_205','/Game/Plants/Geometries/SM_asset_225','/Game/Plants/Geometries/SM_asset_229',
'/Game/Fab/Megascans/3D/Grassland_African_Animal_Skull_Bone_Large_03_wjfqcf3/Mid/SM_wjfqcf3_tier_2/StaticMeshes/SM_wjfqcf3_tier_2']
seen=set(); missing=[]
opts=unreal.AssetRegistryDependencyOptions(include_soft_package_references=True,include_hard_package_references=True)
while pending:
    package=str(pending.pop())
    if package in seen or not package.startswith('/Game/'): continue
    seen.add(package)
    rel=package[6:]+'.uasset'
    src=source/rel; dst=root/'Content'/rel
    if not dst.exists():
        if not src.exists(): missing.append(package); continue
        dst.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(src,dst)
        for ext in ['.ubulk','.uexp']:
            if src.with_suffix(ext).exists(): shutil.copy2(src.with_suffix(ext),dst.with_suffix(ext))
    registry.scan_files_synchronous([str(dst)],force_rescan=True)
    pending.extend(str(x) for x in registry.get_dependencies(package,opts))
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for actor in actors.get_all_level_actors():
    if 'AR_DenseDressing' in [str(tag) for tag in actor.tags]: actors.destroy_actor(actor)
bp_path='/Game/ArabianRunner/Environment/BP_DenseInstances'
bp=unreal.load_asset(bp_path)
if not bp:
    factory=unreal.BlueprintFactory()
    factory.set_editor_property('parent_class',unreal.Actor)
    bp=unreal.AssetToolsHelpers.get_asset_tools().create_asset('BP_DenseInstances','/Game/ArabianRunner/Environment',unreal.Blueprint,factory)
    sub=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    handles=sub.k2_gather_subobject_data_for_blueprint(bp)
    params=unreal.AddNewSubobjectParams(parent_handle=handles[0],new_class=unreal.InstancedStaticMeshComponent,blueprint_context=bp)
    handle,reason=sub.add_new_subobject(params)
    if str(reason): raise RuntimeError(str(reason))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    unreal.EditorAssetLibrary.save_loaded_asset(bp)
instance_class=unreal.EditorAssetLibrary.load_blueprint_class(bp_path)
rng=random.Random(523212)
def height(x,y):
    weight=1-math.exp(-max(0,abs(y)-550)**2/6500000)
    return weight*(310+180*math.sin(x/4100+y/3200)+150*math.sin(y/2000-x/6300)+90*math.cos(x/1800+y/2600))+3*math.sin(x/250)*math.exp(-abs(y)/700)
def instances(asset,label):
    if not asset: return None
    actor=actors.spawn_actor_from_class(instance_class,unreal.Vector())
    actor.set_actor_label(label)
    actor.tags=['AR_DenseDressing']
    actor.set_folder_path('Dense Environment/'+label)
    comp=actor.get_component_by_class(unreal.InstancedStaticMeshComponent)
    if not comp: raise RuntimeError('The instancing component was not created.')
    comp.set_static_mesh(asset)
    comp.set_cull_distances(14000,32000)
    comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    return comp
plants=[unreal.load_asset('/Game/Plants/Geometries/SM_asset_'+n) for n in ['205','225','229']]
rock_paths=[
'/Game/Scene_QuarrySlate/Assets/MS/3D/Qua_Sla_Rock_M_01/SM_Qua_Sla_Rock_M_01',
'/Game/Scene_QuarrySlate/Assets/MS/3D/Qua_Sla_Rock_S_02/SM_Qua_Sla_Rock_S_02',
'/Game/Scene_QuarrySlate/Assets/MS/3D/Qua_Sla_Pile_Rock_S_01/SM_Qua_Sla_Pile_Rock_S_01',
'/Game/Scene_QuarrySlate/Assets/MS/3D/Qua_Sla_Patch_Gravel_Coarse_01/SM_Qua_Sla_Patch_Gravel_Coarse_01']
rocks=[unreal.load_asset(path) for path in rock_paths]
urn=unreal.load_asset('/Game/ArabianRunner/Environment/SM_WeatheredClayUrn')
count=0; report=[]
for index,asset in enumerate(plants+rocks+[urn]):
    if not asset: continue
    plant=index<3
    pot=index==7
    comp=instances(asset,('Vegetation ' if plant else 'Pottery ' if pot else 'Rubble ')+asset.get_name())
    if not comp: continue
    bounds=asset.get_bounds()
    extent=max(bounds.box_extent.x,bounds.box_extent.y,bounds.box_extent.z)*2
    amount=420 if plant else 100 if pot else 500
    for i in range(amount):
        # Dense clusters along both sides, with a continuous nine metre clear corridor.
        center_x=rng.choice([0,1800,4500,7000,11000,15000,21000,28000,36000])
        x=center_x+rng.gauss(0,1000)
        y=rng.choice([-1,1])*(620+abs(rng.gauss(1100,1050)))
        size=rng.uniform(55,220) if plant else rng.uniform(30,115) if pot else rng.uniform(12,150)
        scale=size/max(1,extent)
        z=height(x,y)-(bounds.origin.z-bounds.box_extent.z)*scale
        if not plant: z-=size*.06
        rotation=unreal.Rotator(pitch=rng.uniform(-4,4) if plant else rng.uniform(-12,12),yaw=rng.uniform(-180,180),roll=0)
        comp.add_instance(unreal.Transform(location=unreal.Vector(x,y,z),rotation=rotation,scale=unreal.Vector(scale,scale,scale)),world_space=True)
        count+=1
    report.append({'mesh':asset.get_path_name(),'instances':amount,'bounds':str(bounds.box_extent)})
saved=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
unreal.EditorLevelLibrary.set_level_viewport_camera_info(unreal.Vector(-2200,-1600,550),unreal.Rotator(pitch=-1,yaw=13))
AR_RESULT={'saved':saved,'new_instances':count,'groups':report,'missing_dependencies':missing}
(root/'Saved'/'DenseDressing.json').write_text(json.dumps(AR_RESULT,indent=2))
