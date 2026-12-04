import unreal,pathlib,json
result={}
for path in ['/Game/ArabianRunner/Characters','/Game/ArabianRunner/Animations']:
 result[path]=unreal.EditorAssetLibrary.save_directory(path,only_if_is_dirty=False,recursive=True)
root=pathlib.Path(unreal.Paths.project_dir());(root/'Saved'/'CharacterSave.json').write_text(json.dumps(result,indent=2));AR_RESULT=result
