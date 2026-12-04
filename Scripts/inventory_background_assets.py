import pathlib,unreal,json
result={}
for s in ['F:/Unreal/desert/Content','E:/myMCP_58/Content']:
 root=pathlib.Path(s)
 if root.exists():
  result[s]={'folders':[p.name for p in root.iterdir() if p.is_dir()],'candidates':[str(p.relative_to(root)) for p in root.rglob('*.uasset') if any(w in p.name.lower() for w in ['camel','bird','deer','animal','horse','palm','tree','fern','building','house','temple','ruin','wall','tower'])][:350]}
AR_RESULT=result