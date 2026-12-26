"""Build Witch Island (vanilla Java 1.21.11). Python 3.10+, no external packages."""
from pathlib import Path
import json, re, zipfile, os, shutil
os.chdir(Path(__file__).resolve().parent)
posts=[(-16,125,-46),(-3,137,-59),(-2,137,-2),(-12,125,-67),(-14,125,-46)]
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
def dialog(key,title,body,actions,cols=2,after=None,back='close'):
    data=dict(type='minecraft:multi_action',title=tx('✦  '+title,'gold'),pause=False,columns=cols,
        body=[dict(type='minecraft:plain_message',contents=tx(line,'white'),width=300) for line in body],
        actions=[dict(label=tx(label,'gold' if any(w in label for w in ('发布','接取','领取','确认')) else 'red' if any(w in label for w in ('放弃','撤回','重开','拒绝')) else 'aqua'),width=143,action=dict(type='minecraft:run_command',command=f'/trigger wi set {n}')) for label,n in actions])
    if after:data['after_action']=after
    if back=='close':data['exit_action']=dict(label='关闭')
    elif back is not None:data['exit_action']=dict(label='返回上一页',width=200,
        action=dict(type='minecraft:run_command',command=f'/trigger wi set {back}'))
    put('data/wi/dialog/'+key+'.json',data)
put('pack.mcmeta',dict(pack=dict(description='魔女岛  /  车卡与魔法   ·   0.16.0-alpha5   /   Java 1.21.11',min_format=[94,1],max_format=[94,1])))
for t in ['load','tick']:put('data/minecraft/tags/function/'+t+'.json',dict(values=['wi:'+t]))
spells='无 魔女杀手 死亡回溯 洗脑 操控液体 视线诱导 灵魂互换 模仿 幻视 点火 怪力 漂浮 千里眼 治疗'.split()
desc=['','常驻速度 I，3 格内压低他人回蓝','死亡后尝试返回30秒前','选中近处角色，发出短令','消耗颜料标记或减速','令目标短暂看向你','同意后互换身份、背包和魔法 3 分钟','前方 4 格持续模拟声音 6 秒，或选择角色自定义发言','幸运 I。主手持杖感知周围，右键读取黑点或工作人员的残影。','火苗击退目标，燃烧 2 秒','常驻力量，举起和短抛','飞行 5 秒（限高 2 格）与缓降 10 秒，可对他人施放','常驻夜视，私密高亮 2 秒。相机右键拍照','瞄准同伴治疗并净化，靠近损坏物修复，否则自疗']
modes=[[],[],[],['看着我','不许动','跟我来','蹲下','交出来'],['荧光','减速','显影'],[],[],['脚步','开门','受伤','模仿发言'],[],[],['举起 · 再次使用短抛'],['自身漂浮与缓降','对他人施放'],[],[]]
modes[3].append('自我暗示')
dark=[[],[],[],modes[3][:-1]+['我不想看见你','自我暗示'],modes[4]+['腐蚀颜料'],[],[],modes[7]+['复刻接触者魔法'],[],[],[],['自身漂浮与缓降','强制升空'],['互换位置'],[]]
cost=[0,0,20,20,10,10,30,10,12,10,8,12,15,20]
cd=[0,0,120,45,20,30,90,20,25,15,12,25,20,35]
darkcost=[0,0,40,50,10,40,60,30,30,35,8,30,30,30]
darkcd=[0,0,180,120,10,90,180,45,60,45,12,45,45,30]
gain=[0,0,3,1,1,1,2,1,1,1,1,1,1,1]
stats={'hp':'生命','fit':'体能','agi':'敏捷','sense':'感知','mag':'魔力','mind':'精神','luck':'幸运'}
mods={'max_health':('hp',1.5,'add_value'),'attack_speed':('fit',.03,'add_multiplied_base'),'water_movement_efficiency':('fit',.08,'add_value'),'movement_speed':('agi',.016,'add_multiplied_base'),'jump_strength':('agi',.01,'add_multiplied_base')}
def removeMods():
    return ['attribute @s minecraft:scale modifier remove wi:duck']+[f'attribute @s minecraft:{k} modifier remove wi:{k}' for k in mods]+['attribute @s minecraft:knockback_resistance modifier remove wi:heavy','attribute @s minecraft:gravity modifier remove wi:air']
