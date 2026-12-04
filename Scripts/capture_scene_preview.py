import unreal,pathlib
root=pathlib.Path(unreal.Paths.project_dir());folder=root/'Saved'/'Screenshots';folder.mkdir(parents=True,exist_ok=True)
unreal.AutomationLibrary.take_high_res_screenshot(1600,900,str(folder/'ArabianScene-Nov22.png'))
AR_RESULT={'screenshot_requested':str(folder/'ArabianScene-Nov22.png')}