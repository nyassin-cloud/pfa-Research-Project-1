"""Author a saved Unreal scene with smooth terrain and scanned geology."""
import unreal, math, random, pathlib, json

ROOT=pathlib.Path(unreal.Paths.project_dir())
OUT='/Game/ArabianRunner/Environment'
unreal.EditorAssetLibrary.make_directory(OUT)
RNG=random.Random(5232)
LIB=unreal.MaterialEditingLibrary
status={'stage':'creating_materials'}
def progress(stage):
    status['stage']=stage
    (ROOT/'Saved'/'DesertSceneBuild.json').write_text(json.dumps(status,indent=2))

def material(name, color, texture=None, normal=None):
    path='/Game/ArabianRunner/Materials/'+name
    asset=unreal.load_asset(path)
    if asset:
        LIB.delete_all_material_expressions(asset)
    if not asset:
        asset=unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,'/Game/ArabianRunner/Materials',unreal.Material,unreal.MaterialFactoryNew())
    asset.set_editor_property('two_sided',True)
    c=LIB.create_material_expression(asset,unreal.MaterialExpressionConstant3Vector,-300,0)
    c.set_editor_property('constant',unreal.LinearColor(*color,1))
    if texture:
        tex=LIB.create_material_expression(asset,unreal.MaterialExpressionTextureSample,-650,100)
        tex.set_editor_property('texture',texture)
        tex.set_editor_property('sampler_type',unreal.MaterialSamplerType.SAMPLERTYPE_VIRTUAL_COLOR if texture.get_editor_property('virtual_texture_streaming') else unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
        mix=LIB.create_material_expression(asset,unreal.MaterialExpressionLinearInterpolate,-100,0)
        mix.set_editor_property('const_alpha',.72)
        LIB.connect_material_expressions(tex,'RGB',mix,'A')
        LIB.connect_material_expressions(c,'',mix,'B')
        LIB.connect_material_property(mix,'',unreal.MaterialProperty.MP_BASE_COLOR)
    else:
        LIB.connect_material_property(c,'',unreal.MaterialProperty.MP_BASE_COLOR)
    if normal:
        n=LIB.create_material_expression(asset,unreal.MaterialExpressionTextureSample,-400,300)
        n.set_editor_property('texture',normal)
        n.set_editor_property('sampler_type',unreal.MaterialSamplerType.SAMPLERTYPE_VIRTUAL_NORMAL if normal.get_editor_property('virtual_texture_streaming') else unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        LIB.connect_material_property(n,'RGB',unreal.MaterialProperty.MP_NORMAL)
    rough=LIB.create_material_expression(asset,unreal.MaterialExpressionConstant,-100,400)
    rough.set_editor_property('r',.88)
    LIB.connect_material_property(rough,'',unreal.MaterialProperty.MP_ROUGHNESS)
    LIB.recompile_material(asset)
    unreal.EditorAssetLibrary.save_loaded_asset(asset)
    return asset

surface='/Game/Scene_QuarrySlate/Assets/MS/Surfaces/Qua_Sla_Ground_Gravel_Rocky_02/'
diffuse=unreal.load_asset(surface+'T_Qua_Sla_Ground_Gravel_Rocky_02_D')
normal=unreal.load_asset(surface+'T_Qua_Sla_Ground_Gravel_Rocky_02_N')
sand=material('M_DuneSand',(.60,.40,.20),diffuse,normal)
stone=material('M_WeatheredSandstone',(.43,.29,.17),diffuse,normal)
clay=material('M_AgedTerracotta',(.32,.115,.052),diffuse,normal)

def mesh(name, vertices, triangles, uvs):
    path=OUT+'/'+name
    existing=unreal.load_asset(path)
    if existing: return existing
    dynamic=unreal.DynamicMesh()
    buffers=unreal.GeometryScriptSimpleMeshBuffers()
    buffers.vertices=[unreal.Vector(*v) for v in vertices]
    buffers.triangles=[unreal.IntVector(*t) for t in triangles]
    buffers.uv0=[unreal.Vector2D(*uv) for uv in uvs]
    dynamic.append_buffers_to_mesh(buffers)
    options=unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    options.enable_recompute_normals=True
    options.enable_recompute_tangents=True
    options.enable_collision=True
    result=unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dynamic,path,options)
    asset=result[0] if isinstance(result,tuple) else result
    if not asset: raise RuntimeError('Could not create '+path)
    unreal.EditorAssetLibrary.save_loaded_asset(asset)
    return asset

def height(x,y):
    weight=1-math.exp(-max(0,abs(y)-550)**2/6500000)
    dune=(310+180*math.sin(x/4100+y/3200)+150*math.sin(y/2000-x/6300)+90*math.cos(x/1800+y/2600))
    return weight*dune+3*math.sin(x/250)*math.exp(-abs(y)/700)

progress('sculpting_dunes')
vertices=[]; triangles=[]; uv=[]
nx=193; ny=129
for j in range(ny):
    y=-28000+j*56000/(ny-1)
    for i in range(nx):
        x=-9000+i*64000/(nx-1)
        vertices.append((x,y,height(x,y)))
        uv.append((x/280,y/280))
for j in range(ny-1):
    for i in range(nx-1):
        a=j*nx+i; b=a+1; c=a+nx; d=c+1
        triangles.extend([(a,b,d),(a,d,c)])
terrain=mesh('SM_SculptedDesert',vertices,triangles,uv)
terrain.set_material(0,sand)
unreal.EditorAssetLibrary.save_loaded_asset(terrain)

progress('building_weathered_architecture')
# Build softly bevelled masonry into one mesh with real openings, no primitive cubes.
v=[]; t=[]; u=[]
def face(points):
    start=len(v)
    v.extend(points)
    for point in points:
        u.append(((point[0]+point[1])/180,point[2]/180))
    for i in range(1,len(points)-1): t.append((start,start+i,start+i+1))
def stone_piece(polygon, depth, offset=(0,0,0), bevel=7):
    cy=sum(p[0] for p in polygon)/len(polygon)
    cz=sum(p[1] for p in polygon)/len(polygon)
    inner=[]
    for y,z in polygon:
        dy=y-cy; dz=z-cz
        length=max(1,math.hypot(dy,dz))
        f=max(.8,1-bevel/length)
        inner.append((cy+dy*f,cz+dz*f))
    rings=[]
    for x,poly in [(-depth/2,inner),(-depth/2+bevel,polygon),(depth/2-bevel,polygon),(depth/2,inner)]:
        rings.append([(x+offset[0],y+offset[1],z+offset[2]) for y,z in poly])
    face(list(reversed(rings[0])))
    face(rings[-1])
    for k in range(3):
        for i in range(len(polygon)):
            j=(i+1)%len(polygon)
            face([rings[k][i],rings[k][j],rings[k+1][j],rings[k+1][i]])

# A broad stone arch carried by irregular, tightly jointed sandstone piers.
radius=650; outer=875; base=650
for i in range(22):
    a=(i/22)*math.pi+.004
    b=((i+1)/22)*math.pi-.004
    polygon=[]
    for r, angles in [(radius,[a,(a+b)/2,b]),(outer,[b,(a+b)/2,a])]:
        polygon.extend([(math.cos(angle)*r,base+math.sin(angle)*r) for angle in angles])
    stone_piece(polygon,320+RNG.uniform(-12,12),bevel=8)
for side in [-1,1]:
    for row in range(5):
        z=row*130
        center=side*765
        stone_piece([(center-115,z+3),(center+115,z+3),(center+115,z+127),(center-115,z+127)],340,bevel=7)
    for row in range(8):
        z=row*160
        center=side*1060
        stone_piece([(center-160,z+3),(center+160,z+3),(center+160,z+157),(center-160,z+157)],390,bevel=8)
    for col in range(3):
        center=side*(930+col*130)
        stone_piece([(center-64,1280),(center+64,1280),(center+64,1395),(center-64,1395)],435,bevel=9)
gate=mesh('SM_WeatheredGateway',v,t,u)
gate.set_material(0,stone)
unreal.EditorAssetLibrary.save_loaded_asset(gate)

# A hollow turned ceramic vessel with a rounded belly, narrow neck and thick lip.
profile=[(4,0),(40,0),(57,15),(73,45),(80,90),(75,125),(55,155),(33,175),(30,195),(36,200),(36,208),(27,211),(23,200),(23,180),(29,171),(50,150),(66,120),(70,90),(62,47),(44,25),(4,22)]
v=[]; t=[]; u=[]
segments=48
for j,(radius,z) in enumerate(profile):
    for i in range(segments):
        a=i*math.tau/segments
        v.append((math.cos(a)*radius,math.sin(a)*radius,z))
        u.append((i/segments,j/(len(profile)-1)))
for j in range(len(profile)-1):
    for i in range(segments):
        a=j*segments+i; b=j*segments+(i+1)%segments
        c=a+segments; d=b+segments
        t.extend([(a,b,d),(a,d,c)])
urn=mesh('SM_WeatheredClayUrn',v,t,u)
urn.set_material(0,clay)
unreal.EditorAssetLibrary.save_loaded_asset(urn)

progress('composing_scene')
levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
map_path='/Game/ArabianRunner/Maps/ArabianDesert'
if unreal.EditorAssetLibrary.does_asset_exist(map_path):
    levels.load_level(map_path)
    for actor in actors.get_all_level_actors():
        if 'AR_DesertScene' in [str(tag) for tag in actor.tags]: actors.destroy_actor(actor)
else:
    if not levels.new_level(map_path): raise RuntimeError('Could not create desert scene map.')

def spawn(cls,label,position,rotation=None):
    actor=actors.spawn_actor_from_class(cls,unreal.Vector(*position),rotation or unreal.Rotator())
    actor.set_actor_label(label)
    actor.tags=['AR_DesertScene']
    return actor
def place(asset,label,pos,scale=(1,1,1),rotation=None,folder='Environment'):
    actor=spawn(unreal.StaticMeshActor,label,pos,rotation)
    actor.static_mesh_component.set_static_mesh(asset)
    actor.set_actor_scale3d(unreal.Vector(*scale))
    actor.set_folder_path(folder)
    return actor
place(terrain,'Wind-sculpted dunes',(0,0,0),folder='Landscape')
place(gate,'Caravanserai gateway',(5200,0,0),folder='Architecture')
place(gate,'Half-buried distant gateway',(19000,500,0),(.76,.76,.76),unreal.Rotator(yaw=-8),'Architecture')

paths=[
 '/Game/Scene_QuarrySlate/Assets/MS/3D/Qua_Sla_Cluster_Ledge_Rock_M_01/SM_Qua_Sla_Cluster_Ledge_Rock_M_01',
 '/Game/Scene_QuarrySlate/Assets/MS/3D/Qua_Sla_Ledge_Rock_L_01/SM_Qua_Sla_Ledge_Rock_L_01',
 '/Game/Scene_QuarrySlate/Assets/MS/3D/Qua_Sla_Rock_M_01/SM_Qua_Sla_Rock_M_01',
 '/Game/Scene_QuarrySlate/Assets/MS/3D/Qua_Sla_Rock_S_02/SM_Qua_Sla_Rock_S_02',
 '/Game/Scene_QuarrySlate/Assets/MS/3D/Qua_Sla_Pile_Rock_S_01/SM_Qua_Sla_Pile_Rock_S_01',
 '/Game/Scene_QuarrySlate/Assets/MS/3D/Qua_Sla_Patch_Gravel_Coarse_01/SM_Qua_Sla_Patch_Gravel_Coarse_01']
rocks=[unreal.load_asset(path) for path in paths]
if not all(rocks): raise RuntimeError('A scanned geology asset is missing.')
for i in range(210):
    side=-1 if i%2 else 1
    if i<42:
        x=-2000+(i//2)*1750+RNG.uniform(-500,500)
        y=side*RNG.uniform(2600,6500)
        size=RNG.uniform(2200,5800)
        asset=rocks[i%2]
    else:
        x=RNG.uniform(-2500,30000)
        y=side*RNG.uniform(650,4300)
        size=RNG.uniform(40,340)
        asset=rocks[2+i%4]
    bounds=asset.get_bounds()
    scale=size/max(1,2*max(bounds.box_extent.x,bounds.box_extent.y,bounds.box_extent.z))
    z=height(x,y)-(bounds.origin.z-bounds.box_extent.z)*scale-size*.09
    place(asset,'Scanned canyon rock %03d'%i,(x,y,z),(scale,scale,scale),unreal.Rotator(pitch=RNG.uniform(-5,5),yaw=RNG.uniform(-180,180)), 'Geology')
for i in range(35):
    x=RNG.choice([1600,5100,8500])+RNG.uniform(-350,350)
    y=RNG.choice([-1,1])*RNG.uniform(900,1500)
    scale=RNG.uniform(.45,1.1)
    fallen=i%6==0
    place(urn,'Abandoned clay vessel %02d'%i,(x,y,height(x,y)+(70*scale if fallen else 0)),(scale,scale,scale),unreal.Rotator(pitch=80 if fallen else RNG.uniform(-5,5),yaw=RNG.uniform(0,360)),'Set Dressing')

spawn(unreal.SkyAtmosphere,'Desert sky',(0,0,0))
sun=spawn(unreal.DirectionalLight,'Golden desert sun',(0,0,8000),unreal.Rotator(pitch=-16,yaw=-32))
sun.light_component.set_editor_property('mobility',unreal.ComponentMobility.MOVABLE)
sun.light_component.set_intensity(10)
sun.light_component.set_light_color(unreal.LinearColor(1,.83,.65,1))
sun.light_component.set_editor_property('atmosphere_sun_light',True)
sky=spawn(unreal.SkyLight,'Desert sky bounce',(0,0,4000))
sky.light_component.set_editor_property('mobility',unreal.ComponentMobility.MOVABLE)
sky.light_component.set_editor_property('real_time_capture',True)
fog=spawn(unreal.ExponentialHeightFog,'Distant sand haze',(0,0,0))
fc=fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
fc.set_editor_property('fog_density',.003)
fc.set_editor_property('fog_height_falloff',.12)
post=spawn(unreal.PostProcessVolume,'Desert film exposure',(0,0,0))
post.set_editor_property('unbound',True)
settings=post.get_editor_property('settings')
for key,value in {'override_auto_exposure_min_brightness':True,'auto_exposure_min_brightness':1.0,'override_auto_exposure_max_brightness':True,'auto_exposure_max_brightness':1.0,'override_bloom_intensity':True,'bloom_intensity':.2,'override_vignette_intensity':True,'vignette_intensity':.24}.items():
    settings.set_editor_property(key,value)
post.set_editor_property('settings',settings)
spawn(unreal.PlayerStart,'Future runner spawn',(500,0,160))
camera_pos=unreal.Vector(-2200,-1600,550)
camera_rot=unreal.Rotator(pitch=-1,yaw=13)
camera=spawn(unreal.CameraActor,'Desert composition camera',(-2200,-1600,550),camera_rot)
unreal.EditorLevelLibrary.set_level_viewport_camera_info(camera_pos,camera_rot)
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
unreal.SystemLibrary.execute_console_command(world,'ShowFlag.Grid 0')
progress('saving_scene')
if not levels.save_current_level(): raise RuntimeError('Desert scene save failed.')
status.update({'stage':'saved','map':map_path,'actors':len(actors.get_all_level_actors()),'gameplay_tested':False})
progress('saved')
AR_RESULT=status
