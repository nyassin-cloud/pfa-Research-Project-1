import tarfile,pathlib,json,shutil
src=next(pathlib.Path('E:/ArabianRunner/SourceAssets/FabCache/Monster-6fc1668f').rglob('*.unitypackage'));out=pathlib.Path('E:/ArabianRunner/SourceAssets/MonsterTextures');out.mkdir(exist_ok=True);rows=[]
with tarfile.open(src,'r:gz') as tar:
 members={m.name:m for m in tar.getmembers()}
 for m in members.values():
  if not m.name.endswith('/pathname'):continue
  assetpath=tar.extractfile(m).read().decode('utf8').strip();key=m.name.rsplit('/',1)[0]+'/asset';extension=pathlib.PurePosixPath(assetpath).suffix.lower()
  if extension not in ['.png','.tga','.jpg','.jpeg','.mat','.fbx','.anim']:continue
  if key not in members:continue
  name=pathlib.PurePosixPath(assetpath).name;dest=out/name
  with tar.extractfile(members[key]) as r,open(dest,'wb') as w:shutil.copyfileobj(r,w)
  rows.append({'original':assetpath,'file':str(dest),'bytes':dest.stat().st_size})
(out/'ExtractedAssets.json').write_text(json.dumps(rows,indent=2));print(json.dumps(rows),flush=True)
