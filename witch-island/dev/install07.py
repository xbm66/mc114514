"""One-shot local update for the PCL instance, with a verified rollback copy."""
from pathlib import Path
import hashlib, json, os, shutil, subprocess, zipfile

root=Path(__file__).resolve().parent.parent
game=Path(r'D:\edge downloads\PCL 正式版 2.10.3\.minecraft\versions\1.21.11-Fabric 0.20.1')
name='WitchIsland-Fabric-1.21.11.jar'
source=root/'dist'/name
target=game/'mods'/name
def version(f):
    with zipfile.ZipFile(f) as z:
        info=json.loads(z.read('fabric.mod.json'))
        if info['id']!='witch_island' or z.testzip() is not None:raise ValueError(f)
        return info['version']
if version(source)!='0.12.0':raise SystemExit('请使用 0.12.0 的构建产物。')
if target.exists() and target.read_bytes()==source.read_bytes():
    print('已经安装 0.12.0。')
    raise SystemExit()
check=subprocess.run(['powershell.exe','-NoProfile','-Command',
    "if(Get-Process java,javaw -ErrorAction SilentlyContinue | Where-Object {$_.MainWindowTitle}){exit 2}; exit 0"])
if check.returncode:raise SystemExit('请保存并退出 Minecraft 后再安装。未修改模组。')
if target.exists():
    if version(target) not in ('0.5.1','0.7.0','0.7.1','0.8.0','0.8.1','0.9.0','0.10.1','0.10.2','0.10.3','0.10.4','0.10.5','0.11.0','0.11.1','0.11.2','0.12.0'):raise SystemExit('实例中的版本已变化，请核对后处理。')
    digest=hashlib.sha256(target.read_bytes()).hexdigest()
    backup=root/'dev'/('before-07-'+digest[:12]+'.jar')
    if not backup.exists():shutil.copy2(target,backup)
    if backup.read_bytes()!=target.read_bytes():raise SystemExit('备份校验失败。')
    print('旧版已备份到',backup)
tmp=target.with_suffix('.jar.wi07-staging')
with tmp.open('xb') as out:out.write(source.read_bytes())
if tmp.read_bytes()!=source.read_bytes():raise SystemExit('安装文件校验失败。')
os.replace(tmp,target)
print('安装成功',version(target),target)
