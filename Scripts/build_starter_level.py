"""Build a native environment from local assets; never generate a fake player."""
import json
import math
import pathlib
import random
import shutil
import unreal

ROOT = pathlib.Path(unreal.Paths.project_dir()).resolve()
REQUEST = globals().get('AR_REQUEST', {})
SOURCE = pathlib.Path('F:/Unreal/desert/Content/Scene_QuarrySlate')
RESULTS = ROOT / 'Saved' / 'EnvironmentBuild'
RESULTS.mkdir(parents=True, exist_ok=True)

def inspect():
    report = {'source': str(SOURCE), 'available': SOURCE.is_dir(), 'folders': [],
              'materials': [], 'mesh_candidates': []}
    if SOURCE.is_dir():
        for folder in (SOURCE / 'Assets').iterdir():
            if folder.is_dir():
                files = list(folder.rglob('*'))
                report['folders'].append({'name': str(folder.relative_to(SOURCE)),
                    'bytes': sum(p.stat().st_size for p in files if p.is_file())})
        report['materials'] = [str(p.relative_to(SOURCE)) for p in SOURCE.rglob('*.uasset')
            if p.name.startswith(('MI_', 'M_', 'MF_'))][:200]
        report['mesh_candidates'] = [str(p.relative_to(SOURCE)) for p in SOURCE.rglob('SM_*.uasset')][:100]
    report['api'] = {}
    for name in ('EditorLevelLibrary', 'LevelEditorSubsystem', 'StaticMeshEditorSubsystem',
                 'MaterialEditingLibrary', 'BlueprintGraphLibrary', 'BlueprintNodeLibrary',
                 'EdGraph', 'EdGraphPin', 'BlueprintNodeSpawner', 'K2Node_CallFunction'):
        cls = getattr(unreal, name, None)
        report['api'][name] = [method for method in dir(cls) if not method.startswith('_')] if cls else None
    return report

def copy_local_packages():
    source_content = SOURCE.parent
    destination = ROOT / 'Content'
    registry = unreal.AssetRegistryHelpers.get_asset_registry()
    names = ['Qua_Sla_Cluster_Ledge_Rock_M_01', 'Qua_Sla_Ledge_Rock_L_01',
             'Qua_Sla_Ledge_Rock_M_01', 'Qua_Sla_Rock_M_01',
             'Qua_Sla_Rock_S_02', 'Qua_Sla_Pile_Rock_S_01',
             'Qua_Sla_Patch_Gravel_Coarse_01']
    initial = [SOURCE / 'Assets' / 'MS' / '3D' / name / ('SM_' + name + '.uasset') for name in names]
    initial += [SOURCE / 'Assets' / 'Custom' / 'Qua_Sla_Ground_01' / 'SM_Qua_Sla_Ground_01.uasset']
    initial += [SOURCE / 'Assets' / 'MS' / 'Surfaces' / 'Qua_Sla_Ground_Gravel_Rocky_02' / 'MI_Qua_Sla_Ground_Gravel_Rocky_02.uasset']
    queue = ['/Game/' + p.relative_to(source_content).with_suffix('').as_posix() for p in initial if p.is_file()]
    options = unreal.AssetRegistryDependencyOptions(include_hard_package_references=True, include_soft_package_references=True)
    visited, missing, copied = set(), [], []
    copied_bytes = 0
    while queue:
        package = str(queue.pop(0))
        if package in visited or not package.startswith('/Game/'):
            continue
        visited.add(package)
        relative = pathlib.Path(package[len('/Game/'):])
        source = source_content / relative.with_suffix('.uasset')
        if not source.is_file():
            missing.append(package)
            continue
        target = destination / relative.with_suffix('.uasset')
        target.parent.mkdir(parents=True, exist_ok=True)
        for extension in ('.uasset', '.uexp', '.ubulk'):
            src = source.with_suffix(extension)
            dst = target.with_suffix(extension)
            if src.is_file() and not dst.exists():
                copied_bytes += src.stat().st_size
                if copied_bytes > 3_000_000_000:
                    raise RuntimeError('Asset copy budget exceeded; stopped before copying more.')
                shutil.copy2(src, dst)
        registry.scan_files_synchronous([str(target)], force_rescan=True)
        copied.append(package)
        queue.extend(str(dep) for dep in registry.get_dependencies(package, options) if str(dep).startswith('/Game/'))
    return {'source_project': str(source_content.parent), 'copied_packages': copied,
            'bytes_copied': copied_bytes, 'missing_source_dependencies': missing,
            'mesh_packages': ['/Game/' + p.relative_to(source_content).with_suffix('').as_posix() for p in initial[:-1] if p.is_file()]}

