"""Local 0.13.4 installation. Only publish the worlds after the matching mod is installed."""
from pathlib import Path
import os,sys,json,zipfile,tempfile,subprocess,hashlib,ctypes
root=Path(__file__).resolve().parent.parent
os.chdir(root)
v=Path(r'D:\edge downloads\PCL 正式版 2.10.3\.minecraft\versions\1.21.11-Fabric 0.20.1')
jar='WitchIsland-Fabric-1.21.11.jar'
mod=(root/'dist'/jar).read_bytes()
assert (v/'saves').is_dir()
packs=list(Path('dist/本地复核版').glob('*0.13.4-*.zip'))
assert len(packs)==3
with tempfile.TemporaryDirectory(dir=v) as tmp:
 for f in packs:
  with zipfile.ZipFile(f) as z:
   assert z.testzip() is None
   if 'source' in f.name:
    assert {'fabric/Replay.java','dev/replay.py'}<=set(z.namelist())
    continue
   assert z.read('mods/'+jar)==mod
   keys=[k for k in z.namelist() if k.startswith('saves/')]
   assert all('..' not in Path(k).parts and 'playerdata/' not in k for k in keys)
   z.extractall(tmp,keys)
 worlds=list((Path(tmp)/'saves').iterdir())
 assert {w.name for w in worlds}=={'魔女岛 · 任务大厅 0.13.4','魔女岛 · 单人任务测试 0.13.4'}
 for w in worlds:
  assert not (v/'saves'/w.name).exists()
  assert (w/'wi-start.nbt').read_bytes()==Path('dev/魔女岛 · 任务大厅 0.13.4/wi-start.nbt').read_bytes()
  with zipfile.ZipFile(w/'datapacks/WitchIsland-1.21.11.zip') as z:
   assert z.testzip() is None
   fn=lambda k:z.read('data/wi/function/'+k+'.mcfunction').decode()
   assert 'replay/confirm' in fn('warden/input')
   assert '重开本局' in z.read('data/wi/dialog/warden_again.json').decode()
   assert '重开本局' not in z.read('data/wi/dialog/warden.json').decode()
   assert ('wi.rehearsal' in fn('aj/accept'))==('单人' in w.name)
   pages=json.JSONDecoder().raw_decode(fn('staff/book12').split('written_book_content=')[1])[0]['pages']
   assert '重开' in pages[8]['extra'][0]['text']
   for page in pages:
    lines=''.join(p['text'] for p in page['extra']).splitlines()
    assert len(lines)<=14 and all(sum(6 if c.isascii() else 9 for c in line)<=114 for line in lines),lines
  print('Verified',w.name,flush=True)
 if '--check' in sys.argv:sys.exit(0)
 if '--wait' in sys.argv:
  pid=int(sys.argv[sys.argv.index('--wait')+1])
  kernel=ctypes.WinDLL('kernel32',use_last_error=True)
  kernel.OpenProcess.restype=ctypes.c_void_p
  handle=kernel.OpenProcess(0x100000,False,pid)
  if handle:
   print('Waiting for Minecraft',pid,flush=True)
   try:
    if kernel.WaitForSingleObject(ctypes.c_void_p(handle),0xffffffff)!=0:raise RuntimeError('wait failed')
   finally:kernel.CloseHandle(ctypes.c_void_p(handle))
 assert mod==(root/'dist'/jar).read_bytes()
 assert all(not (v/'saves'/w.name).exists() for w in worlds)
 subprocess.run([sys.executable,'-X','utf8','dev/install07.py'],check=True)
 assert (v/'mods'/jar).read_bytes()==mod
 for w in worlds:
  w.rename(v/'saves'/w.name)
  print('Installed',w.name,flush=True)

