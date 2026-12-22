"""Standalone card + magic trial data pack (no lobby, quests, warden or story guide)."""
from pathlib import Path
import json, re, zipfile, os
os.chdir(Path(__file__).resolve().parent)
files={}
def js(v): return json.dumps(v,ensure_ascii=False,separators=(',',':'))
def put(p,v):
    assert p not in files,p
    files[p]=v if isinstance(v,str) else js(v)
def fn(path,*parts):
    lines=[]
    for p in parts:
        if isinstance(p,list): lines.extend(p)
        else: lines.extend(p.strip().splitlines())
    put('data/wi/function/'+path+'.mcfunction','\n'.join(l.strip() for l in lines if l.strip())+'\n')
def tx(t,c='white'):return dict(text=t,color=c)
def score(o):return dict(score=dict(name='@s',objective=o),color='aqua')
def btn(t,n,c='gold'):return dict(text=t,color=c,click_event=dict(action='run_command',command=f'/trigger wi set {n}'))
def say(*items):return 'tellraw @s '+js(['',*items])
def note(t,c='gold'):return say(tx(t,c))
def stop(test,msg):return f'execute {test} run return run '+note(msg,'red')
def dialog(key,title,body,actions,cols=2):
    put('data/wi/dialog/'+key+'.json',dict(type='minecraft:multi_action',title=tx(title,'light_purple'),pause=False,columns=cols,
        body=[dict(type='minecraft:plain_message',contents=tx(line,'gray'),width=300) for line in body],
        actions=[dict(label=tx(label,'aqua'),width=143,action=dict(type='minecraft:run_command',command=f'/trigger wi set {n}')) for label,n in actions],
        exit_action=dict(label='关闭')))
put('pack.mcmeta',dict(pack=dict(description='魔女岛  /  车卡与魔法 试玩包   ·   0.8.1   /   Java 1.21.11',min_format=[94,1],max_format=[94,1])))
for t in ['load','tick']:put('data/minecraft/tags/function/'+t+'.json',dict(values=['wi:'+t]))
spells='无 魔女杀手 死亡回溯 洗脑 操控液体 视线诱导 灵魂互换 模仿 幻视 点火 怪力 漂浮 千里眼 治疗'.split()
desc=['','常驻速度 I，3 格内压低他人回蓝','死亡后尝试返回30秒前','选中近处角色，发出短令','消耗颜料标记或减速','令目标短暂看向你','同意后互换身份、背包和魔法 3 分钟','前方 4 格持续模拟声音 6 秒，或复述一句话','幸运 I，读取魔法、侵蚀或旧物记忆','火苗击退目标，燃烧 2 秒','常驻力量，举起和短抛','飞行 5 秒（限高 2 格）与缓降 10 秒，可对他人施放','常驻夜视，私密高亮 2 秒。相机右键拍照','瞄准同伴治疗并净化，靠近损坏物修复，否则自疗']
modes=[[],[],[],['看着我','不许动','跟我来','蹲下','交出来'],['荧光','减速','显影'],[],[],['脚步','开门','受伤','复述预设台词'],[],[],['举起 · 再次使用短抛'],['自身漂浮与缓降','对他人施放'],[],[]]
dark=[[],[],[],modes[3]+['我不想看见你'],modes[4]+['腐蚀颜料'],[],[],modes[7]+['复刻接触者魔法'],[],[],[],['自身漂浮与缓降','强制升空'],['互换位置'],[]]
cost=[0,0,20,20,10,10,30,10,12,10,8,12,15,20]
cd=[0,0,120,45,20,30,90,20,25,15,12,25,20,35]
darkcost=[0,0,40,50,10,40,60,30,30,35,8,30,30,30]
darkcd=[0,0,180,120,10,90,180,45,60,45,12,45,45,30]
gain=[0,0,3,1,1,1,2,1,1,1,1,1,1,1]
stats={'hp':'生命','fit':'体能','agi':'敏捷','sense':'感知','mag':'魔力','mind':'精神'}
mods={'max_health':('hp',2,'add_value'),'attack_speed':('fit',.04,'add_multiplied_base'),'water_movement_efficiency':('fit',.1,'add_value'),'movement_speed':('agi',.025,'add_multiplied_base'),'jump_strength':('agi',.015,'add_multiplied_base')}
def removeMods():
    return ['attribute @s minecraft:scale modifier remove wi:duck']+[f'attribute @s minecraft:{k} modifier remove wi:{k}' for k in mods]+['attribute @s minecraft:knockback_resistance modifier remove wi:heavy','attribute @s minecraft:gravity modifier remove wi:air']
