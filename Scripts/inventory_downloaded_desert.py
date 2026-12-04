import pathlib,json
root=pathlib.Path('F:/Unreal/desert/Content')
AR_RESULT={'folders':[p.name for p in root.iterdir() if p.is_dir()],'meshes':[str(p.relative_to(root)) for p in root.rglob('*.uasset') if ('Fantasy' in str(p) or 'Desert' in str(p) or 'Bazaar' in str(p)) and (p.name.startswith(('SM_','S_')) or '/Meshes/' in p.as_posix())][:250]}