obj='depth taste pantry early1 early2 outside lost ink foodask scarf hunt1 hunt2 route artbook clean raid stolen risk flowers away escaped room checked cake0 cake1 cake2 cake3 cake4 cake5 portions arrivedEnd revive hello ordinary jailed changed personal story closest chapter informed space find0 find1 find2 find3 find4 seat guide echo sys optics aura wind spin ack why sight ember igniter epoch slot pick ready mp max regen rot witch mode req wait borrow seen timer hush look lead sneak hold fly last dead age paid inc left step hit tmp prev mark dur by kills fire fall victim took prevkill killer see abyss ll'.split()+list(stats)+['cd'+str(i) for i in range(1,14)]
obj += 'gday gfree gjail gwant glate gbonus gprev gfinal gkill gfrag1 gfrag2 gmix gheal groom gplace0 gplace1 gplace2 gnight1 gnight2 gbase gpeace ghp0 ghp1'.split()
obj += [f'gquest{j}' for j in range(4)]
obj += ['full'+str(j) for j in range(4)]+['twice'+str(j) for j in range(4)]+['inroom','inthefield']
obj += 'mealclock runclock spellmeal starving guard alert broken'.split()
obj += 'vision scene lastscene nearby lastnear whisper vtime sun recover fatigue formula firearm bullets'.split()
obj += [f'read{j}{k}' for j in (1,2) for k in range(1,6)]
obj += [f'{key}{i}' for i in range(4) for key in ('today','total','hearts','owed')]
obj += [f'o{i}' for i in range(1,8)]+['targetq','desk','grade','ruling','wanted','dmconfirm','swing']+[f'{key}{i}' for i in range(5) for key in ('task','favor','daily','bond','hint','alert')]
custom={'wi':'trigger','wi.use':'minecraft.used:minecraft.carrot_on_a_stick','wi.death':'deathCount','wi.hurt':'minecraft.custom:minecraft.damage_taken','wi.dmg':'minecraft.custom:minecraft.damage_dealt'}
fn('load','gamerule minecraft:locator_bar false',[f'scoreboard objectives add wi.{o} dummy' for o in obj],[f'scoreboard objectives add {o} {v}' for o,v in custom.items()],
   'execute unless score #day wi.sys matches 1.. run scoreboard players set #day wi.sys 1','execute unless score #round wi.sys matches 1.. run scoreboard players set #round wi.sys 1','scoreboard players set #ten wi.sys 10','scoreboard players set #five wi.sys 5','scoreboard players set #two wi.sys 2','scoreboard players set #three wi.sys 3','scoreboard players set #four wi.sys 4')
dialog('join','魔女岛  /  入岛登记',['身份编号固定，开局后随机分配牢房。','选择空闲编号。人设写在身份簿，在单页配点后确认准备。'],[(f'第 0{i} 号',10+i) for i in range(1,8)]+[('工作人员',259),('补领身份簿',57)])
# Magic selection lives in CardScreen. The retired 101..113 triggers have no handlers.
# Ownership survives logout. An admin reset advances the epoch to invalidate offline cards.
fn('init','execute if entity @s[tag=wi.staff] run function wi:staff/unprotect','tag @s remove wi.gunfall','tag @s remove wi.offline','tag @s remove wi.gustClaimed','clear @s wind_charge[custom_data~{wi_gust:1b}]','tag @s remove wi.foundPaint','scoreboard players set @s wi.depth 0','tag @s remove wi.watchFound','function wi:kitchen/clean','function wi:duo/clear','tag @s remove wi.fallen','tag @s remove wi.veiled','function wi:aj/clear',[f'clear @s flint[custom_data~{{wi_proof:{i}}}]' for i in range(11,16)],'clear @s carrot_on_a_stick[custom_data~{wi_lens:1b}]',[f'clear @s amethyst_shard[custom_data~{{wi_proof:{j}}}]' for j in range(1,6)],'execute if entity @s[tag=wi.staff] run function wi:staff/clear','execute if entity @s[tag=wi.exchange] run function wi:swap/end','tag @s add wi.op_reset','tag @s remove wi.painted','function wi:buff/clear','attribute @s minecraft:max_health modifier remove wi:cap',removeMods(),'tag @s remove wi.hot','tag @s remove wi.mask','tag @s remove wi.vision','tag @s remove wi.zero',[f'tag @s remove wi.n{i}' for i in range(1,8)],'tag @s remove wi.player','tag @s remove wi.actor','tag @s remove wi.held','tag @s remove wi.weak','tag @s remove wi.blocked','tag @s remove wi.pending','tag @s remove wi.perma','tag @s remove wi.out','tag @s remove wi.draft','tag @s remove wi.witch','tag @s remove wi.exchange',
   [f'scoreboard players set @s wi.{o} 0' for o in obj if o not in ['sys','epoch']],
   [f'scoreboard players set @s {o} 0' for o in custom],
   'scoreboard players operation @s wi.epoch = #round wi.sys','function wi:zero','tag @s remove wi.waiting','scoreboard players enable @s wi')
