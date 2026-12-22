# Resolve cross-function references and write a deterministic zip.
refs=set()
for name,data in files.items():
    if name.endswith('.mcfunction'):
        refs.update(re.findall(r'\bfunction wi:([a-z_0-9/]+)',data))
missing=refs-{n[17:-11] for n in files if n.endswith('.mcfunction')}
if missing: raise ValueError(sorted(missing))
# A dialog with after_action "none" keeps its screen; its exit button must have a real action.
for name,data in files.items():
    if name.startswith('data/wi/dialog/') and name.endswith('.json'):
        d=json.loads(data)
        ex=d.get('exit_action')
        if d.get('after_action')=='none' and ex is not None and 'action' not in ex:
            raise ValueError('dead dialog exit button '+name)
out=Path('dist');out.mkdir(exist_ok=True)
with zipfile.ZipFile(out/'WitchIsland-1.21.11.zip','w') as z:
    for p,v in sorted(files.items()):
        z.writestr(zipfile.ZipInfo(p),v.encode('utf-8'),compress_type=zipfile.ZIP_DEFLATED)
import icons
icons.build()
print(len(files),'resources')