def terrain_height(x, y):
    if REQUEST.get('use_scanned_ground'):
        return 0.0
    # A flat, walkable centre blends smoothly into broad wind-shaped dunes.
    t = max(0.0, min(1.0, (abs(y) - 650.0) / 6500.0))
    blend = t * t * (3.0 - 2.0 * t)
    dunes = (1000.0 + 700.0 * math.sin(x / 7400.0 + y / 8900.0)
             + 480.0 * math.sin(y / 4100.0 - x / 12000.0)
             + 160.0 * math.sin(x / 2100.0 + y / 3100.0))
    return blend * max(100.0, dunes) - 18.0

def create_terrain():
    if REQUEST.get('use_scanned_ground'):
        ground = unreal.load_asset('/Game/Scene_QuarrySlate/Assets/Custom/Qua_Sla_Ground_01/SM_Qua_Sla_Ground_01')
        if not ground:
            raise RuntimeError('The scanned ground asset did not load.')
        return ground
    asset_path = '/Game/ArabianRunner/Environment/SM_DesertTerrain'
    existing = unreal.load_asset(asset_path)
    if existing:
        return existing
    output = ROOT / 'SourceAssets' / 'desert_terrain.obj'
    output.parent.mkdir(parents=True, exist_ok=True)
    nx, ny = 192, 128
    with output.open('w', encoding='ascii') as stream:
        stream.write('# Arabian Runner smooth terrain; units are centimetres.\n')
        for iy in range(ny + 1):
            y = -40000.0 + iy / ny * 80000.0
            for ix in range(nx + 1):
                x = -12000.0 + ix / nx * 160000.0
                z = terrain_height(x, y)
                # OBJ is Y-up. Legacy FBX import converts this to Unreal Z-up.
                stream.write(f'v {x:.5f} {z:.5f} {-y:.5f}\n')
        for iy in range(ny + 1):
            for ix in range(nx + 1):
                stream.write(f'vt {ix / nx * 260:.6f} {iy / ny * 130:.6f}\n')
        stream.write('s 1\n')
        for iy in range(ny):
            for ix in range(nx):
                a = iy * (nx + 1) + ix + 1
                b, c, d = a + 1, a + nx + 1, a + nx + 2
                stream.write(f'f {a}/{a} {c}/{c} {b}/{b}\n')
                stream.write(f'f {b}/{b} {c}/{c} {d}/{d}\n')
    task = unreal.AssetImportTask()
    task.filename = str(output)
    task.destination_path = '/Game/ArabianRunner/Environment'
    task.destination_name = 'SM_DesertTerrain'
    task.automated = True
    task.save = True
    task.replace_existing = False
    task.factory = unreal.FbxFactory()
    options = unreal.FbxImportUI()
    options.import_mesh = True
    options.import_as_skeletal = False
    options.import_materials = False
    options.import_textures = False
    options.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
    options.static_mesh_import_data.combine_meshes = True
    options.static_mesh_import_data.auto_generate_collision = False
    task.options = options
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    terrain = unreal.load_asset(asset_path)
    if not terrain:
        raise RuntimeError('The terrain OBJ did not import. See Unreal import logs.')
    try:
        setup = terrain.get_editor_property('body_setup')
        setup.set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    except Exception as error:
        unreal.log_warning('Terrain collision still needs review: ' + str(error))
    unreal.EditorAssetLibrary.save_loaded_asset(terrain)
    return terrain

