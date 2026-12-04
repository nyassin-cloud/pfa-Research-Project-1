import unreal,pathlib
src=pathlib.Path('F:/Unreal/desert/Content')
AR_RESULT={'folders':[p.name for p in src.iterdir() if p.is_dir()],'new_assets':[str(p.relative_to(src)) for p in src.rglob('*.uasset') if any(w in p.as_posix().lower() for w in ['arabian','mout','impostertree']) and p.name.startswith(('BP_','SM_','S_'))][:220]}