obj='seat guide echo sys optics aura wind spin ack why sight ember igniter epoch slot pick ready mp max regen rot witch mode req wait borrow seen timer hush look lead sneak hold fly last dead age paid inc left step hit tmp prev mark dur by kills fire fall victim took prevkill killer see abyss ll'.split()+list(stats)+['cd'+str(i) for i in range(1,14)]
obj += [f'o{i}' for i in range(1,8)]+['targetq','desk','grade','ruling','wanted','dmconfirm','swing']+[f'{key}{i}' for i in range(5) for key in ('task','favor')]
custom={'wi':'trigger','wi.use':'minecraft.used:minecraft.carrot_on_a_stick','wi.death':'deathCount','wi.hurt':'minecraft.custom:minecraft.damage_taken','wi.dmg':'minecraft.custom:minecraft.damage_dealt'}
fn('load',[f'scoreboard objectives add wi.{o} dummy' for o in obj],[f'scoreboard objectives add {o} {v}' for o,v in custom.items()],
   'execute unless score #day wi.sys matches 1.. run scoreboard players set #day wi.sys 1','execute unless score #round wi.sys matches 1.. run scoreboard players set #round wi.sys 1',
   'scoreboard players set #ten wi.sys 10','scoreboard players set #five wi.sys 5','scoreboard players set #two wi.sys 2',
   'scoreboard players set #closed wi.sys 0','scoreboard players set #pause wi.sys 0')
dialog('join','魔女岛  /  车卡与魔法试玩',['七张空白车卡。','选择空闲编号。人设写在身份簿，在单页配点并确认准备。'],[(f'第 0{i} 号',10+i) for i in range(1,8)]+[('补领身份簿',57)])
dialog('powers','固有魔法  /  十三选一',['选中可预览。签名时才锁定魔法。'],[(f'{i:02d}  {n}',100+i) for i,n in enumerate(spells) if i]+[('返回车卡',1)])
fn('init','execute if entity @s[tag=wi.exchange] run function wi:swap/end','tag @s add wi.op_reset','tag @s remove wi.painted','function wi:buff/clear','attribute @s minecraft:max_health modifier remove wi:cap',removeMods(),'tag @s remove wi.hot','tag @s remove wi.mask','tag @s remove wi.vision','tag @s remove wi.zero',[f'tag @s remove wi.n{i}' for i in range(1,8)],'tag @s remove wi.player','tag @s remove wi.actor','tag @s remove wi.held','tag @s remove wi.weak','tag @s remove wi.blocked','tag @s remove wi.pending','tag @s remove wi.perma','tag @s remove wi.out','tag @s remove wi.draft','tag @s remove wi.witch','tag @s remove wi.exchange',
   [f'scoreboard players set @s wi.{o} 0' for o in obj if o not in ['sys','epoch']],
   [f'scoreboard players set @s {o} 0' for o in custom],
   'scoreboard players operation @s wi.epoch = #round wi.sys','function wi:zero','tag @s remove wi.waiting','scoreboard players enable @s wi')
fn('opening','function wi:card')
exec(compile(Path('registration.py').read_text(encoding='utf-8'),'registration.py','exec'))
for i in range(1,8):
    fn('join/'+str(i),stop('if score #s%d wi.sys matches 1'%i,'这间牢房已有人，重新 /trigger wi 选一个。'),f'scoreboard players set #s{i} wi.sys 1',f'scoreboard players set @s wi.slot {i}','tag @s add wi.draft','function wi:alloc','function wi:card')
fn('release',[f'execute if score @s wi.slot matches {i} run scoreboard players set #s{i} wi.sys 0' for i in range(1,8)],'function wi:init','dialog show @s wi:join')
fn('apply',removeMods(),[f'execute if score @s wi.{o} matches {i} run attribute @s minecraft:{k} modifier add wi:{k} {round(a*i/2,5)} {m}' for k,(o,a,m) in mods.items() for i in range(1,11)],
   'scoreboard players operation @s wi.max = @s wi.mag','scoreboard players operation @s wi.max *= #five wi.sys','scoreboard players add @s wi.max 100','scoreboard players operation @s wi.mp = @s wi.max')
