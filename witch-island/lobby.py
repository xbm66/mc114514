# The companion pack enables the twelve-person lobby. Plain skill test worlds remain standalone.
staff=['阿基维利','橘雪莉','溯源','小白米','典狱长']
roles=[f'预备魔女 0{i}' for i in range(1,8)]+staff
fn('hall/tick','execute if score #restarting wi.sys matches 1 run return 0',
   'execute as @e[type=minecraft:pig,tag=wi.balloon_pig] at @s run particle minecraft:heart ~ ~1.2 ~ 0.3 0.3 0.3 0 3 force @a[distance=..48]',
   'execute as @e[type=minecraft:goat,tag=wi.pad_goat] at @s run particle minecraft:totem_of_undying ~ ~1.2 ~ 0.3 0.5 0.3 0 8 force @a[distance=..48]',
   'scoreboard players set #hall wi.sys 1',
   'execute if score #started wi.sys matches 1 in minecraft:overworld run function wi:hall/open_rooms',
   'execute in minecraft:overworld as @a[tag=!wi.arrived,tag=!wi.bot,gamemode=!spectator] run function wi:hall/arrive',
   'execute in minecraft:overworld if loaded 40 109 -10 if block 40 109 -7 minecraft:repeater run setblock 40 109 -7 air',
   'execute in minecraft:overworld run function wi:hall/locks')
fn('hall/arrive','tp @s 131.5 125 -41.5 90 5','tag @s add wi.arrived',
    note('身份簿右键书写，潜行右键选角。可选七名预备魔女、四名工作人员或典狱长。','aqua'),
    note('人数不限，在线成员都准备好后开局。中途加入也请选空位，向西到 110 124 -42 按「进入监狱」。'))
put('data/wi/advancement/hall_button.json',dict(criteria=dict(press=dict(trigger='minecraft:default_block_use',conditions=dict(
    location=[dict(condition='minecraft:location_check',predicate=dict(dimension='minecraft:overworld',
    position={axis:dict(min=v,max=v+0.99) for axis,v in zip('xyz',(110,124,-42))},block=dict(blocks='minecraft:oak_button')))]))),
    rewards=dict(function='wi:hall/press')))
fn('hall/press','advancement revoke @s only wi:hall_button',
   'execute unless entity @s[tag=wi.arrived,tag=!wi.out,gamemode=!spectator] run return 0',
   'execute if entity @s[tag=wi.actor] run return 0',
   'execute if score #phase wi.sys matches 3.. run return run '+note('已进入终评，请等待下一局。'),
   'execute unless entity @s[tag=wi.waiting] run return run function wi:sheet/open',
   'execute if score #started wi.sys matches 1 run return run function wi:hall/late',
   'function wi:hall/start')
fn('hall/late','execute unless score #phase wi.sys matches 1..2 run return 0',
   'execute unless entity @s[tag=wi.waiting,tag=!wi.bot,tag=!wi.out,gamemode=!spectator,scores={wi.ready=1,wi.seat=1..12}] run return 0',
   [f'execute if score @s wi.seat matches {i} if score #joined{i} wi.sys matches 1 run return run '+note('这个身份已入岛，请重选。') for i in range(1,13)],
   'function wi:hall/enter',
   'tellraw @a '+js(['',{'selector':'@s'},tx(' 已加入本局。','aqua')]))
dialog('staff','选择扮演的角色',['各角色限一人，确认后可在开局前重选。','典狱长角色不授予服务器管理权限。'],[(n,260+i) for i,n in enumerate(staff)]+[('返回',1)])
fn('staff/menu','dialog show @s wi:staff')
fn('staff/choose',stop('unless score @s wi.slot matches 0','请先退出玩家车卡。'),
   [f'execute if score @s wi matches {260+i} run function wi:staff/pick{i}' for i in range(5)])
