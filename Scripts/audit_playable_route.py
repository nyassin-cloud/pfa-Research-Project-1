import unreal,json,pathlib
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
rows=[]
for a in actors:
 comps=a.get_components_by_class(unreal.StaticMeshComponent)
 if not comps:continue
 o,e=a.get_actor_bounds(False)
 rows.append({'label':a.get_actor_label(),'class':a.get_class().get_name(),'position':list(a.get_actor_location().to_tuple()),'rotation':str(a.get_actor_rotation()),'scale':list(a.get_actor_scale3d().to_tuple()),'bounds_center':list(o.to_tuple()),'bounds_extent':list(e.to_tuple()),'tags':[str(t) for t in a.tags],'meshes':[str(c.get_editor_property('static_mesh').get_path_name()) for c in comps if c.get_editor_property('static_mesh')],'instances':[c.get_instance_count() for c in comps if isinstance(c,unreal.InstancedStaticMeshComponent)]})
registry=unreal.AssetRegistryHelpers.get_asset_registry()
characters=[str(a.package_name) for a in registry.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Engine','SkeletalMesh'),True)]
report={'actors':rows,'skeletal_meshes':characters}
(pathlib.Path(unreal.Paths.project_dir())/'Saved'/'RouteAudit.json').write_text(json.dumps(report,indent=2))
AR_RESULT={'scene_actors':len(rows),'skeletal_meshes':characters}