wand='minecraft:carrot_on_a_stick[minecraft:custom_data={wi_wand:1b},minecraft:custom_name={text:"魔女岛 · 手杖",color:"light_purple",italic:false},minecraft:lore=[{text:"右键施法  /  潜行右键选择技能",color:"aqua"}],minecraft:unbreakable={}]'
fn('wand','execute unless items entity @s inventory.* minecraft:carrot_on_a_stick[minecraft:custom_data~{wi_wand:1b}] unless items entity @s hotbar.* minecraft:carrot_on_a_stick[minecraft:custom_data~{wi_wand:1b}] unless items entity @s weapon.offhand minecraft:carrot_on_a_stick[minecraft:custom_data~{wi_wand:1b}] run give @s '+wand)
fn('sign',stop('unless entity @s[tag=wi.draft,scores={wi.slot=1..7}]','请选择预备魔女。'),
   'scoreboard players set @s wi.tmp 0',
   [stop(f'unless score @s wi.{k} matches 0..10','属性超出范围。') for k in stats],
   [f'scoreboard players operation @s wi.tmp += @s wi.{k}' for k in stats],
   stop('unless score @s wi.tmp matches 25','请先分配完 25 点。'),stop('unless score @s wi.pick matches 1..13','请先选择固有魔法。'),
   [stop(f'if score @s wi.pick matches {i} if score #p{i} wi.sys matches 1','该魔法已被签走，请重新选择。') for i in range(1,14)],
   [f'execute if score @s wi.pick matches {i} run scoreboard players set #p{i} wi.sys 1' for i in range(1,14)],
   'tag @s remove wi.draft','scoreboard players set @s wi.ready 1','scoreboard players operation @s wi.seat = @s wi.slot','function wi:activate')
fn('activate','scoreboard players set @s wi.grade 50','scoreboard players operation @s wi.sun = #day wi.sys','tag @s add wi.player','tag @s add wi.actor',[f'execute if score @s wi.slot matches {i} run tag @s add wi.n{i}' for i in range(1,8)],'function wi:apply','function wi:wand','function wi:buff/sync',
   'function wi:guide/issue','give @s minecraft:writable_book[minecraft:custom_name={text:"私人手记",italic:false,color:"gold"}]',
   'effect give @s instant_health 1 4 true','playsound minecraft:block.amethyst_block.chime player @s ~ ~ ~ 1 1',
   note('车卡完成。主手拿手杖：潜行右键换招，松开潜行右键施放。/trigger wi 打开车卡。','aqua'),'function wi:menu')
fn('draft','execute if score @s wi matches 5 run return run function wi:sign',
   'execute if score @s wi matches 6 run return run function wi:release','function wi:card')
fn('route','execute if entity @s[tag=wi.out] run return 0',
   'execute if entity @s[tag=wi.player,tag=!wi.out] if score @s wi matches 500 run return run function wi:test/dummy',
   'execute if entity @s[tag=wi.player,tag=!wi.out] if score @s wi matches 501 run return run function wi:test/remove',
   'execute if entity @s[tag=wi.player,tag=!wi.out] if score @s wi matches 502 run return run function wi:test/refresh',
   'execute if entity @s[tag=wi.player,tag=!wi.out] if score @s wi matches 503 run return run function wi:awaken',
   'execute if score @s wi matches 6 if entity @s[tag=wi.draft] run return run function wi:release',
   'execute if score @s wi matches 56 run return run function wi:sheet/open',
   'execute if score @s wi matches 57 run return run function wi:sheet/book',
   'execute if score @s wi matches 1 run return run function wi:card',
   [f'execute if score @s wi.slot matches 0 if score @s wi matches {10+i} run return run function wi:join/{i}' for i in range(1,8)],
   'execute if entity @s[tag=wi.draft] run return run function wi:draft',
   'execute if entity @s[tag=wi.player,tag=!wi.out,gamemode=!spectator] run function wi:play')
fn('input','function wi:route','scoreboard players set @s wi 0','scoreboard players enable @s wi')
fn('reset',[f'execute if score #s{i} wi.sys matches 1.. run scoreboard players set #s{i} wi.sys 0' for i in range(1,8)],[f'scoreboard players set #p{i} wi.sys 0' for i in range(1,14)],
   'kill @e[tag=wi.corpse]','kill @e[type=marker,tag=wi.sound]','kill @e[type=marker,tag=wi.memory]',
   'scoreboard players set #closed wi.sys 0','scoreboard players set #day wi.sys 1','scoreboard players set #pause wi.sys 0',
   [f'data remove storage wi:mem r{i}' for i in range(1,8)],'scoreboard players add #round wi.sys 1',
   'execute as @a[tag=wi.draft] run function wi:init','execute as @a[tag=wi.player] run function wi:clear',
   'tellraw @a {"text":"魔女岛 · 车卡已重置，输入 /trigger wi 重新登记","color":"gold"}')