for i,name in enumerate(staff):
    fn('staff/pick'+str(i),stop(f'if score #staff{i} wi.sys matches 1','该身份已有人，请重新选择。'),
       f'scoreboard players set #staff{i} wi.sys 1',f'scoreboard players set @s wi.seat {8+i}',
       'scoreboard players set @s wi.ready 1','function wi:hall/ready')
fn('hall/ready','tag @s add wi.waiting',
   [f'execute if score @s wi.seat matches {i} run tellraw @a '+js(['',{'selector':'@s'},tx(' 已准备 · '+n,'aqua')]) for i,n in enumerate(roles,1)],
   note('潜行右键可查看名单或重选。准备后向西走到 110 124 -42，按「进入监狱」开局或加入本局。'))
fn('hall/wait','execute if score @s wi matches 270 run return run function wi:hall/withdraw',
   'execute if score @s wi matches 271 run return run function wi:hall/list',
   [f'execute if score @s wi.seat matches {i} run dialog show @s wi:wait{i}' for i in range(1,13)])
for i,name in enumerate(roles,1):
    dialog(f'wait{i}','已准备  /  '+name,['按「进入监狱」开局。已开局时，按按钮仅自己入岛。','身份介绍和玩法指引将在入岛时发放。'],[('查看就绪名单',271),('取消准备并重选',270)])
fn('hall/withdraw',
   [f'execute if score @s wi.seat matches {8+i} run scoreboard players set #staff{i} wi.sys 0' for i in range(5)],
   [f'execute if score @s wi.pick matches {i} run scoreboard players set #p{i} wi.sys 0' for i in range(1,14)],
   'function wi:release')
roster='@a[tag=wi.waiting,tag=!wi.bot,tag=!wi.out,gamemode=!spectator,scores={wi.ready=1,wi.seat=1..12}]'
def members(i):return roster.replace('wi.seat=1..12',f'wi.seat={i}')
fn('hall/list',[say(tx(name+'  ','gold'),{'selector':members(i)}) for i,name in enumerate(roles,1)])
fn('hall/start','execute if score #started wi.sys matches 1 run return 0',
   'execute unless entity '+roster.replace('@a','@s')+' run return 0',
   'execute if entity @a[tag=!wi.bot,tag=!wi.waiting,tag=!wi.out,gamemode=!spectator] run return run tellraw @a '+js(['',tx('请等以下同学完成选角和准备 · ','gold'),{'selector':'@a[tag=!wi.bot,tag=!wi.waiting,tag=!wi.out,gamemode=!spectator]'}]),
   'scoreboard players set #ok wi.sys 1',
   [f'execute store result score #count{i} wi.sys if entity {members(i)}' for i in range(1,13)],
   [f'execute if score #count{i} wi.sys matches 2.. run scoreboard players set #ok wi.sys 0' for i in range(1,13)],
   [f'execute if score #count{i} wi.sys matches 2.. run tellraw @a '+js(tx('身份重复 · '+n,'red')) for i,n in enumerate(roles,1)],
   'execute unless score #ok wi.sys matches 1 run return 0',
   [f'execute if entity {members(i)} unless entity {members(i).replace("wi.seat="+str(i),"wi.seat="+str(i)+",wi.slot="+str(i)+",wi.pick=1..13")} run return run tellraw @a {{"text":"玩家车卡异常，请重新选角。"}}' for i in range(1,8)],
   [f'execute store result score #magic{i} wi.sys if entity {roster.replace("wi.seat=1..12","wi.seat=1..7,wi.pick="+str(i))}' for i in range(1,14)],
   [f'execute if score #magic{i} wi.sys matches 2.. run return run tellraw @a {{"text":"魔法重复，请重新选择。"}}' for i in range(1,14)],
   'scoreboard players set #flex wi.sys 1','scoreboard players set #started wi.sys 1','function wi:warden/start','function wi:hall/new_rooms',
   f'execute as {roster} at @s run function wi:hall/enter')
