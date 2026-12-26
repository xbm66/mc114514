"""Build the private PCL and host playtest from the clean multiplayer world."""
from pathlib import Path
import shutil,zipfile,urllib.request,os,sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'fabric'))
import extras
root=Path(__file__).resolve().parents[1]
v='0.16.0-alpha5'
dist=root/'dist'
out=dist/('联机试玩-'+v)
out.mkdir(exist_ok=True)
world=root/'dev'/('魔女岛 · 任务大厅 '+v)
launcher=root/'dev/host151/fabric-server-launch.jar'
if not launcher.exists():
    launcher.parent.mkdir(exist_ok=True)
    urllib.request.urlretrieve('https://meta.fabricmc.net/v2/versions/loader/1.21.11/0.20.1/2.0.1/server/jar',launcher)
with zipfile.ZipFile(launcher) as z:
    assert all(k in z.read('install.properties') for k in [b'1.21.11',b'0.20.1'])
jar='mods/WitchIsland-Fabric-1.21.11.jar'
voice,=(Path(os.environ['WIMC'])/f'versions/魔女岛单人试玩-{v}/mods').glob('*voicechat-fabric-1.21.11-2.6.28.jar')
voicepath='mods/voicechat-fabric-1.21.11-2.6.28.jar'
with zipfile.ZipFile(voice) as a:
    assert a.testzip() is None and json.loads(a.read('fabric.mod.json'))['id']=='voicechat'
guest=dist/'本地复核版'/f'WitchIsland-Players-v{v}-Fabric.zip'
guest.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(guest,'w',zipfile.ZIP_DEFLATED) as z:
    z.write(dist/Path(jar).name,jar)
    z.write(voice,voicepath)
    for f,name in extras.clients():z.write(f,'mods/'+name)
    z.write(world/'resources.zip',f'resourcepacks/WitchIsland-v{v}.zip')
    z.writestr('THIRD-PARTY.txt','More Chat History 1.3.1 by JackFred (CC0-1.0)\nSimple Voice Chat 2.6.28 by Max Henkel (All Rights Reserved)\n')
host=out/f'WitchIsland-Server-v{v}.zip'
helptext=f"""魔女岛 {v} · 房主
解压到全新空目录，保留 world 原名。需要 Java 21、网络和约 4 GB 可用内存。
Windows 双击 start.cmd，Linux 执行 sh start.sh。面板用 fabric-server-launch.jar 作为启动文件，工作目录选本目录。
首次启动会下载 Minecraft 和 Fabric 依赖。阅读 https://aka.ms/MinecraftEULA ，同意后自行将 eula.txt 里的 eula=false 改成 eula=true，重新启动。等到 Done。
控制台逐个输入 whitelist add 游戏名（包括房主）。默认正版验证，TCP 25565，外网联机需要房主提供可达地址。关服输入 stop，备份整个目录后再更新。
所有人直接拖入 PCL 客户端 ZIP，进多人游戏连接房主。语音默认还需开放 UDP 24454。J 打开任务面板，M 打开地图。1–12 人，七名学生、四名工作人员和典狱长各有固定席位。建议至少选一名学生。
准备后在热气球西侧 110 124 -42 按进入监狱，首次要求所有在线参与者都已准备。终评会议开始前，新人选空位准备后自己按按钮。掉线者重连沿用原席位。
建议由真人扮演工作人员，涉及真人目标的互动需要本人。已入岛的人断线不释放席位。
典狱长一直空缺时第三天自动开会和评审。典狱长中途断线时，房主可在控制台输入 function wi:warden/backup 按阶段推进。结局播放完且典狱长不在线时，确认要清空本轮进度再输入 function wi:warden/again 重开。
测试版房主或 OP 可在游戏内输入 /witest。建议试 /witest hunger @s 6、/witest heal、/witest night、/witest seal。碎印本局不可逆。\n审判测试 /witest skip 跳过当前阶段，/witest key 领取测试钥匙。\n任务测试 /witest daily @s 0 补齐今日日常，/witest dawn 跳到次日，/witest bond @s 0 和 /witest quest @s 0 按条件发布，/witest favor @s 0 100 设置好感。编号 0 阿基，1 雪莉，2 溯源，3 小白米。请用独立测试档。
建议先测一人入监，第二人补位，断线重连，检查房号和任务，再测审判与终评。
"""
cmd='java -Xms1G -Xmx4G -jar fabric-server-launch.jar nogui'
with zipfile.ZipFile(host,'w',zipfile.ZIP_DEFLATED) as z:
    z.write(launcher,launcher.name)
    z.write(voice,voicepath)
    z.write(dist/Path(jar).name,jar)
    z.writestr('start.cmd','@echo off\r\ncd /d "%~dp0"\r\n'+cmd+'\r\npause\r\n')
    z.writestr('start.sh','#!/bin/sh\ncd "$(dirname "$0")" || exit 1\nexec '+cmd+'\n')
    z.writestr('开服说明.txt',helptext.encode('utf-8-sig'))
    z.writestr('server.properties',f"""level-name=world
gamemode=adventure
force-gamemode=false
difficulty=normal
max-players=12
online-mode=true
white-list=true
enforce-whitelist=true
spawn-protection=0
enable-command-block=true
allow-flight=true
pvp=true
function-permission-level=2
server-port=25565
pause-when-empty-seconds=60
view-distance=10
motd=Witch Island {v}
""")
    for f in sorted(world.rglob('*')):
        if f.is_file():
            assert f.name!='session.lock' and 'playerdata' not in f.parts
            z.write(f,'world/'+f.relative_to(world).as_posix())

