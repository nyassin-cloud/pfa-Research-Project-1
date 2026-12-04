import unreal,pathlib,json
r={'retarget':str(unreal.IKRetargetBatchOperation.duplicate_and_retarget.__doc__),'processor':str(unreal.IKRetargeterController.get_controller.__doc__)}
(pathlib.Path(unreal.Paths.project_dir())/'Saved'/'RetargetAPI.json').write_text(json.dumps(r,indent=2))
AR_RESULT=r