# Count occupants per round, including disconnected players. Resolve full rooms in one bounded pass.
fn('hall/draw','execute store result score @s wi.room run random value 1..7',
   [f'execute if score @s wi.room matches {i} if score #beds{i} wi.sys matches 3.. run scoreboard players set @s wi.room {i%7+1}' for i in list(range(1,8))*2],
   [f'execute if score @s wi.room matches {i} run scoreboard players add #beds{i} wi.sys 1' for i in range(1,8)])
fn('hall/new_rooms',[f'scoreboard players set #beds{i} wi.sys 0' for i in range(1,8)])
fn('hall/enter','execute unless score #started wi.sys matches 1 run return 0',
   'execute unless entity @s[tag=wi.waiting] run return 0','tag @s remove wi.waiting','dialog clear @s',
   [f'execute if score @s wi.seat matches {i} run scoreboard players set #joined{i} wi.sys 1' for i in range(1,13)],
   'execute if score @s wi.seat matches 8..12 run return run function wi:staff/activate',
   'function wi:hall/draw','function wi:activate',
   [f'execute if score @s wi.room matches {i} in minecraft:overworld run tp @s -33.5 108 {-8*i-2.5} -90 0\nexecute if score @s wi.room matches {i} in minecraft:overworld run spawnpoint @s -34 108 {-8*i-3}' for i in range(1,8)],
   'title @s subtitle '+js([tx('你的牢房 · 0','aqua'),score('wi.room'),tx(' 号','aqua')]),
   say(tx('身份 0'),score('wi.seat'),tx('  ·  本局绑定牢房 0','gold'),score('wi.room'),tx(' 号，夜间回此休息。','gold')),
   'title @s title '+js(['',tx('毕业评估 · 第 '),{'score':{'name':'#day','objective':'wi.sys'}},tx(' 天')]),
   note('打开《入岛手册》，看看床头便条。','aqua'))
# Only the copper bars of the seven starting cells. Never cut through detention doors.
fn('hall/close_rooms',[f'execute unless score #bars{k} wi.sys matches 2 if loaded -32 108 {-8*k-3} run function wi:hall/shut{k}' for k in range(1,8)])
fn('hall/open_rooms','execute if score #sealed wi.sys matches 1 run return run function wi:hall/close_rooms',[f'execute unless score #bars{k} wi.sys matches 1 if loaded -32 108 {-8*k-3} run function wi:hall/door{k}' for k in range(1,8)])
for k in range(1,8):
    z=-8*k-3
    arch=[f'-32 108 {z-1} -32 111 {z+1}',f'-32 112 {z} -32 112 {z}']
    fn(f'hall/shut{k}',[f'fill {area} minecraft:waxed_exposed_copper_bars replace air' for area in arch],
       f'scoreboard players set #bars{k} wi.sys 2')
    fn(f'hall/door{k}',[f'fill {area} air replace minecraft:{mat}' for area in arch for mat in ('waxed_exposed_copper_bars','waxed_copper_bars')],
       f'execute if block -32 108 {z} air if block -32 109 {z} air run scoreboard players set #bars{k} wi.sys 1')
