"""Pack release zips for one version. Usage: python -X utf8 dev/pack.py 0.10.1"""
from pathlib import Path
import sys, zipfile, tempfile, subprocess

base=Path(__file__).resolve().parent.parent
v=sys.argv[1]
hall=base/'dev'/f'魔女岛 · 任务大厅 {v}'
jar=base/'dist'/'WitchIsland-Fabric-1.21.11.jar'
assert hall.is_dir() and jar.is_file(), (hall,jar)

def add(z,path,arc):
    if path.is_dir():
        for f in sorted(path.rglob('*')):
            if f.is_file():z.write(f,arc+'/'+f.relative_to(path).as_posix())
    else:
        z.write(path,arc)

with zipfile.ZipFile(base/'dist'/f'WitchIsland-v{v}-Fabric.zip','w',zipfile.ZIP_DEFLATED) as z:
    add(z,hall,f'saves/{hall.name}')
    z.write(jar,'mods/'+jar.name)
    for name in ('试玩说明.md','DM技能测试.md'):z.write(base/name,name)

with zipfile.ZipFile(base/'dist'/f'WitchIsland-v{v}-source.zip','w',zipfile.ZIP_DEFLATED) as z:
    for name in ['build.py','build_trial.py','test_trial.py','DM技能测试.md','车卡与魔法试玩说明.md','graduation.py','explore.py','effects.py','events.py','finish.py','guide.py','icons.py',
                 'island-items.png','魔法手杖一览.png','木桶清单.md','lobby.py','magic.py','quests.py','registration.py','test.py','upgrade.py',
                 'world.py','入岛手册校对稿.md','新对话交接.md','试玩说明.md','install-07.cmd','warden.py']:
        z.write(base/name,name)
    for name in ['CardScreen.java','GuiCheck.java','WiDialogAccess.java','Hooks.java','Island.java','TrialAuto.java','Powers.java','QA.java',
                 'SkinMixin.java','buildmod.py','clientcheck.py','guicheck.py','status.py','verify.py']:
        z.write(base/'fabric'/name,'fabric/'+name)
    for name in ['get.py','makehall.py','makesolo.py','mapcheck.py','check_paths.py','barrels.py','draw_wands.py','name.py','profile.json','open_cells.py','clean_final.py','audit_final.py',
                 'install07.py','pack.py']:
        z.write(base/'dev'/name,'dev/'+name)
    for f in sorted((base/'item_art').glob('*.png')):
        z.write(f,'item_art/'+f.name)
with tempfile.TemporaryDirectory(dir=base/'dev') as tmp:
    subprocess.run([sys.executable,'-X','utf8',str(base/'dev/makesolo.py'),tmp],check=True)
    world=Path(tmp)/f'魔女岛 · 单人任务测试 {v}'
    with zipfile.ZipFile(base/'dist'/f'WitchIsland-Solo-v{v}-Fabric.zip','w',zipfile.ZIP_DEFLATED) as z:
        add(z,world,f'saves/{world.name}')
        z.write(jar,'mods/'+jar.name)
        z.write(base/'试玩说明.md','试玩说明.md')
print('packed',v)
