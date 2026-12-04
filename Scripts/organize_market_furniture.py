import unreal,math,json,pathlib,random
sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);rng=random.Random(5232);report={'furniture_instances':0,'supported_lamps':0,'stations':14,'plants_changed':0,'sizes_cm':{}}
def h(x,y):
 w=1-math.exp(-max(0,abs(y)-550)**2/6500000)
 return w*(310+180*math.sin(x/4100+y/3200)+150*math.sin(y/2000-x/6300)+90*math.cos(x/1800+y/2600))+3*math.sin(x/250)*math.exp(-abs(y)/700)
standing=unreal.load_asset('/Game/MOUT_Arabian/Meshes/Props/HangingLamps/SM_HangingLamp_Standing_01a')
index=0
for a in sub.get_all_level_actors():
 if 'AR_NaturalArabian' not in [str(t) for t in a.tags]:continue
 c=a.get_component_by_class(unreal.InstancedStaticMeshComponent)
 if not c:continue
 m=c.get_editor_property('static_mesh')
 if not m:continue
 name=m.get_name()
 if not any(w in name for w in ['Bench','CeramicPot','MarketStall','Hanging','PlantPots']):continue
 if ('Hanging' in name) and standing:c.set_static_mesh(standing);m=standing;report['supported_lamps']+=c.get_instance_count()
 b=m.get_bounds();horizontal=max(b.box_extent.x,b.box_extent.y)*2
 if 'Bench' in name:size=210;scale=size/max(1,horizontal);ox=-310;oy=170+(index%2)*260
 elif 'Market' in name:size=460;scale=size/max(1,horizontal);ox=260;oy=320
 elif 'Hanging' in name:size=240;scale=size/max(1,b.box_extent.z*2);ox= -500+(index%4)*300;oy=650+(index%3)*110
 else:
  size=75 if 'Ceramic' in name else 110;scale=size/max(1,b.box_extent.z*2)
  ox=-100+(index%3)*130;oy=40+(index%4)*150
 report['sizes_cm'][name]=size
 for i in range(c.get_instance_count()):
  side=1 if i%2==0 else -1;cx=1800+i*2700;cy=side*1050
  x=cx+ox+rng.uniform(-25,25);y=cy+side*oy
  s=scale*rng.uniform(.94,1.06)
  t=unreal.Transform(location=unreal.Vector(x,y,0),rotation=unreal.Rotator(yaw=90 if side>0 else -90),scale=unreal.Vector(s,s,s))
  pts=[unreal.MathLibrary.transform_location(t,unreal.Vector(b.origin.x+dx*b.box_extent.x,b.origin.y+dy*b.box_extent.y,b.origin.z-b.box_extent.z)) for dx in [-1,1] for dy in [-1,1]]
  z=min(h(p.x,p.y) for p in pts)-min(p.z for p in pts)-3
  t.translation=unreal.Vector(x,y,z)
  c.update_instance_transform(i,t,world_space=True,mark_render_state_dirty=i==c.get_instance_count()-1,teleport=True);report['furniture_instances']+=1
 a.set_folder_path('Arabian World/Market Courtyards');index+=1
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
unreal.EditorLevelLibrary.editor_invalidate_viewports()
(pathlib.Path(unreal.Paths.project_dir())/'Saved'/'FurnitureOrganization.json').write_text(json.dumps(report,indent=2));AR_RESULT=report