# Each seat keeps the same cell across sessions. Leave the eighth cell free.
cells=[(1 if i%2 else 10,-67-8*((i-1)//2)) for i in range(1,8)]
# A lock persists across logout and waits for its own chunk before changing the door.
locks=[]
for i,(x,z) in enumerate(cells,1):
    dx=3 if x==1 else 9
    face='east' if dx==3 else 'west'
    panel=dx+(.15 if dx==3 else .85)
    key=f'#lock{i} wi.sys'
    nearby=f'@e[type=minecraft:interaction,tag=wi.lock{i}]'
    door='minecraft:waxed_oxidized_copper_door'
    close=[]
    for d in (-1,0,1):
        pos=f'{dx} 108 {z+d}'
        hinge=('left' if d==-1 else 'right') if dx==3 else ('right' if d==-1 or (d==0 and z==-75) else 'left')
        state=f'facing={face},hinge={hinge},half=lower'
        close.append(f'execute if block {pos} {door}[open=true] run setblock {pos} {door}[{state},open=false]')
        if d==0: opening=f'execute if block {pos} {door}[open=false] run setblock {pos} {door}[{state},open=true]'
    fn(f'hall/lock{i}',f'kill {nearby}',close,
       [f'execute if block {dx} 108 {z+d} {door} run summon interaction {panel} 108 {z+d+.5} {{width:1.01f,height:2.01f,response:0b,Tags:["wi.lock{i}"]}}' for d in (-1,0,1)],
       f'scoreboard players set {key} 2')
    fn(f'hall/unlock{i}',f'kill {nearby}',opening,
       f'playsound minecraft:block.copper_door.open block @a[x={dx},y=108,z={z},distance=..16] {dx} 108 {z}',
       f'scoreboard players set {key} 0')
    fn(f'hall/check{i}',f'execute if score {key} matches 3 run return run function wi:hall/unlock{i}',
       f'execute if score {key} matches 1 run return run function wi:hall/lock{i}',close)
    locks.append(f'execute if score {key} matches 1.. if loaded {dx} 108 {z} run function wi:hall/check{i}')
fn('hall/locks',locks)
fn('hall/detain',[f'execute if score @s wi.seat matches {i} run scoreboard players set #lock{i} wi.sys 1' for i in range(1,8)],
   [f'execute if score @s wi.seat matches {i} in minecraft:overworld run tp @s {x+.5} 108 {z+.5} {-90 if x==1 else 90} 0' for i,(x,z) in enumerate(cells,1)],
   'execute in minecraft:overworld run function wi:hall/locks')
fn('hall/release','execute unless entity @s[tag=wi.blocked] run return 0','tag @s remove wi.blocked',
   [f'execute if score @s wi.seat matches {i} if score #lock{i} wi.sys matches 1.. run scoreboard players set #lock{i} wi.sys 3' for i in range(1,8)],
   'execute in minecraft:overworld run function wi:hall/locks',
   'execute if data storage wi:map jail.dim run function wi:go/ward',
   note('禁闭解除，门已打开。','green'))
fn('hall/back','execute as @a[tag=wi.arrived,tag=!wi.bot] in minecraft:overworld run function wi:hall/arrive')
fn('staff/activate','tag @s add wi.staff','execute if score @s wi.seat matches 8..12 run tag @s add wi.actor',
   [f'execute if score @s wi.seat matches {n} run tag @s add wi.n{n}' for n in range(8,12)],
   'execute if score @s wi.seat matches 12 run tag @s add wi.dm',
   'function wi:staff/protect','function wi:staff/info','function wi:quest/tool',
   [f'execute if score @s wi.seat matches {i} in minecraft:overworld run tp @s {x+.5} {y} {z+.5} {yaw} 0'
    for i,((x,y,z),yaw) in enumerate(zip(posts,[90,0,0,90,90]),8)],
   note('主手持专属道具右键或输入 /trigger wi 打开任务台。','aqua'))
fn('staff/info',[f'execute if score @s wi.seat matches {n} run function wi:staff/book{n}' for n in range(8,13)])
fn('staff/protect','scoreboard players set @s wi.guard 1200','scoreboard players set @s wi.broken 0',
    'execute if entity @s[tag=wi.dm] run attribute @s minecraft:max_health modifier add wi:staff_hp 20 add_value',
    'execute unless entity @s[tag=wi.dm] run attribute @s minecraft:max_health modifier add wi:staff_hp 10 add_value',
    'effect give @s instant_health 1 5 true',note('入岛保护 60 秒，主动攻击将提前解除。','gold'),
    [f'execute if score @s wi.seat matches {i} run give @s {item}[item_model="wi:guard{i}",custom_data={{wi_defense:1b}},custom_name={{text:"{name}",italic:false,color:"gold"}},unbreakable={{}}]' for i,(item,name) in enumerate([('wooden_sword','防身短杖'),('black_dye','防身墨水'),('spyglass','闪光相机'),('wooden_shovel','平底锅'),('stone_sword','警棍')],8)],
    'execute unless entity @s[tag=wi.dm] unless items entity @s armor.chest * run item replace entity @s armor.chest with leather_chestplate[custom_data={wi_defense:1b},custom_name={text:"工作背心",italic:false},unbreakable={}]')
fn('staff/unprotect','attribute @s minecraft:max_health modifier remove wi:staff_hp','clear @s *[custom_data~{wi_defense:1b}]',
    ['effect clear @s '+eff for eff in ['regeneration','resistance','weakness','slowness']])
fn('staff/clear','function wi:staff/unprotect','execute if entity @s[tag=wi.dm] run function wi:warden/restore','clear @s *[custom_data~{wi_record:1b}]','clear @s carrot_on_a_stick[custom_data~{wi_desk:1b}]',[f'tag @s remove wi.n{i}' for i in range(8,12)],'tag @s remove wi.dm','tag @s remove wi.staff','tag @s remove wi.actor')
briefs=[
('典狱长秘书','你记不起自己来岛前的事。\n你在替典狱长整理档案，\n也在找自己的记忆。','大厅在典狱长身旁留了座。可自由巡岛。\n有人问起旧事，可以请她\n去找雪莉和溯源核对。','每次发任务前，先查羽毛笔\n任务台的「记忆之花」。\n不要提前揭开谜底。'),
('档案员','你记得图书馆的每份档案。\n有些记录你宁愿忘掉，\n尤其是姐姐最后那次任务。','请来访者帮忙找档案。\n按编号归档，换给她日记。','遇到溯源的消息时，先问\n对方手里有什么证据。\n关键情报等主持人确认。'),
('摄影师','你曾参加特别行动小组。\n那天以后，你更习惯躲在\n镜头后面观察别人。','相机是她姐姐送你的。\n请来访者找五种唱片残片，\n让那场出勤的真相重见天日。','有人提起雪莉的姐姐时，\n先承认你认识她。等证据\n齐备，再请求当面解释。'),
('厨娘','你喜欢看大家吃完饭后\n还要再来一碗的样子。\n嘴上可别承认。','选来访者编号，点随机发餐。\n不用备料，吃完自动结算。','你毕业后从药剂室转来厨房。\n不记得昨天，却记得每个人\n爱吃什么。别说蛋糕有多大。'),
('评估主持人','你负责维持岛上的秩序，\n观察七名预备魔女能否\n安全回到岛外。','与四名工作人员核对进度。\n前两晚两分钟内回房，\n第三晚召开最终评估。','主手持评审印右键，\n或输入 /trigger wi。\n进入主持台核对档案。\n角色不授予管理权限。')]
def staff_books():
    # Reuse the task definitions after quests.py has loaded.
    def wrap(line):
        # Allow room for the CJK glyphs in the 114px book column.
        while line:
            width=0
            n=0
            for ch in line:
                width+=6 if ch.isascii() else 9
                if width>108:break
                n+=1
            if line[n:n+1] and line[n] in '，。？！、」）':n-=1
            yield line[:n]
            line=line[n:].lstrip()
    for j,(name,(job,bio,goal,cue)) in enumerate(zip(staff,briefs)):
        i=j+8
        pages=[]
        def add(title,*lines):
            body='\n'.join(part for line in lines for part in wrap(line))
            assert len(title)<=12 and len(body.splitlines())<=11,(title,body)
            pages.append(dict(text='',extra=[tx(title+'\n\n','dark_red'),tx(body,'black')]))
        _,place,x,z,token,_,daily,errand,bond,trust,_=arcs[j]
        if j<4:mission,target,reward=tasks[j]
        tool=['羽毛笔','档案簿','相机','煎锅','评审印'][j]
        add(name+' · '+job,*bio.splitlines(),place,f'{x} {posts[j][1]} {z}','本册仅供本人阅读，请勿外借。')
        add('开局行动',*goal.splitlines(),*cue.splitlines())
        if j==4:add('任务台 · 七人档案','评审印右键，打开七人档案与任务。按身份号选人，核对姓名。','点四人任务进度，查看各岗位日常、好感和委托。由各岗位自己确认。')
        else:add('任务台 · 先核对','主手右键'+tool+'，或输入','/trigger wi。','按身份编号选人，别用牢房号。核对姓名后点「查状态与条件」。','只给本人发布，目标由系统私信。未发布前请保密。')
        if j<4:
            d2,e2,b2,t2,_,gift=extras[j]
            if j==3:add('发餐与交付','每天每人两份随机料理。试吃自动加10好感。','累计两份可发寻蜜。两天各两份再发找冰。对方交回时自动加40。第一次另给蜂蜜与纪念蛋糕，提醒留两格。')
            else:add('发布与确认','每人每天两次日常，每次好感加10。累计两次发好感①。两天各做满日常且完成①才能发②。','日常自动发奖。好感按提示确认，每次加40。')
            add('满百与领奖','日常奖励为'+gift+'。满百且两段完成，可发本局唯一委托。','普通委托收齐证物后点「核验交付」。提醒本人留空位，靠近你点私信中的「领取」。')
            add('日常 · '+daily,errand,*(['离开暂停，返回继续。'] if j==0 else []))
            add('日常 · '+d2,e2,*(['离开暂停，返回继续。'] if j==0 else []))
        if j==0:
            add('先查记忆之花','羽毛笔任务台点「记忆之花」。系统每秒统计在线角色背包和快捷栏，放回箱中不计。','无人持花时沉睡，按后面三页行事。合计九朵看伪装页，否则持花看觉醒页。日常始终不变。')
        if j==4:
            add('派发 · 自定义任务','选派发自定义任务，写清目标和汇报方式。确认后仅通知本人。','全岛每天三条，跨天保留。对方从调查簿查看。')
            add('裁定 · 由你决定','点任务评分，在对应任务下选择 −5 至 +5。','会前每项只计一次，评分后锁定。')
            add('评分 · 手动登记','评分总览可看平时分。第三晚逐人填 0 到 10 分，改填覆盖。','系统判定及格后才计自由分。60 分及格，90 分优秀。')
        else:add('好感 · '+bond,trust)
        if j<4:add('好感 · '+b2,t2)
        if j<4:add(mission if j==3 else '委托 · '+mission,target,'奖励为'+reward+'。',*(['请对方带回封蜡旧约。'] if j==0 else []))
        if j==0:
            add('特殊好感 · 单向','选定一人，逐次点「发布特殊好感」。前两段按日常进度，第三天起免日常。第三段和委托只看顺序。仅第三段限五分钟，超时永久死亡。','三段均自动接取，不可拒绝。交回后再发下一段，无法撤回或换人。')
            add('病人和墓碑','一、医务室书架旁查病历。交回得无声月蚀，隐去魔女特征，猎杀代价仍在。','二、本人须在两分钟内喝完无声月蚀，否则永久死亡。提前喝过有效。花田旁林中查墓碑。交回得仪礼剑，仅完全魔女能用。')
            add('笼子的钥匙','三、右键钥匙或点任务页的折返钥匙进密室，查印章时触发警报。再用钥匙回来。','每段都用放大镜找金光，回你身边右键信物。最后获得碎印。')
            add('契约 · 离岛','另点「发布委托」强制签约，不限时。此时六格内右键碎印才能停表，典狱长永久发光、削弱、失去飞行与旁观。','典狱长死亡立即结局。签约人亲手击杀则与你一起离岛。')
            add('伪装 · 绝密','在线角色同时持有共九朵花，你恢复全部记忆。即使放回，本局也不再沉睡。','继续演失忆的秘书。拾花后旧任务可交完，下一次改发特殊好感，放回花也不恢复普通线。')
            add('伪装 · 私密操作','九朵齐后，羽毛笔查看记忆之花，在聊天栏点能力。窥视与虚假记忆各冷却60秒。花语显示持花方向。','首份异常验伤自动写成健康。首次普通致命伤留半心，仪礼剑与处刑除外。')
            add('伪装 · 最后的助手','手枪六发，不可补弹。黑花对准六格内学生右键，一次魔女化。','先发特殊约定再齐花。缔约人碎印后亲手杀死典狱长时，你若仍在场且存活，就能独自离岛。')
            add('终幕 · 第九朵花','你必须活到典礼并在场。看到顺利毕业，先照常道贺。','约三秒后若字幕反转，也保持原来的口吻。只谈岛上的变化，不解释原因，不公开身份和能力。')
        if j in (1,2):
            add('残片换书','不必先接任务。用放大镜查原藏点。对方靠近五格内，按身份编号点「兑换剧情书」，每本全岛一次，留一格。','全岛五种各记一次。接到好感②的人在交齐后自动完成，先交也算。')
            if j==1:
                add('档案与晚餐','档案一至五依次换你的五本日记。','跑腿日常收普通糊粥。若有人替溯源送专用餐，从私信选接受或拒绝。两种回应都能替她完成任务。')
                add('墨水与复仇','发好感一时系统给墨水瓶。命中溯源才可报告，等报告后再点确认。','满百发委托，要求本人击杀溯源。成功自动核验，私发热气球线索。')
            else:
                add('唱片与晚餐','一至三换你的日记，四换「她」的日记，五换作战记录。','让她在食堂领专用餐，手持右键雪莉，点递给她。雪莉不论接受或拒绝都自动结算。')
                add('合照与反击','平时找旧底片拍合照，核验交付后领特制奶油。','一旦雪莉发布暗杀，你尚未核验的委托改为击杀雪莉。本人击杀才获直升机线索。')
            add('围巾与停战','唱片好感二完成，自动发围巾。背包满时腾空后补领。','领到即全场和好。雪莉改为接受和好，仍给糖霜。溯源恢复合照。未完成的暗杀撤销。')
        if j==3:
            add('食堂 · 领粥','带大家去餐桌旁。','-4 127 -71','点击绿色光点领糊粥。每碗恢复4点饥饿值，每人同时只能带一碗。','蛋糕请先向你接委托，等全员到齐再切。')
            add('厨房清单','交回六处备料单自动核验，让本人领取毕业蛋糕。纪念品不算。','领取时，全岛学生随身带齐星形蜡烛、蓝色糖霜、特制奶油、皇家蜂蜜，就会做成12人蛋糕。可以分开携带，无需上交。')
            add('船舱 · 由你决定','煎锅面板点「安装船舱按钮」，可以远程安装，本局一直有效。','西岸铁门外','-74 125 76','让学生按按钮开门，进舱连续停留30秒后离岛，离开重计。人数不限，错过可再按。')
        if j==4:
            add('秘密房间 · 警报','听到「秘密房间进老鼠了」时，去屋檐查看。','28 157 -42','警报代表有人取物，不代表已确认身份。六格内被碎印击中，本局失去飞行、旁观和回血，抗性降至Ⅱ，虚弱Ⅱ、迟缓Ⅰ。')
        add('巡场与防身','入岛后60秒受到攻击保护，主动攻击同学会解除。受袭短暂加速，冷却30秒。', ['短杖可用于近身防卫。','手持墨水近战命中学生可致盲2秒，冷却20秒。','手持闪光相机近战命中学生可致盲2秒，冷却20秒。','遇袭可用平底锅还击。','常驻抗性Ⅴ、生命恢复Ⅱ，碎印生效后管理台仍可使用。'][j])
        if j==4:
            add('典狱长点评','第三天开会时点主持台「典狱长点评」。可改写或撤回，结束评估时定稿。只写岛上状况，不点名、不揭谜。','完成评分并写好点评才可结束会议。结局后公开点评。')
            add('重开 · 下一轮','等结局和尾声淡出。复盘后再打开评审印，点「重开本局」并确认。','地图、物品和任务都会复原，所有人回热气球重新选角。确认后不能撤销。')
        if j==0:
            add('回溯的代价','是你把时钟拨回了第一天，也忘了这一切。典狱长一直在制衡你。','若只恢复部分记忆却顺利毕业，藏在人群里跟她们一同离岛。')
        add('工作状态与交接','按 J 开工作台。忙碌、暂离只提示学生，不拦接日常。','好感和委托各限一人。任务台选持有人再点名额与撤回，断线满五分钟可转交。' if j<4 else '评审印可派发自定义任务，完成与分数由你决定。')
        add('北侧圆厅','空手右键遗体，两次确认后必定处刑一人。开庭会暂停岛上进度。','你只主持，不投票也不参选。收到报告点聊天召集。两次同票时由你裁决。' if j==4 else '你也会被投票。按编号发言，之后自由讨论，点聊天中的名字投票。处刑者转观战。')
        if j in (1,2):add('没能说完的话','对方永久出局，送餐或墨水改为前往她的岗位留下纪念。追杀改为替她留一份遗愿。','你永久出局后，学生仍能到你的岗位办理任务。普通断线仍等本人回来。')
        add('值班速查','按 J 改为忙碌或暂离，离开前先处理等候中的人。按 M 可查岗位。','打开工作台，核对身份编号和姓名。忙碌只作提醒，仍可接待。','审判时先听发言，投票阶段可按 J 再看选票。' if j!=4 else '接到遗体报告后尽快召集，审判时按 J 查看流程。')
        if j<4:
            add('名额与交接','日常可多人并行，面板接取需在你身边 3 格内。好感和委托各有一个名额。','卡住先查名额，再问本人。离线满五分钟可收回。已完成的委托本局不再发。','道具奖励不重复，交付时提醒留背包位置。')
        add('接待示例',*[
            ('「名单上的字我都认得，可怎么也想不起是谁写的。」','有人追问时，请她说说想和谁一起毕业。记忆有变化也不要当众改口。'),
            ('「书可以晚点还。夹在里面的纸，别折了。」','先核对残片编号，再给她时间读日记。收到晚餐私信要及时回应，两种选择都行。'),
            ('「照片里的人都在看镜头。镜头后面的人呢？」','先听对方读到哪段，再回应。有人领走围巾，先核对委托变化再继续对话。'),
            ('「今天这锅，有人说像昨天的。你替我尝尝？」','一桌人来时逐个核对编号，发餐后让她自己吃。忙完再看蜂蜜、冰块和蛋糕进度。'),
            ('「请按顺序说你亲眼见到的事。」','先让当事人讲完，再核对任务记录。评分私下登记。点评只讲全岛见闻，别揭开谜底。')
        ][j])
        def link(label,page):
            return dict(text=label,color='dark_aqua',underlined=True,click_event=dict(action='change_page',page=page))
        # Index by generated page order, including role-specific branches.
        count=len(pages)
        pages[0]['extra'].append(link('\n办事目录',count+1))
        pages[0]['extra'].append(link('  值班速查',count-(2 if j<4 else 1)))
        for start in range(1,count,9):
            items=[tx('办事目录 · '+str(1+start//9)+'\n\n','dark_red')]
            for k in range(start,min(start+9,count)):
                heading=pages[k]['extra'][0]['text'].strip()
                items.append(link(heading+'\n',k+1))
            items.append(link('首页',1))
            if start>1:items.append(link('  上页',len(pages)))
            if start+9<count:items.append(link('  下页',len(pages)+2))
            pages.append(dict(text='',extra=items))
        data=dict(title=name+' · 角色守则',author='魔女岛管理处',resolved=True,pages=pages)
        fn(f'staff/book{i}',f'execute unless items entity @s inventory.* written_book[custom_data~{{wi_role:{i}}}] unless items entity @s hotbar.* written_book[custom_data~{{wi_role:{i}}}] unless items entity @s weapon.offhand written_book[custom_data~{{wi_role:{i}}}] run give @s written_book[custom_data={{wi_role:{i}}},written_book_content={js(data)}]',note('你扮演'+name+'。请右键阅读角色守则。'))
