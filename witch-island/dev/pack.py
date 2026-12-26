"""Pack release zips for one version. Usage: python -X utf8 dev/pack.py 0.16.0-alpha5"""
from pathlib import Path
import sys, zipfile, tempfile, subprocess

base=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(base/'fabric'))
import extras
v=sys.argv[1]
output=base/'dist'/('本地复核版' if '--local' in sys.argv else '')
output.mkdir(exist_ok=True)
hall=base/'dev'/f'魔女岛 · 任务大厅 {v}'
jar=base/'dist'/'WitchIsland-Fabric-1.21.11.jar'
assert hall.is_dir() and jar.is_file(), (hall,jar)

def add(z,path,arc):
    if path.is_dir():
        for f in sorted(path.rglob('*')):
            if f.is_file():z.write(f,arc+'/'+f.relative_to(path).as_posix())
    else:
        z.write(path,arc)

with zipfile.ZipFile(output/f'WitchIsland-v{v}-Fabric.zip','w',zipfile.ZIP_DEFLATED) as z:
    add(z,hall,f'saves/{hall.name}')
    z.write(jar,'mods/'+jar.name);extras.bundle(z)
    for name in ('试玩说明.md','DM技能测试.md'):z.write(base/name,name)

# Guests receive only the client mod, textures and a spoiler-free quick start.
with zipfile.ZipFile(output/f'WitchIsland-Players-v{v}-Fabric.zip','w',zipfile.ZIP_DEFLATED) as z:
    z.write(jar,'mods/'+jar.name);extras.bundle(z)
    z.write(hall/'resources.zip',f'resourcepacks/WitchIsland-v{v}.zip')
    z.writestr('玩家入岛说明.txt',f"""魔女岛 {v} · 联机玩家
使用 Minecraft Java 1.21.11 Fabric，退出游戏后把 mods 和 resourcepacks 两个目录放进实际游戏实例目录。保持一份 WitchIsland 模组，启动后在资源包中启用 WitchIsland-v{v}。此包不含音乐或存档，加入房主的世界即可。
主手拿身份簿，潜行右键选空位，右键登记。1–12 人可开，首次要求在线成员全部准备，终评前可补位。准备后向西到 110 124 -42 按「进入监狱」。工作人员空缺时去对应岗位，在调查簿里打招呼、报告和领奖。入岛后按 J 选工作人员，查看任务和好感，点详情追踪，按 M 切换楼层、查看自己和牢房。开庭后按 J 可查看阶段，有投票权时可重显选票。用放大镜检查光点，潜行右键打开调查簿。空手右键永久死亡遗体可发起审判，确认后必须处刑一人。
品学兼优、乐于助人的同学有机会获评优秀毕业生。前两晚记得按时回自己的房间并留到关门，最后一天听典狱长安排。""".encode('utf-8-sig'))

with zipfile.ZipFile(output/f'WitchIsland-v{v}-source.zip','w',zipfile.ZIP_DEFLATED) as z:
    for name in ['aj.py','duo.py','kitchen.py','diaries.json','原图藏品与书稿-主持人.md','ingredients.py','build.py','build_trial.py','test_trial.py','DM技能测试.md','车卡与魔法试玩说明.md','graduation.py','explore.py','effects.py','events.py','finish.py','guide.py','icons.py',
                 'island-items.png','魔法手杖一览.png','木桶清单.md','终版道具清单.md','lobby.py','magic.py','quests.py','registration.py','test.py','upgrade.py',
                 '容器重复物核对-alpha3.md','mystery.py','hearing.py','missions.py','flex.py','vision.py','world.py','入岛手册校对稿.md','音乐导入说明.md','新对话交接.md','试玩说明.md','install-07.cmd','warden.py']:
        z.write(base/name,name)
    for name in ['Moon.java','moon.png','Desk.java','Journal.java','Court.java','atlas.png','floor1.png','floor2.png','floor3.png','extras.py','CardScreen.java','GuiCheck.java','WiDialogAccess.java','Hooks.java','Replay.java','Island.java','TrialAuto.java','Rules.java','Powers.java','QA.java',
                 'SkinMixin.java','buildmod.py','clientcheck.py','guicheck.py','status.py','verify.py']:
        z.write(base/'fabric'/name,'fabric/'+name)
    for name in ['duplicates.py','atlas.py','floors.py','get.py','makehall.py','makesolo.py','mapcheck.py','check_paths.py','barrels.py','draw_wands.py','name.py','profile.json','open_cells.py','studio.py','pad.py','replay.py','make_editor.py','pad.json','clean_final.py','audit_final.py','verify_final_map.py','props.py',
                 'music_pack.py','install07.py','multiplayer.py','pack.py']:
        z.write(base/'dev'/name,'dev/'+name)
    for f in sorted((base/'item_art').glob('*.png')):
        z.write(f,'item_art/'+f.name)
with tempfile.TemporaryDirectory(dir=base/'dev') as tmp:
    subprocess.run([sys.executable,'-X','utf8',str(base/'dev/makesolo.py'),tmp],check=True)
    world=Path(tmp)/f'魔女岛 · 单人任务测试 {v}'
    with zipfile.ZipFile(output/f'WitchIsland-Solo-v{v}-Fabric.zip','w',zipfile.ZIP_DEFLATED) as z:
        add(z,world,f'saves/{world.name}')
        z.write(jar,'mods/'+jar.name);extras.bundle(z)
        z.write(base/'试玩说明.md','试玩说明.md')
print('packed',v)
