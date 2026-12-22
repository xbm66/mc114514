# The companion pack enables the twelve-person lobby. Plain skill test worlds remain standalone.
staff=['阿基维利','橘雪莉','溯源','小白米','典狱长']
roles=[f'预备魔女 0{i}' for i in range(1,8)]+staff
fn('hall/tick','scoreboard players set #hall wi.sys 1',
   'execute if score #started wi.sys matches 1 in minecraft:overworld run function wi:hall/open_rooms',
   'execute in minecraft:overworld as @a[tag=!wi.arrived,tag=!wi.bot,gamemode=!spectator] run function wi:hall/arrive',
   'execute in minecraft:overworld if loaded 40 109 -10 if block 40 109 -7 minecraft:repeater run setblock 40 109 -7 air',
   'execute in minecraft:overworld run function wi:hall/locks')
fn('hall/arrive','tp @s 40.5 108 -16.5 0 0','tag @s add wi.arrived',
    note('身份簿右键书写，潜行右键选角。可选七名预备魔女、四名工作人员或典狱长。','aqua'),
    note('十二人在线且准备完成后，按墙上的石按钮全员开局。'))
put('data/wi/advancement/hall_button.json',dict(criteria=dict(press=dict(trigger='minecraft:default_block_use',conditions=dict(
    location=[dict(condition='minecraft:location_check',predicate=dict(dimension='minecraft:overworld',
    position={axis:dict(min=v,max=v+0.99) for axis,v in zip('xyz',(40,109,-10))},block=dict(blocks='minecraft:stone_button')))]))),
    rewards=dict(function='wi:hall/press')))
fn('hall/press','advancement revoke @s only wi:hall_button',
   'execute unless entity @s[tag=wi.arrived,tag=!wi.out,gamemode=!spectator] run return 0',
   'execute if score #started wi.sys matches 1 run return 0',
   'execute unless entity @s[tag=wi.waiting] run return run function wi:sheet/open',
   'function wi:hall/start')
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
   note('潜行右键可查看名单或重选。十二人到齐后按墙上的石按钮。'))
fn('hall/wait','execute if score @s wi matches 270 run return run function wi:hall/withdraw',
   'execute if score @s wi matches 271 run return run function wi:hall/list',
   [f'execute if score @s wi.seat matches {i} run dialog show @s wi:wait{i}' for i in range(1,13)])
for i,name in enumerate(roles,1):
    dialog(f'wait{i}','已准备  /  '+name,['十二人齐备后按大厅按钮统一入岛。','身份介绍和玩法指引将在开局时发放。'],[('查看就绪名单',271),('取消准备并重选',270)])
fn('hall/withdraw',
   [f'execute if score @s wi.seat matches {8+i} run scoreboard players set #staff{i} wi.sys 0' for i in range(5)],
   [f'execute if score @s wi.pick matches {i} run scoreboard players set #p{i} wi.sys 0' for i in range(1,14)],
   'function wi:release')
roster='@a[tag=wi.waiting,tag=!wi.bot,tag=!wi.out,gamemode=!spectator,scores={wi.ready=1,wi.seat=1..12}]'
def members(i):return roster.replace('wi.seat=1..12',f'wi.seat={i}')
fn('hall/list',[say(tx(name+'  ','gold'),{'selector':members(i)}) for i,name in enumerate(roles,1)])
fn('hall/start','execute if score #started wi.sys matches 1 run return 0',
   'scoreboard players set #ok wi.sys 1',
   [f'execute store result score #count{i} wi.sys if entity {members(i)}' for i in range(1,13)],
   [f'execute unless score #count{i} wi.sys matches 1 run scoreboard players set #ok wi.sys 0' for i in range(1,13)],
   [f'execute if score #count{i} wi.sys matches 0 run tellraw @a '+js(tx('未就绪 · '+n,'yellow')) for i,n in enumerate(roles,1)],
   [f'execute if score #count{i} wi.sys matches 2.. run tellraw @a '+js(tx('身份重复 · '+n,'red')) for i,n in enumerate(roles,1)],
   'execute unless score #ok wi.sys matches 1 run return 0',
   [f'execute unless entity {members(i).replace("wi.seat="+str(i),"wi.seat="+str(i)+",wi.slot="+str(i)+",wi.pick=1..13")} run return run tellraw @a {{"text":"玩家车卡异常，请重新选角。"}}' for i in range(1,8)],
   [f'execute store result score #magic{i} wi.sys if entity {roster.replace("wi.seat=1..12","wi.seat=1..7,wi.pick="+str(i))}' for i in range(1,14)],
   [f'execute if score #magic{i} wi.sys matches 2.. run return run tellraw @a {{"text":"魔法重复，请重新选择。"}}' for i in range(1,14)],
   'scoreboard players set #started wi.sys 1','function wi:warden/start',
   f'execute as {roster} at @s run function wi:hall/enter')