fn('mana/empty','execute if score @s wi.fatigue matches 1.. run return run '+note('魔力透支中，等冷却结束再休息一会儿。','yellow'),
   'scoreboard players set @s wi.fatigue 12','effect give @s nausea 7 0 false',
   note('魔力不足 · 恶心 7 秒。冷却结束后前 12 秒每秒只恢复 1 MP。','red'))
fn('opening','function wi:card')
exec(compile(Path('registration.py').read_text(encoding='utf-8'),'registration.py','exec'))
exec(compile(Path('lobby.py').read_text(encoding='utf-8'),'lobby.py','exec'))
for i in range(1,8):
    fn('join/'+str(i),stop('if score #s%d wi.sys matches 1'%i,'这个编号已有人，重新 /trigger wi 选一个。'),f'scoreboard players set #s{i} wi.sys 1',f'scoreboard players set @s wi.slot {i}','tag @s add wi.draft','function wi:alloc','function wi:card')
fn('release',[f'execute if score @s wi.slot matches {i} run scoreboard players set #s{i} wi.sys 0' for i in range(1,8)],'function wi:init','dialog show @s wi:join')
fn('apply',removeMods(),[f'execute if score @s wi.{o} matches {i} run attribute @s minecraft:{k} modifier add wi:{k} {round(a*i/2,5)} {m}' for k,(o,a,m) in mods.items() for i in range(1,21)],
   'scoreboard players operation @s wi.max = @s wi.mag','scoreboard players operation @s wi.max *= #four wi.sys','scoreboard players add @s wi.max 100','scoreboard players operation @s wi.mp = @s wi.max')
wand='minecraft:carrot_on_a_stick[minecraft:custom_data={wi_wand:1b},minecraft:custom_name={text:"魔女岛 · 手杖",color:"light_purple",italic:false},minecraft:lore=[{text:"右键施法  /  潜行右键选择技能",color:"aqua"}],minecraft:unbreakable={}]'
exec(compile(Path('quests.py').read_text(encoding='utf-8'),'quests.py','exec'))
staff_books()
exec(compile(Path('explore.py').read_text(encoding='utf-8'),'explore.py','exec'))
fn('sign',stop('unless entity @s[tag=wi.draft,scores={wi.slot=1..7}]','请选择预备魔女。'),
   'scoreboard players set @s wi.tmp 0',
   [stop(f'unless score @s wi.{k} matches 0..20','属性超出范围。') for k in stats],
   [f'scoreboard players operation @s wi.tmp += @s wi.{k}' for k in stats],
   stop('unless score @s wi.tmp matches 40','请先分配完 40 点。'),stop('unless score @s wi.pick matches 1..13','请先选择固有魔法。'),
   [stop(f'if score @s wi.pick matches {i} if score #p{i} wi.sys matches 1','该魔法已被签走，请重新选择。') for i in range(1,14)],
   [f'execute if score @s wi.pick matches {i} run scoreboard players set #p{i} wi.sys 1' for i in range(1,14)],
   'tag @s remove wi.draft','scoreboard players set @s wi.ready 1',
   'scoreboard players operation @s wi.seat = @s wi.slot',
   'execute if score #hall wi.sys matches 1 run return run function wi:hall/ready',
   'function wi:activate')
fn('activate','scoreboard players set @s wi.grade 45','scoreboard players set @s wi.gday 45','scoreboard players operation @s wi.sun = #day wi.sys','tag @s add wi.player','tag @s add wi.actor',[f'execute if score @s wi.slot matches {i} run tag @s add wi.n{i}' for i in range(1,8)],'function wi:apply','function wi:wand','function wi:field/lens','function wi:buff/sync',
   'function wi:guide/issue',
   'effect give @s instant_health 1 4 true','playsound minecraft:block.amethyst_block.chime player @s ~ ~ ~ 1 1',
   note('主线 · 顺利毕业。入岛手册首页点「入岛介绍」，再用放大镜潜行右键查看今天该做什么。','gold'),note('入岛成功。主手持杖右键使用，潜行右键换招。/trigger wi 打开车卡。','aqua'),'execute unless score #hall wi.sys matches 1 run function wi:menu')