fn('clear','execute if entity @s[tag=wi.out,gamemode=spectator] run gamemode adventure @s','clear @s minecraft:carrot_on_a_stick[minecraft:custom_data~{wi_wand:1b}]','execute if entity @s[tag=wi.player] run clear @s minecraft:written_book[minecraft:custom_data~{wi_trial:1b}]','function wi:init')
# Core skill modules only. Lobby, quests, warden, guide and ending are intentionally absent.
for module in ['magic','effects','world','events','upgrade']:
    exec(compile(Path(module+'.py').read_text(encoding='utf-8'),module+'.py','exec'))
# Trim references to the excluded game modules.
drop={
 'execute as @a[tag=wi.staff,scores={wi.use=1..}] at @s run function wi:quest/use',
 'execute if score #started wi.sys matches 1 run function wi:warden/tick',
 'execute if score #hall wi.sys matches 1 run function wi:hall/detain',
}
for name in list(files):
    if name.endswith('.mcfunction'):
        lines=[l for l in files[name].splitlines() if l not in drop]
        files[name]='\n'.join(lines)+'\n'
        files[name]=files[name].replace('execute if entity @s[tag=wi.blocked] run function wi:hall/release',
                                        'execute if entity @s[tag=wi.blocked] run function wi:trial/unblock')
# Trial handbook + helper functions.
def page(text):return dict(text='',extra=[tx(text,'black')])
trial_pages=[
 '魔女岛 · 车卡与魔法\n试玩手册\n\n主手拿手杖：\n潜行+右键 打开技能菜单\n（菜单发到聊天栏，点击选项）\n选好招式后松开潜行，右键施放。\n\n /trigger wi 随时查看车卡。',
 '屏幕下方显示魔力、冷却与侵蚀。\n\n施法会累积侵蚀；完全魔女化后，魔法会改变形态。\n\n普通死亡保留装备；第三次死亡起禁闭到次日。',
 '试招按钮都在 /trigger wi 打开的车卡里：\n\n· 试招假人：生成一位陪练\n· 回收假人：清掉所有陪练\n· 补满魔力/清冷却：方便继续试招\n· 强制魔女化：直接试强化形态，再用补满魔力恢复',
 '十三种固有魔法各有普通与强化两种形态，详见技能菜单里的说明。\n\n建议在单人练习世界与假人试招。\n\n本包只含车卡与魔法；地图、剧情和任务不在本次试玩范围。']
trial_book='minecraft:written_book[minecraft:custom_data={wi_trial:1b},minecraft:written_book_content='+js(dict(title='车卡与魔法试玩手册',author='魔女岛试玩',resolved=True,pages=[page(p) for p in trial_pages]))+']'
fn('guide/issue',stop('if entity @s[tag=wi.exchange]','互换结束后再来领取试玩手册。'),
   'clear @s minecraft:written_book[minecraft:custom_data~{wi_trial:1b}]',
   'give @s '+trial_book,'scoreboard players operation @s wi.guide = @s wi.pick',note('已发放试玩手册。主手拿书右键阅读。','aqua'))
fn('trial/unblock','tag @s remove wi.blocked',note('禁闭已解除，可以继续施法。','green'))
# Chat menus replace every dialog so the pack can be reloaded into a running world
# (the dialog registry only loads at world creation; functions/advancements reload live).
for name in list(files):
    if name.endswith('.mcfunction'):
        files[name]=files[name].replace('dialog show @s wi:join','function wi:trial/join_menu')
        files[name]=files[name].replace('dialog show @s wi:inplay','function wi:trial/record_menu')
fn('trial/join_menu',say(tx('魔女岛 · 车卡与魔法试玩\n','light_purple'),tx('选择一个空闲编号：\n','gray'),
   *[c for i in range(1,8) for c in (btn(f'第 0{i} 号',10+i),tx('  ','white'))],
   btn('补领身份簿',57)))
fn('trial/record_menu',say(tx('身份簿  /  试玩菜单\n','light_purple'),
   btn('查看车卡',1),tx('  ','white'),btn('魔法菜单',7),tx('  ','white'),btn('附近调查',9),tx('\n','white'),
   btn('补领手册',55),tx('  ','white'),btn('补领手杖',8),tx('\n','white'),
   btn('试招假人',500),tx('  ','white'),btn('回收假人',501),tx('\n','white'),
   btn('补满魔力/清冷却',502),tx('  ','white'),btn('强制魔女化',503)))
