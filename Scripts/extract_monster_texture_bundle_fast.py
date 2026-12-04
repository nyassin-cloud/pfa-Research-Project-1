import tarfile,pathlib,json,shutil
src=next(pathlib.Path('E:/ArabianRunner/SourceAssets/FabCache/Monster-6fc1668f').rglob('*.unitypackage'));out=pathlib.Path('E:/ArabianRunner/SourceAssets/MonsterTextures');names={}
with tarfile.open(src,'r|gz') as tar:
 for m in tar:
  if m.name.endswith('/pathname'):
   p=tar.extractfile(m).read().decode('utf8').strip();name=pathlib.PurePosixPath(p).name
   if ('Skin2' in name or 'SkinAll' in name) and 'Sword' not in name and pathlib.PurePosixPath(name).suffix.lower() in ['.tga','.png','.mat']:names[m.name.rsplit('/',1)[0]+'/asset']=name
print('Selected texture files: '+str(list(names.values())),flush=True);rows=[]
with tarfile.open(src,'r|gz') as tar:
 for m in tar:
  if m.name not in names:continue
  dest=out/names[m.name]
  with tar.extractfile(m) as r,open(dest,'wb') as w:shutil.copyfileobj(r,w,1024*1024)
  rows.append({'file':str(dest),'bytes':dest.stat().st_size});print(dest.name,flush=True)
(out/'ExtractedAssets.json').write_text(json.dumps(rows,indent=2));print('Complete',flush=True)
