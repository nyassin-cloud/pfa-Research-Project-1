import unreal, pathlib, json
result={'geometry':{},'source_assets':{}}
for name in ['DynamicMesh','GeometryScript_MeshEdits','GeometryScript_AssetUtils','GeometryScript_NewAssetUtils','GeometryScriptSimpleMeshBuffers','GeometryScriptCreateNewStaticMeshAssetOptions']:
    cls=getattr(unreal,name,None)
    result['geometry'][name] = {m:str(getattr(cls,m).__doc__)[:1800] for m in dir(cls) if any(w in m for w in ['append_buffers','create_new_static','compute_normals'])} if cls else None
for folder in ['F:/Unreal/desert/Content','E:/myMCP_58/Content']:
    content=pathlib.Path(folder)
    result['source_assets'][folder]={'folders':[p.name for p in content.iterdir() if p.is_dir()] if content.is_dir() else []}
    plants=content/'Megaplant_Library'
    if plants.is_dir():
        result['source_assets'][folder]['plants']=[p.name for p in plants.iterdir() if p.is_dir()]
path=pathlib.Path(unreal.Paths.project_dir())/'Saved'/'SceneTools.json'
path.write_text(json.dumps(result,indent=2))
AR_RESULT={'report':str(path)}