dd=['','近身禁魔、凋零与持续伤害','回溯 10 秒并向各来源返还伤害','群体短令','免颜料，可投掷腐蚀颜料','减速、注视并持续受伤 8 秒','命中其他玩家即夺舍','保留原招式，附加最近触碰者的魔法','远程范围黑暗、反胃、虚弱和凋零','范围爆破、免疫火焰、受击反灼','力量与抗性强化','飞行 15 秒（限高 4 格）或令他人升空 4 秒','常驻私密高亮，瞄准角色交换位置','常驻再生，命中造成伤害与侵蚀，也可修复物件']
for i in range(1,14):
    for w in (0,1):
        a=(dark[i] if w else []) or modes[i]
        passive=i==1 or i==2 and not w
        buttons=[(f'{j+1} · {n}',61+j) for j,n in enumerate(a)] if not passive else []
        if not passive:buttons.append(('立即使用当前招式',50))
        if i==12:buttons.append(('领取照相机',54))
        if i==12 and w:buttons.append(('查看匿名坐标',53))
        buttons.extend([('查看车卡',1),('附近调查',9),('补领手册',55)])
        if i==2 and not w:line='普通死亡自动尝试 · 20 MP / 120 秒'
        elif passive:line='常驻被动'
        else:line=f'{(darkcost if w else cost)[i]} MP / 冷却 {(darkcd if w else cd)[i]} 秒'
        parts=[tx(('绯红  /  ' if w else '固有魔法  /  ')+spells[i]+'\n','light_purple'),
               tx((dd if w else desc)[i]+'\n','gray'),tx(line+'\n','gray')]
        for label,code in buttons:parts+=[btn(label,code),tx('  ','white')]
        fn(f'trial/menu{i}_{w}',say(*parts))
for i in range(1,14):
    if i==7:continue
    opts=dark[i] or modes[i] or [spells[i]]
    buttons=[(n,61+j) for j,n in enumerate(modes[7])]
    buttons.extend(('复刻 · '+n,71+j) for j,n in enumerate(opts))
    buttons.extend([('立即使用当前招式',50),('查看车卡',1),('附近调查',9),('补领手册',55)])
    parts=[tx('绯红  /  模仿 · '+spells[i]+'\n','light_purple'),tx(dd[i]+'\n','gray'),
           tx('30 MP / 冷却 45 秒 · 再次接触其他人会替换复刻栏\n','gray')]
    for label,code in buttons:parts+=[btn(label,code),tx('  ','white')]
    fn(f'trial/echo{i}',say(*parts))
files['data/wi/function/menu.mcfunction']='\n'.join(
    [f'execute if score @s wi.pick matches 7 if score @s wi.witch matches 1 if score @s wi.echo matches {i} run return run function wi:trial/echo{i}' for i in range(1,14) if i!=7]+
    [f'execute if score @s wi.pick matches {i} if score @s wi.witch matches {w} run return run function wi:trial/menu{i}_{w}' for i in range(1,14) for w in (0,1)])+'\n'
for name in [n for n in files if n.startswith('data/wi/dialog/')]:del files[name]
assert not any('dialog show' in v for n,v in files.items() if n.endswith('.mcfunction'))
# Add the four trial buttons to the signed-in card message and the inplay dialog.
card='data/wi/function/card.mcfunction'
files[card]+='execute if entity @s[tag=wi.player] run '+say(btn('试招假人 ',500),btn('回收假人 ',501),btn('补满魔力/清冷却 ',502),btn('强制魔女化 ',503))+'\n'
# Resolve references exactly like the full build, but only within the trial files.
refs=set()
for name,data in files.items():
    if name.endswith('.mcfunction'):
        refs.update(re.findall(r'\bfunction wi:([a-z_0-9/]+)',data))
missing=refs-{n[17:-11] for n in files if n.endswith('.mcfunction')}
if missing:raise ValueError(sorted(missing))
out=Path('dist');out.mkdir(exist_ok=True)
with zipfile.ZipFile(out/'WitchIsland-Trial-1.21.11.zip','w') as z:
    for p,v in sorted(files.items()):
        z.writestr(zipfile.ZipInfo(p),v.encode('utf-8'),compress_type=zipfile.ZIP_DEFLATED)
print(len(files),'trial resources ->',out/'WitchIsland-Trial-1.21.11.zip')
