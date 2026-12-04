import unreal,pathlib
root=pathlib.Path(unreal.Paths.project_dir())
source=(root/'Scripts'/'build_desert_scene.py').read_text()
ns={};exec(source.split("surface='/Game/")[0],ns)
surface='/Game/Scene_QuarrySlate/Assets/MS/Surfaces/Qua_Sla_Ground_Gravel_Rocky_02/'
mat=ns['material']('M_WeatheredBone',(.49,.425,.32),unreal.load_asset(surface+'T_Qua_Sla_Ground_Gravel_Rocky_02_D'),unreal.load_asset(surface+'T_Qua_Sla_Ground_Gravel_Rocky_02_N'))
count=0
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
 if a.get_actor_label().startswith('Ancient titan remains'):
  c=a.get_component_by_class(unreal.InstancedStaticMeshComponent)
  if c:
   for slot in range(c.get_num_materials()):c.set_material(slot,mat)
   count+=c.get_instance_count()
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
AR_RESULT={'weathered_bone_instances':count,'saved':True}