with zipfile.ZipFile(host) as a,zipfile.ZipFile(guest) as b:
    assert a.testzip()==b.testzip()==None and a.read(jar)==b.read(jar)
    assert a.read('world/resources.zip')==b.read(f'resourcepacks/WitchIsland-v{v}.zip')
    assert a.read('world/level.dat') and a.read('world/wi-start.nbt')
    print('verified',host,guest)

# PCL imports CurseForge ZIPs. Ship only game-specific overrides.
import json
pcl=out/f'WitchIsland-PCL-v{v}.zip'
manifest={
    'minecraft':{'version':'1.21.11','modLoaders':[{'id':'fabric-0.20.1','primary':True}]},
    'manifestType':'minecraftModpack','manifestVersion':1,
    'name':'Witch Island','author':'Witch Island','version':v,'files':[],'overrides':'overrides'}
save=f'overrides/saves/WitchIsland-{v}/'
texture=f'WitchIsland-v{v}.zip'
bgm=Path(os.environ['WI_LOCAL_BGM']) if os.environ.get('WI_LOCAL_BGM') else None
if bgm:
    with zipfile.ZipFile(bgm) as check:
        assert check.testzip() is None and 'assets/wi/sounds.json' in check.namelist()
    pcl=pcl.with_name(pcl.stem+'-LocalBGM.zip')
with zipfile.ZipFile(host) as a,zipfile.ZipFile(pcl,'w',zipfile.ZIP_DEFLATED) as z:
    z.writestr('manifest.json',json.dumps(manifest,indent=2))
    with zipfile.ZipFile(guest) as b:
        for path in b.namelist():
            if path.startswith('mods/') or path=='THIRD-PARTY.txt':z.writestr('overrides/'+path,b.read(path))
    z.writestr('overrides/resourcepacks/'+texture,a.read('world/resources.zip'))
    packs=['file/'+texture]
    if bgm:
        z.write(bgm,'overrides/resourcepacks/'+bgm.name)
        packs.append('file/'+bgm.name)
    z.writestr('overrides/options.txt',f'version:4671\nlang:zh_cn\nresourcePacks:{json.dumps(packs)}\n')
    for key in a.namelist():
        if key.startswith('world/'):
            z.writestr(save+key[6:],a.read(key))
with zipfile.ZipFile(host) as a,zipfile.ZipFile(pcl) as z:
    assert z.testzip() is None and json.loads(z.read('manifest.json'))==manifest
    assert all(z.read(save+k[6:])==a.read(k) for k in a.namelist() if k.startswith('world/'))
    with zipfile.ZipFile(guest) as b:
        assert all(z.read('overrides/'+p)==b.read(p) for p in b.namelist() if p.startswith('mods/') or p=='THIRD-PARTY.txt')
        assert [p for p in a.namelist() if p.startswith('mods/')]==[voicepath,jar]
    print('PCL',pcl,pcl.stat().st_size)