fn('hall/enter','execute unless score #started wi.sys matches 1 run return 0',
   'execute unless entity @s[tag=wi.waiting] run return 0','tag @s remove wi.waiting','dialog clear @s',
   'execute if score @s wi.seat matches 8..12 run return run function wi:staff/activate',
   'function wi:activate',
   [f'execute if score @s wi.slot matches {i} in minecraft:overworld run tp @s -33.5 108 {-8*i-2.5} -90 0\nexecute if score @s wi.slot matches {i} in minecraft:overworld run spawnpoint @s -34 108 {-8*i-3}' for i in range(1,8)],
   'title @s subtitle {"text":"今天，走廊里没有钥匙声。","color":"aqua"}',
   'title @s title {"text":"毕业评估 · 第一天","color":"white"}',
   note('打开《入岛手册》，看看床头便条。','aqua'))
# Only the copper bars of the seven starting cells. Never cut through detention doors.
fn('hall/open_rooms',[f'execute unless score #bars{k} wi.sys matches 1 if loaded -32 108 {-8*k-3} run function wi:hall/door{k}' for k in range(1,8)])
for k in range(1,8):
    z=-8*k-3
    fn(f'hall/door{k}',[f'fill -32 108 {z-1} -32 110 {z+1} air replace minecraft:{mat}' for mat in ('waxed_exposed_copper_bars','waxed_copper_bars')],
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
fn('staff/activate','tag @s add wi.staff','execute if score @s wi.seat matches 8..11 run tag @s add wi.actor',
   [f'execute if score @s wi.seat matches {n} run tag @s add wi.n{n}' for n in range(8,12)],
   'execute if score @s wi.seat matches 12 run tag @s add wi.dm',
   'function wi:staff/info','function wi:quest/tool',
   [f'execute if score @s wi.seat matches {i} in minecraft:overworld run tp @s {x+.5} 125 {z+.5} {yaw} 0'
    for i,(x,z,yaw) in enumerate([(-15,-40,90),(12,-45,0),(17,-22,0),(-30,5,90),(-9,-20,90)],8)],
   note('主手持专属道具右键或输入 /trigger wi 打开任务台。','aqua'))
fn('staff/info',[f'execute if score @s wi.seat matches {n} run function wi:staff/book{n}' for n in range(8,13)])
fn('staff/clear','execute if entity @s[tag=wi.dm] run function wi:warden/restore','clear @s carrot_on_a_stick[custom_data~{wi_desk:1b}]',[f'tag @s remove wi.n{i}' for i in range(8,12)],'tag @s remove wi.dm','tag @s remove wi.staff','tag @s remove wi.actor')
briefs=[
('典狱长秘书','你记不起自己来岛前的事。\n你在替典狱长整理档案，\n也在找自己的记忆。','先去确认七个人是否安全。\n有人问起旧事，可以请她\n去找雪莉和溯源核对。','收到记忆碎片，记下编号。\n按主持人给出的进度恢复\n记忆，不提前揭开谜底。'),
('档案员','你记得图书馆的每份档案。\n有些记录你宁愿忘掉，\n尤其是姐姐最后那次任务。','请来访者帮忙找散页。\n先问她在哪里捡到的，\n再核对页码和缺口。','遇到溯源的消息时，先问\n对方手里有什么证据。\n关键情报等主持人确认。'),
('摄影师','你曾参加特别行动小组。\n那天以后，你更习惯躲在\n镜头后面观察别人。','请来访者留意唱片机。\n让她复述听见的声音，\n替你把录音按顺序排好。','有人提起雪莉的姐姐时，\n先承认你认识她。等证据\n齐备，再请求当面解释。'),
('厨娘','你喜欢看大家吃完饭后\n还要再来一碗的样子。\n嘴上可别承认。','请来访者找食谱和食材。\n记下谁送来了什么，\n把做好的食物分给大家。','有人想做蛋糕时，邀请她\n找同伴一起准备聚餐。\n特殊奖励由主持人确认。'),
('评估主持人','你负责维持岛上的秩序，\n观察七名预备魔女能否\n安全回到岛外。','与四名工作人员核对进度。\n前两晚可决定是否开会，\n第三晚召开最终评估。','主手持评审印右键，\n或输入 /trigger wi。\n进入主持台核对档案。\n角色不授予管理权限。')]
for i,(name,(job,bio,goal,cue)) in enumerate(zip(staff,briefs),8):
    data=dict(title=name+' · 身份与玩法',author='魔女岛管理处',resolved=True,
        pages=[dict(text='',extra=[tx(name+' · '+job+'\n\n','dark_red'),tx(bio+'\n\n请保管好你的角色册。','black')]),
        dict(text='',extra=[tx('开局行动\n\n','dark_red'),tx(goal+'\n\n'+cue,'black')])])
    fn(f'staff/book{i}',f'execute unless items entity @s inventory.* written_book[custom_data~{{wi_role:{i}}}] unless items entity @s hotbar.* written_book[custom_data~{{wi_role:{i}}}] unless items entity @s weapon.offhand written_book[custom_data~{{wi_role:{i}}}] run give @s written_book[custom_data={{wi_role:{i}}},written_book_content={js(data)}]',note('你扮演'+name+'。请右键阅读角色册。'))
