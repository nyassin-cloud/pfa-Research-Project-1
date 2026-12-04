import unreal,pathlib,runpy,json
root=pathlib.Path(unreal.Paths.project_dir())
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/ArabianRunner/Maps/ArabianDesert')
ns=runpy.run_path(str(root/'Scripts'/'finish_arabian_masonry.py'))
(root/'Saved'/'EditorJobs'/'069-masonry-finish.result.json').write_text(json.dumps({'ok':True,'data':ns.get('AR_RESULT',{})},indent=2))