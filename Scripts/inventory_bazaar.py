import pathlib
root=pathlib.Path('F:/Unreal/desert/Content/Scene_Bazaar_Vol1')
AR_RESULT={'meshes':[str(p.relative_to(root)) for p in root.rglob('SM_*.uasset')][:220],'maps':[str(p.relative_to(root)) for p in root.rglob('*.umap')]}