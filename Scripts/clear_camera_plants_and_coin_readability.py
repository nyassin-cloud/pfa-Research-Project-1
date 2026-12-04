import unreal,math,pathlib,json
sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);report={'moved_plants':0,'plant_count':0,'remaining_intrusions':0};moved=[]
def terrain(x,y):
 w=1-math.exp(-max(0,abs(y)-550)**2/6500000)
 return w*(310+180*math.sin(x/4100+y/3200)+150*math.sin(y/2000-x/6300)+90*math.cos(x/1800+y/2600))+3*math.sin(x/250)*math.exp(-abs(y)/700)
def bounds(m,t):
 b=m.get_bounds();o=b.origin;e=b.box_extent
 pts=[unreal.MathLibrary.transform_location(t,unreal.Vector(o.x+dx*e.x,o.y+dy*e.y,o.z+dz*e.z)) for dx in [-1,1] for dy in [-1,1] for dz in [-1,1]]
 return min(p.y for p in pts),max(p.y for p in pts),min(p.z for p in pts),max(p.z for p in pts)
for a in sub.get_all_level_actors():
 for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
  m=c.get_editor_property('static_mesh')
  if not m or not any(k in m.get_path_name().lower() for k in ['foliage','shrub','palm','tree','bush','fern','grass','vine','fung','mushroom']):continue
  report['plant_count']+=c.get_instance_count()
  for i in range(c.get_instance_count()):
   t=c.get_instance_transform(i,True);lo,hi,z0,z1=bounds(m,t)
   if lo<600 and hi>-600 and z0<550 and z1>25:
    p=t.translation;old=unreal.Vector(p.x,p.y,p.z);dy=600-lo if p.y>=0 else -600-hi;p.y+=dy;p.z+=terrain(p.x,p.y)-terrain(old.x,old.y);t.translation=p;c.update_instance_transform(i,t,True,True,True);moved.append({'actor':a.get_actor_label(),'index':i,'before':str(old),'after':str(p)});report['moved_plants']+=1
   lo,hi,z0,z1=bounds(m,c.get_instance_transform(i,True))
   if lo<599 and hi>-599 and z0<550 and z1>25:report['remaining_intrusions']+=1
# Brighter ambient fill leaves directional shadows and avoids bleaching sunny sand.
for a in sub.get_all_level_actors():
 if isinstance(a,unreal.SkyLight):a.get_component_by_class(unreal.SkyLightComponent).set_editor_property('intensity',1.3)
lib=unreal.MaterialEditingLibrary;m=unreal.load_asset('/Game/ArabianRunner/Materials/M_RelicGold');lib.delete_all_material_expressions(m)
def color(v,x,y):
 n=lib.create_material_expression(m,unreal.MaterialExpressionConstant3Vector,x,y);n.set_editor_property('constant',unreal.LinearColor(*v));return n
core=color((1,.57,.035),-500,0);edge=color((.11,.035,.004),-500,180);f=lib.create_material_expression(m,unreal.MaterialExpressionFresnel,-500,350);f.set_editor_property('exponent',3);f.set_editor_property('base_reflect_fraction',.02);lerp=lib.create_material_expression(m,unreal.MaterialExpressionLinearInterpolate,-100,0)
for n,pin in [(core,'A'),(edge,'B'),(f,'Alpha')]:lib.connect_material_expressions(n,'',lerp,pin)
lib.connect_material_property(lerp,'',unreal.MaterialProperty.MP_BASE_COLOR);lib.connect_material_property(lerp,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
for prop,value in [(unreal.MaterialProperty.MP_METALLIC,.3),(unreal.MaterialProperty.MP_ROUGHNESS,.35)]:
 n=lib.create_material_expression(m,unreal.MaterialExpressionConstant,-100,int(200+value*100));n.set_editor_property('r',value);lib.connect_material_property(n,'',prop)
lib.recompile_material(m);unreal.EditorAssetLibrary.save_loaded_asset(m,only_if_is_dirty=False)
sound=unreal.load_asset('/Game/ArabianRunner/Audio/SandFootstep')
if sound:sound.set_editor_property('volume',0);unreal.EditorAssetLibrary.save_loaded_asset(sound,only_if_is_dirty=False)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level();report['moved_instances']=moved;(pathlib.Path(unreal.Paths.project_saved_dir())/'CameraPlantClearance.json').write_text(json.dumps(report,indent=2));AR_RESULT={k:v for k,v in report.items() if k!='moved_instances'}