def create_sand_material():
    if REQUEST.get('use_scanned_ground'):
        ground = unreal.load_asset('/Game/Scene_QuarrySlate/Assets/Custom/Qua_Sla_Ground_01/SM_Qua_Sla_Ground_01')
        if ground and ground.get_material(0):
            return ground.get_material(0)
    path = '/Game/ArabianRunner/Environment/M_DesertSand'
    existing = unreal.load_asset(path)
    if existing:
        return existing
    material = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        'M_DesertSand', '/Game/ArabianRunner/Environment', unreal.Material, unreal.MaterialFactoryNew())
    lib = unreal.MaterialEditingLibrary
    color = lib.create_material_expression(material, unreal.MaterialExpressionConstant3Vector, -400, -100)
    color.set_editor_property('constant', unreal.LinearColor(.50, .34, .18, 1))
    rough = lib.create_material_expression(material, unreal.MaterialExpressionConstant, -400, 120)
    rough.set_editor_property('r', .94)
    lib.connect_material_property(color, '', unreal.MaterialProperty.MP_BASE_COLOR)
    lib.connect_material_property(rough, '', unreal.MaterialProperty.MP_ROUGHNESS)
    source = unreal.load_asset('/Game/Scene_QuarrySlate/Assets/MS/Surfaces/Qua_Sla_Ground_Gravel_Rocky_02/MI_Qua_Sla_Ground_Gravel_Rocky_02')
    if source:
        textures = [(str(name), lib.get_material_instance_texture_parameter_value(source, name))
                    for name in lib.get_texture_parameter_names(source)]
        albedo = next((tex for name, tex in textures if tex and any(word in name.lower() for word in ('albedo', 'diffuse', 'basecolor', 'base color'))), None)
        normal = next((tex for name, tex in textures if tex and 'normal' in name.lower()), None)
        if albedo:
            sample = lib.create_material_expression(material, unreal.MaterialExpressionTextureSample, -950, -100)
            sample.texture = albedo
            blend = lib.create_material_expression(material, unreal.MaterialExpressionLinearInterpolate, -150, -100)
            blend.const_alpha = .72
            lib.connect_material_expressions(sample, 'RGB', blend, 'A')
            lib.connect_material_expressions(color, '', blend, 'B')
            lib.connect_material_property(blend, '', unreal.MaterialProperty.MP_BASE_COLOR)
        if normal:
            sample_n = lib.create_material_expression(material, unreal.MaterialExpressionTextureSample, -700, 300)
            sample_n.texture = normal
            sample_n.sampler_type = unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL
            lib.connect_material_property(sample_n, 'RGB', unreal.MaterialProperty.MP_NORMAL)
    lib.layout_material_expressions(material)
    lib.recompile_material(material)
    unreal.EditorAssetLibrary.save_loaded_asset(material)
    return material

