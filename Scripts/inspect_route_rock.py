import unreal,json,pathlib
sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
rows=[]
for a in sub.get_all_level_actors():
 if a.get_name()=='BP_DenseInstances_C_706':
  for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
   m=c.get_editor_property('static_mesh');b=m.get_bounds()
   rows.append({'label':a.get_actor_label(),'mesh':m.get_path_name(),'bounds':str(b),'count':c.get_instance_count(),'instances':[str(c.get_instance_transform(i,True)) for i in range(min(c.get_instance_count(),15))]})
AR_RESULT=rows