fn('draft','execute if score @s wi matches 5 run return run function wi:sign',
   'execute if score @s wi matches 6 run return run function wi:release','function wi:card')
fn('route','execute if entity @s[tag=wi.staff] if score @s wi matches 389 if data storage wi:review published run return run function wi:final/verdict_read','execute if entity @s[tag=wi.player] if score @s wi matches 389 run return run function wi:final/read','execute if entity @s[tag=wi.out] run return 0',
   'execute if entity @s[tag=wi.waiting] run return run function wi:hall/wait','execute if score @s wi matches 780 run return run function wi:kitchen/status','execute if score @s wi matches 781 run return run function wi:kitchen/claim','execute if score @s wi matches 782 run return run function wi:kitchen/status','execute if score @s wi matches 700..799 run return run function wi:duo/menu',
   'execute if entity @s[tag=wi.staff] run return run function wi:quest/menu',
   'execute if entity @s[tag=wi.player] if score @s wi matches 300..388 run return run function wi:field/menu',
   'execute if score #phase wi.sys matches 3.. unless entity @s[tag=wi.player] run return run '+note('已进入终评，请等待下一局。'),
   'execute if score @s wi matches 6 if entity @s[tag=wi.draft] run return run function wi:release',
   'execute if score @s wi matches 259 run return run function wi:staff/menu',
   'execute if score @s wi matches 260..264 run return run function wi:staff/choose',
   'execute if score @s wi matches 56 run return run function wi:sheet/open',
   'execute if score @s wi matches 57 run return run function wi:sheet/book',
   'execute if score @s wi matches 1 run return run function wi:card',
   [f'execute if score @s wi.slot matches 0 if score @s wi matches {10+i} run return run function wi:join/{i}' for i in range(1,8)],
   'execute if entity @s[tag=wi.draft] run return run function wi:draft',
   'execute if entity @s[tag=wi.player,tag=!wi.out,gamemode=!spectator] run function wi:play')
fn('input','function wi:route','scoreboard players set @s wi 0','scoreboard players enable @s wi')
fn('reset','scoreboard players set #ajDead wi.sys 0','scoreboard players set #sealed wi.sys 0','execute in minecraft:overworld run function wi:hall/open_rooms','data remove storage wi:review jobs','function wi:kitchen/reset','function wi:duo/reset','function wi:aj/reset','scoreboard players set #started wi.sys 0','scoreboard players set #phase wi.sys 0',[f'execute if score #lock{i} wi.sys matches 1.. run scoreboard players set #lock{i} wi.sys 3' for i in range(1,8)],'execute as @a[tag=wi.waiting] run function wi:init','execute as @a[tag=wi.draft] run function wi:init',[f'scoreboard players set #staff{i} wi.sys 0' for i in range(5)],'execute as @a[tag=wi.staff] run function wi:staff/clear','kill @e[tag=wi.corpse]','kill @e[type=marker,tag=wi.sound]','scoreboard players set #closed wi.sys 0','scoreboard players set #day wi.sys 1','scoreboard players set #pause wi.sys 0',[f'data remove storage wi:mem r{i}' for i in range(1,8)],'scoreboard players add #round wi.sys 1',[f'scoreboard players set #s{i} wi.sys 0' for i in range(1,8)],[f'scoreboard players set #p{i} wi.sys 0' for i in range(1,14)],
   'execute as @a[tag=wi.player] run function wi:clear','kill @e[type=marker,tag=wi.memory]','tellraw @a {"text":"魔女岛 · 车卡已重置，输入 /trigger wi 重新登记","color":"gold"}')
fn('clear','execute if entity @s[tag=wi.out,gamemode=spectator] run gamemode adventure @s','clear @s minecraft:carrot_on_a_stick[minecraft:custom_data~{wi_wand:1b}]','function wi:init')

for module in ['magic','effects','world','events','upgrade','guide','warden','graduation','aj','duo','kitchen','vision','flex','missions','hearing','mystery','isle','fixes','thorn','automatic','finish']:
    exec(compile(Path(module+'.py').read_text(encoding='utf-8'),module+'.py','exec'))