def build():
    status = {'stage': 'copying_assets', 'playable_runner': False, 'production_character_ready': False}
    progress = RESULTS / 'progress.json'
    def record(stage):
        status['stage'] = stage
        progress.write_text(json.dumps(status, indent=2), encoding='utf-8')
    record('copying_assets')
    status['asset_copy'] = copy_local_packages()
    record('importing_smooth_terrain')
    terrain = create_terrain()
    sand = create_sand_material()
    terrain.set_material(0, sand)
    unreal.EditorAssetLibrary.save_loaded_asset(terrain)
    record('creating_level')
    level_path = '/Game/ArabianRunner/Maps/DesertStart'
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    if unreal.EditorAssetLibrary.does_asset_exist(level_path):
        if REQUEST.get('finalize'):
            unreal.EditorLevelLibrary.set_level_viewport_camera_info(unreal.Vector(-1300, -450, 500), unreal.Rotator(pitch=-7, yaw=3))
            levels.save_current_level()
            return {'stage': 'saved', 'level': level_path, 'actors': len(actors.get_all_level_actors())}
        levels.load_level(level_path)
        status['existing_level_preserved'] = True
        if len(actors.get_all_level_actors()) > 20:
            record('existing_level_loaded')
            return status
    for previous in actors.get_all_level_actors():
        if previous.get_actor_label() in ['Desert dunes — smooth terrain', 'Desert atmosphere', 'Late afternoon sun', 'Sky ambient light', 'Desert haze', 'Desert exposure and lens']:
            actors.destroy_actor(previous)
    dirty = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
    if dirty:
        import datetime
        backup = '/Game/ArabianRunner/Maps/BeforeStarterBuild_' + datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
        if not unreal.EditorLoadingAndSavingUtils.save_map(world, backup):
            raise RuntimeError('Could not preserve the unsaved level before creating the starter.')
        status['previous_level_backup'] = backup
    if not unreal.EditorAssetLibrary.does_asset_exist(level_path) and not levels.new_level(level_path):
        raise RuntimeError('Could not create the native starter level.')
    def spawn(cls, label, location, rotation=None):
        actor = actors.spawn_actor_from_class(cls, unreal.Vector(*location), rotation or unreal.Rotator())
        actor.set_actor_label(label)
        return actor
    ground = spawn(unreal.StaticMeshActor, 'Desert dunes — smooth terrain', (0, 0, 0))
    ground.static_mesh_component.set_static_mesh(terrain)
    if REQUEST.get('use_scanned_ground'):
        bounds = terrain.get_bounds()
        scale = unreal.Vector(120000 / max(1, 2 * bounds.box_extent.x), 80000 / max(1, 2 * bounds.box_extent.y), .15)
        ground.set_actor_scale3d(scale)
        ground.set_actor_location(unreal.Vector(50000 - bounds.origin.x * scale.x, -bounds.origin.y * scale.y, -(bounds.origin.z - bounds.box_extent.z) * .15 - 25), False, False)
    sky = spawn(unreal.SkyAtmosphere, 'Desert atmosphere', (0, 0, 0))
    sun = spawn(unreal.DirectionalLight, 'Late afternoon sun', (0, 0, 10000), unreal.Rotator(pitch=-22, yaw=-35))
    light = sun.light_component
    light.set_editor_property('mobility', unreal.ComponentMobility.MOVABLE)
    light.set_intensity(55000.0)
    light.set_light_color(unreal.LinearColor(1, .84, .65, 1))
    light.set_editor_property('atmosphere_sun_light', True)
    sky_light = spawn(unreal.SkyLight, 'Sky ambient light', (0, 0, 5000))
    sky_light.light_component.set_editor_property('mobility', unreal.ComponentMobility.MOVABLE)
    sky_light.light_component.set_editor_property('real_time_capture', True)
    fog = spawn(unreal.ExponentialHeightFog, 'Desert haze', (0, 0, 100))
    fog_component = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
    fog_component.set_editor_property('fog_density', .009)
    fog_component.set_editor_property('fog_height_falloff', .14)
    # Height fog remains enabled; optional volumetric property differs by engine version.
    post = spawn(unreal.PostProcessVolume, 'Desert exposure and lens', (0, 0, 0))
    post.set_editor_property('unbound', True)
    settings = post.get_editor_property('settings')
    for key, value in {'override_auto_exposure_min_brightness': True, 'auto_exposure_min_brightness': 11.5,
                       'override_auto_exposure_max_brightness': True, 'auto_exposure_max_brightness': 15.0,
                       'override_bloom_intensity': True, 'bloom_intensity': .25}.items():
        settings.set_editor_property(key, value)
    post.set_editor_property('settings', settings)
    meshes = [unreal.load_asset(package) for package in status['asset_copy']['mesh_packages']]
    meshes = [mesh for mesh in meshes if mesh and mesh != terrain]
    if len(meshes) < 3:
        raise RuntimeError('The scanned rock assets did not load correctly; no primitive replacements were generated.')
    record('placing_scanned_geology')
    rng = random.Random(5232)
    for index in range(110):
        if index < 32:
            x = (index // 2) * 4600.0 + rng.uniform(-1000, 1000)
            y = (-1 if index % 2 else 1) * rng.uniform(2200, 7000)
            target_size = rng.uniform(1000, 2400)
            mesh = meshes[index % min(3, len(meshes))]
        else:
            x = rng.uniform(-2000, 85000)
            y = (-1 if index % 2 else 1) * rng.uniform(600, 4500)
            target_size = rng.uniform(65, 420)
            mesh = meshes[3 + index % max(1, len(meshes) - 3)]
        bounds = mesh.get_bounds()
        extent = bounds.box_extent
        scale = target_size / max(1, 2 * max(extent.x, extent.y, extent.z))
        base_z = bounds.origin.z - extent.z
        z = terrain_height(x, y) - base_z * scale - target_size * .09
        rock = spawn(unreal.StaticMeshActor, 'Scanned rock %03d' % index, (x, y, z),
                     unreal.Rotator(pitch=rng.uniform(-8, 8), yaw=rng.uniform(-180, 180)))
        rock.static_mesh_component.set_static_mesh(mesh)
        rock.set_actor_scale3d(unreal.Vector(scale, scale, scale))
    spawn(unreal.PlayerStart, 'Runner spawn — character not assembled yet', (0, 0, 200))
    camera_rotation = unreal.Rotator(pitch=-7.0, yaw=3.0)
    camera = spawn(unreal.CameraActor, 'Desert route preview camera', (-1300, -450, 500), camera_rotation)
    unreal.EditorLevelLibrary.set_level_viewport_camera_info(camera.get_actor_location(), camera_rotation)
    # Default viewport FOV retained.
    record('saving_level')
    if not levels.save_current_level():
        raise RuntimeError('The starter level did not save.')
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    status.update({'level': level_path, 'actors': len(actors.get_all_level_actors()), 'rock_instances': 110,
                   'terrain_asset': terrain.get_path_name(), 'stage': 'saved'})
    progress.write_text(json.dumps(status, indent=2), encoding='utf-8')
    return status

if REQUEST.get('scene_action') == 'inspect':
    AR_RESULT = inspect()
elif REQUEST.get('scene_action') == 'build':
    AR_RESULT = build()
elif REQUEST.get('scene_action') == 'tune':
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for actor in actors.get_all_level_actors():
        if isinstance(actor, unreal.DirectionalLight):
            actor.light_component.set_intensity(10.0)
        if isinstance(actor, unreal.PostProcessVolume):
            settings = actor.get_editor_property('settings')
            settings.set_editor_property('auto_exposure_min_brightness', 1.0)
            settings.set_editor_property('auto_exposure_max_brightness', 1.0)
            actor.set_editor_property('settings', settings)
    unreal.EditorLevelLibrary.set_level_viewport_camera_info(unreal.Vector(-1300, -450, 500), unreal.Rotator(pitch=-7, yaw=3))
    AR_RESULT = {'saved': unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()}
elif REQUEST.get('scene_action') == 'screenshot':
    target = ROOT / 'Saved' / 'Screenshots' / 'DesertStart.png'
    target.parent.mkdir(parents=True, exist_ok=True)
    unreal.AutomationLibrary.take_high_res_screenshot(1440, 900, str(target))
    AR_RESULT = {'screenshot_requested': str(target)}
else:
    raise RuntimeError('No build action selected yet.')

(RESULTS / 'report.json').write_text(json.dumps(AR_RESULT, indent=2), encoding='utf-8')
