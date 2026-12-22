import os,time
from pathlib import Path
v=Path(os.environ['WIMC'])/'versions/1.21.11-Fabric 0.20.1'
log=Path('dev/swap-install.log')
jobs=[]
for sub,name in [('mods','WitchIsland-Fabric-1.21.11.jar'),('saves/新的世界/datapacks','WitchIsland-1.21.11.zip')]:
 target=v/sub/name
 old=(Path('dev/before-long-flight')/name).read_bytes()
 data=(Path('dist')/name).read_bytes()
 tmp=target.with_suffix('.wi-next')
 assert target.read_bytes()==old
 tmp.write_bytes(data)
 jobs.append((target,tmp,data,old))
log.write_text('waiting')
for i in range(7200):
 try:
  for target,tmp,data,old in reversed(jobs):
   if target.read_bytes()==data:continue
   if target.read_bytes()!=old or tmp.read_bytes()!=data:raise RuntimeError('Files changed since staging')
   try:tmp.replace(target)
   except PermissionError:continue
   log.write_text('installed '+target.name+' waiting for remaining file')
  if all(t.read_bytes()==d for t,_,d,_ in jobs):
   log.write_text('installed and verified')
   break
 except PermissionError:pass
 time.sleep(2)
else:log.write_text('timeout')
