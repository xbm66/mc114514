"""Role-scoped controls. All buttons pass through wi:route and the server guard."""
def public(text,color='gold'):
    return 'tellraw @a '+js(tx('典狱长 · '+text,color))
def shared(key):
    return {'score':{'name':'#'+key,'objective':'wi.sys'},'color':'aqua'}
def act(key,cmd):
    return f'execute if score @s wi matches {key} run return run '+cmd
def jump(key,name):
    return act(key,'function wi:warden/'+name)

# Phases: 1 daytime freedom, 2 night rest, 3 evaluation meeting, 4 final review closed.
# #remain counts the current phase; #rate is 1 or 2; #pause freezes the phase clock.
# #announced: 0 not yet, 1 two-minute notice running, 2 ready, 3 meeting already held tonight.
# #notice is the remaining seconds of the notice; #ending is the last ending shown.
CLEAR='execute if entity @s run dialog clear @s'
def stopclose(test,msg):
    return [f'execute {test} run '+CLEAR,stop(test,msg)]
fn('warden/start',[f'scoreboard players set #joined{i} wi.sys 0' for i in range(1,13)],'scoreboard players set #autoMeet wi.sys 0','function wi:brew/roll','scoreboard players set #credits wi.sys 0','scoreboard players set #sealed wi.sys 0','execute in minecraft:overworld run function wi:hall/open_rooms','function wi:kitchen/reset','function wi:duo/reset','function wi:aj/reset','function wi:final/reset','scoreboard players set #rate wi.sys 1','scoreboard players set #pause wi.sys 0',
   'scoreboard players set #phase wi.sys 1','scoreboard players set #remain wi.sys 1800',
   'scoreboard players set #notice wi.sys 0','scoreboard players set #announced wi.sys 0',
   'scoreboard players set #ending wi.sys 0','data remove storage wi:review jobs','data remove storage wi:review history','time set day')
# Emergency controls for the server operator. No triggers or student permissions.
fn('warden/backup','execute if entity @a[tag=wi.dm,tag=!wi.bot] run return 0',
   'execute unless score #started wi.sys matches 1 run return 0',
   'execute if score #phase wi.sys matches 1 run return run scoreboard players set #pause wi.sys 0',
   'execute unless score #day wi.sys matches 3 run return 0',
   'execute if score #phase wi.sys matches 2 if score #announced wi.sys matches 0 run return run function wi:warden/announce',
   'execute if score #phase wi.sys matches 2 if score #announced wi.sys matches 2 run return run function wi:warden/meet',
   'execute if score #phase wi.sys matches 3 run return run function wi:warden/final',
   'execute unless score #phase wi.sys matches 4 run return 0',
   'execute if score #ending wi.sys matches 1.. run return 0',
   'function wi:final/audit',
   [f'execute if score #recommended wi.sys matches {k} run return run function wi:ending/yes{i}' for k,i in [(3,2),(6,5),(7,6),(10,8)]])
fn('warden/auto','execute if score #phase wi.sys matches 2 run return run function wi:warden/backup',
   'execute if score #phase wi.sys matches 3 run scoreboard players add #autoMeet wi.sys 1',
   'execute if score #phase wi.sys matches 3 if score #autoMeet wi.sys matches 1 run '+public('典狱长空缺 · 两分钟后按本局记录自动评审。','gold'),
   'execute if score #phase wi.sys matches 3 if score #autoMeet wi.sys matches 120.. run return run function wi:warden/backup',
   'execute if score #phase wi.sys matches 4 unless score #reveal wi.sys matches 1.. run function wi:warden/backup')
fn('warden/tick','execute unless score #phase wi.sys matches 1..2 run return 0',
   'execute if score #phase wi.sys matches 2 if score #day wi.sys matches 1..2 run return run function wi:warden/curfew',
   'execute if score #phase wi.sys matches 2 run function wi:warden/rest',
   'execute if score #phase wi.sys matches 2 if score #announced wi.sys matches 1 if score #notice wi.sys matches 1.. run function wi:warden/notice',
   'execute if score #pause wi.sys matches 1 run return 0',
   'scoreboard players set #pace wi.sys 1',
   'execute if score #phase wi.sys matches 1 if score #festival wi.sys matches 4 store result score #pace wi.sys run random value 0..2',
   'scoreboard players operation #pace wi.sys *= #rate wi.sys',
   'scoreboard players operation #remain wi.sys -= #pace wi.sys',
   'execute if score #remain wi.sys matches ..-1 run scoreboard players set #remain wi.sys 0',
   'execute if score #phase wi.sys matches 1 if score #remain wi.sys matches 0 run return run function wi:warden/night')
fn('warden/notice','scoreboard players remove #notice wi.sys 1',
   'execute if score #notice wi.sys matches ..0 run scoreboard players set #notice wi.sys 0',
   'execute if score #notice wi.sys matches 0 run scoreboard players set #announced wi.sys 2',
   'execute if score #notice wi.sys matches 0 run tellraw @a[tag=wi.dm] '+js(tx('两分钟公告已满，可以开始评估。','gold')))
fn('warden/night','scoreboard players set #festival wi.sys 0','scoreboard players set #news wi.sys 0','scoreboard players set #phase wi.sys 2','scoreboard players set #rate wi.sys 1','scoreboard players set #pause wi.sys 0',
   'scoreboard players set #remain wi.sys 300','scoreboard players set #notice wi.sys 0','scoreboard players set #announced wi.sys 0',
   'time set night','execute if score #day wi.sys matches 1..2 run return run function wi:warden/call',
   public('第三晚 · 必须进行最终评估。请典狱长提前两分钟发布公告。','gold'),
   'execute in minecraft:overworld as @a[tag=wi.player,tag=!wi.out,gamemode=!spectator] run function wi:warden/to_cell')
def detention(i):
    x=1 if i%2 else 10
    return (x+.5,-67-8*((i-1)//2)+.5,-90 if x==1 else 90)
fn('warden/to_cell',[
   item for i in range(1,8) for item in (
     f'execute if score @s wi.slot matches {i} if entity @s[tag=wi.blocked] in minecraft:overworld run tp @s {detention(i)[0]} 108 {detention(i)[1]} {detention(i)[2]} 0',
     f'execute if score @s wi.room matches {i} unless entity @s[tag=wi.blocked] in minecraft:overworld run tp @s -33.5 108 {-8*i-2.5} -90 0')])
fn('warden/rest',[
   item for i in range(1,8) for item in (
     f'execute in minecraft:overworld as @a[tag=wi.player,tag=!wi.out,gamemode=!spectator,tag=wi.blocked,scores={{wi.slot={i}}}] at @s positioned {detention(i)[0]} 108 {detention(i)[1]} unless entity @s[distance=..6] run tp @s {detention(i)[0]} 108 {detention(i)[1]} {detention(i)[2]} 0',
     f'execute in minecraft:overworld as @a[tag=wi.player,tag=!wi.out,gamemode=!spectator,tag=!wi.blocked,scores={{wi.room={i}}}] at @s positioned -33.5 108 {-8*i-2.5} unless entity @s[distance=..6] run tp @s -33.5 108 {-8*i-2.5} -90 0')])
# Nightly attendance belongs to the student, even when three share one room.
students='@a[tag=wi.player,tag=!wi.bot,tag=!wi.out,tag=!wi.blocked,gamemode=!spectator,scores={wi.room=1..7}]'
def inside(i):
    return f'@s[x=-39,y=108,z={-8*i-6},dx=5,dy=4,dz=6]'
fn('warden/call','scoreboard players set #remain wi.sys 120','scoreboard players set #sealed wi.sys 0','execute in minecraft:overworld run function wi:hall/open_rooms',
   public('晚间点名 · 2 分钟内回到自己的牢房并留到关门。关门后休息 1 分钟。'),
   f'execute as {students} run function wi:warden/remind')
fn('warden/remind',say(tx('你的牢房 · 0','gold'),score('wi.room'),tx(' 号，地下 Y108。距关门 '),shared('remain'),tx(' 秒。请留在房内等候熄灯。')))
fn('warden/scan','execute unless score #remain wi.sys matches ..0 run return 0',[f'execute in minecraft:overworld as {students} if score @s wi.room matches {i} unless score @s wi.checked = #day wi.sys if entity {inside(i)} run function wi:warden/check' for i in range(1,8)])
fn('warden/check','scoreboard players operation @s wi.checked = #day wi.sys',[f'execute if score #day wi.sys matches {d} run function wi:grade/night{d}' for d in (1,2)],
   say(tx('按时归寝 · 0','green'),score('wi.room'),tx(' 号牢房。请留在房内休息。','green')))
fn('warden/curfew','execute if score #sealed wi.sys matches 1 run return run function wi:warden/sleep',
   'scoreboard players remove #remain wi.sys 1',
   [f'execute if score #remain wi.sys matches {sec} as {students} unless score @s wi.checked = #day wi.sys run function wi:warden/remind' for sec in (60,30,10)],
   'execute if score #remain wi.sys matches ..0 run function wi:warden/seal')
fn('warden/seal','function wi:warden/scan',f'execute as {students} unless score @s wi.checked = #day wi.sys run function wi:warden/late',
   'scoreboard players set #sealed wi.sys 1','scoreboard players set #remain wi.sys 60',
   'function wi:warden/stay','execute in minecraft:overworld run function wi:hall/close_rooms',
   public('牢门已关。休息 60 秒后自动开门，迎接新的一天。'))
fn('warden/late','function wi:grade/late',note('未按时回房，已通知典狱长。','red'),
   'tellraw @a[tag=wi.dm] '+js(['',tx('未按时回房 · ','red'),{'selector':'@s'},tx('  身份 0'),score('wi.seat'),tx('  牢房 0'),score('wi.room')]))
fn('warden/stay',[f'execute in minecraft:overworld as {students} if score @s wi.room matches {i} unless entity {inside(i)} run function wi:warden/to_cell' for i in range(1,8)])
fn('warden/sleep','function wi:warden/stay','scoreboard players remove #remain wi.sys 1',
   'execute if score #remain wi.sys matches ..0 run function wi:warden/dawn')
fn('warden/roll',CLEAR,stop('unless score #sealed wi.sys matches 1','关门时才核对归寝名单。'),note('本晚回房记录 · 免点名者及离线者不列出。'),
   [f'execute as {students} {cond} score @s wi.checked = #day wi.sys run tellraw @a[tag=wi.dm] '+js(['',tx(label,color),{'selector':'@s'},tx('  牢房 0'),score('wi.room')]) for cond,label,color in [('if','按时归寝 · ','green'),('unless','未按时归寝 · ','yellow')]])
fn('warden/dawn',stop('if score #day wi.sys matches 3..','第三晚必须召开最终评估，夜色才会退去。'),
   'scoreboard players set #sealed wi.sys 0','execute in minecraft:overworld run function wi:hall/open_rooms','function wi:morning',
   'scoreboard players set #phase wi.sys 1','scoreboard players set #pause wi.sys 0','scoreboard players set #rate wi.sys 1',
   'scoreboard players set #notice wi.sys 0','scoreboard players set #announced wi.sys 0',
   'scoreboard players set #remain wi.sys 1500',
   'execute if score #day wi.sys matches 3 run scoreboard players set #remain wi.sys 1200',
   'scoreboard players set @a[tag=wi.player] wi.ruling 0','time set day',public('新的一天开始，恢复探索。','aqua'))
fn('warden/endday',*stopclose('unless score #phase wi.sys matches 1','当前不是白天活动时间。'),
   CLEAR,'function wi:warden/night')
fn('warden/announce',*stopclose('unless score #day wi.sys matches 3','仅第三晚开放最终评估。'),*stopclose('unless score #phase wi.sys matches 2','只有在夜晚才能发布评估公告。'),
   *stopclose('unless score #announced wi.sys matches 0','今晚已经发布过评估公告。'),
   'scoreboard players set #announced wi.sys 1','scoreboard players set #notice wi.sys 120',
   'scoreboard players set #pause wi.sys 1',
   public('【评估公告】今晚将召开评估会议，请各位做好准备。两分钟后开始。','yellow'),CLEAR)
fn('warden/meet',*stopclose('unless score #day wi.sys matches 3','仅第三晚开放最终评估。'),*stopclose('unless score #phase wi.sys matches 2','只能在夜晚开始评估。'),
   *stopclose('unless score #announced wi.sys matches 2','请先发布评估公告，并等待满两分钟。'),
   'scoreboard players set #phase wi.sys 3','scoreboard players set #pause wi.sys 1','scoreboard players set #announced wi.sys 3',
   'scoreboard players set @a[tag=wi.player] wi.ruling 0','scoreboard players set @a[tag=wi.player] wi.gfree 0',CLEAR,'function wi:warden/gather',
   'execute if score #day wi.sys matches 3 run '+public('最终评估开始，请听典狱长安排。','gold'))
fn('warden/gather',[f'execute as @a[tag=!wi.waiting,tag=!wi.draft,tag=!wi.bot,tag=!wi.out,scores={{wi.seat={s}}}] run tp @s {o}' for s,o in enumerate(
   ['^-2 ^ ^2','^-1 ^ ^2','^0 ^ ^2','^1 ^ ^2','^2 ^ ^2','^-2.5 ^ ^3.5','^-1.5 ^ ^3.5','^-0.5 ^ ^3.5','^0.5 ^ ^3.5','^1.5 ^ ^3.5','^2.5 ^ ^3.5'],1)])
# The map's own return button goes indoors to -591 137 176.
end_slots=[(x,z) for z in (175.5,177.5,178.5) for x in (-594.5,-592.5,-590.5,-588.5)]
fn('warden/endseat','execute if entity @s[gamemode=spectator] run spectate',
   [f'execute if score @s wi.seat matches {seat} in minecraft:overworld run tp @s {x} 137 {z} 180 0'
    for seat,(x,z) in enumerate(end_slots,1)],
   'execute if entity @s[tag=wi.fallen] run gamemode adventure @s',
   'execute if entity @s[tag=wi.fallen] run tag @s remove wi.watch',
   'scoreboard players set @s wi.arrivedEnd 1')
fn('warden/endgather','execute as @a[tag=!wi.waiting,tag=!wi.draft,tag=!wi.bot,scores={wi.seat=1..12}] unless entity @s[nbt={Health:0.0f}] run function wi:warden/endseat')
fn('warden/endmeet',*stopclose('unless score #phase wi.sys matches 3','当前没有进行中的评估会议。'),
   *stopclose('unless score #day wi.sys matches 3','仅第三晚开放最终评估。'),
   *stopclose('unless data storage wi:review epilogue','请在主持台填写典狱长点评。'),
   *stopclose('if entity @a[tag=wi.player,tag=!wi.bot,tag=!wi.out,gamemode=!spectator,scores={wi.seat=1..7,wi.gfree=0}]','还有学生未评，请打开评分总览。可给 0 分。'),
   'function wi:warden/final')
fn('warden/final','execute unless score #day wi.sys matches 3 run return 0','execute unless score #phase wi.sys matches 3 run return 0',
   'execute as @a[tag=wi.player,tag=!wi.bot] run function wi:grade/settle','function wi:dusk','scoreboard players set #phase wi.sys 4','scoreboard players set #pause wi.sys 1',
   'scoreboard players set #rate wi.sys 1','scoreboard players set #notice wi.sys 0','scoreboard players set #announced wi.sys 0',
   CLEAR,'function wi:final/freeze','function wi:warden/endgather',public('最终评估结束。请所有人回到结束屋，等待结局公布。','gold'))
for ready in (False,True):
    dialog('warden_again' if ready else 'warden','典狱长 · 主持台',['评分与档案仅你可见。主持操作不授予 OP。','观战时输入 /trigger wi 返回此处。','按 Esc 关闭本窗口。'],
       [('七人档案与任务',401),('在线概览',402),('日程与评估',403),('巡场与天气',404),
        ('广播',405),('评分总览',408),('评审记录',407),('毕业核验',600),('典狱长点评',429),('共同进度',331),('补领评审印',330),('当前日程',406)]+([('重开本局',409)] if ready else []),after='none',back=None)
can_restart='if score #started wi.sys matches 1 if score #phase wi.sys matches 4 if score #ending wi.sys matches 1.. if score #credits wi.sys matches 0 unless score #reveal wi.sys matches 1.. unless score #loopwait wi.sys matches 1.. unless score #restarting wi.sys matches 1'
fn('warden/again',f'execute {can_restart} unless entity @a[tag=wi.dm] run scoreboard players set #restarting wi.sys 1')
fn('warden/home','scoreboard players set @s wi.dmconfirm 0',f'execute {can_restart} run return run dialog show @s wi:warden_again','dialog show @s wi:warden')
dialog('restart','确认重开本局？',['本局记录、所有人的背包和末影箱将清空。','地图恢复开局状态，全员回热气球重新选角。','无法撤销。需要复盘请先取消。'],[('确认重开',459),('取消，继续复盘',400)],after='none',back=400)
fn('replay/ask',f'execute {can_restart} run return run function wi:replay/prompt',CLEAR,note('请等结局和尾声完整播放。'))
fn('replay/prompt','scoreboard players set @s wi.dmconfirm 409','dialog show @s wi:restart')
fn('replay/confirm',CLEAR,stop('unless score @s wi.dmconfirm matches 409','请从主持台重新确认。'),'scoreboard players set @s wi.dmconfirm 0',
   f'execute {can_restart} run scoreboard players set #restarting wi.sys 1')
fn('replay/hold','dialog clear @a','gamemode spectator @a[tag=!wi.bot]','tellraw @a '+js(tx('正在复原魔女岛。请稍候，完成后将自动返回热气球。','aqua')))
fn('replay/failed','scoreboard players set #restarting wi.sys 0','gamemode adventure @a[tag=wi.dm]',
   'tellraw @a '+js(tx('复原未完成。请检查存档中的 wi-start.nbt 和服务器日志，典狱长可重新尝试。','red')))
fn('replay/fresh','execute if entity @s[gamemode=spectator] run spectate','gamemode adventure @s','function wi:init','clear @s','effect clear @s',
   'tag @s remove wi.cardgiven','tag @s remove wi.watch','tag @s add wi.op_fresh','title @s reset',
   'execute in minecraft:overworld run spawnpoint @s 131 125 -42','execute in minecraft:overworld run function wi:hall/arrive','function wi:sheet/book')
fn('replay/finish','function wi:reset','data remove storage wi:map jail','data remove storage wi:map ward','data remove storage wi:screen flags','function wi:final/reset','function wi:hall/new_rooms',
   [f'scoreboard players set #{key} wi.sys 0' for key in ['ending','credits','announced','notice','remain','eligible','complete','restarting','tick','done','secs']+[f'quest{i}' for i in range(4)]],
   [f'data remove storage wi:review {k}' for k in ['history']+[f'seat{i}' for i in range(1,8)]+[f'day{i}' for i in range(1,4)]],
   [f'data remove storage wi:mem {k}' for k in ['cap','death','loc','sample','snap']],
   'scoreboard players set #rate wi.sys 1','weather clear','time set day','scoreboard players operation #restartRound wi.sys = #round wi.sys',
   'execute as @a[tag=!wi.bot] unless entity @s[nbt={Health:0.0f}] at @s run function wi:replay/fresh','scoreboard players set @a[nbt={Health:0.0f}] wi.epoch 0','tellraw @a '+js(tx('新一轮已准备好。请重新登记角色，准备好后按进入监狱。','green')))
put('data/wi/dialog/epilogue.json',dict(type='minecraft:multi_action',pause=False,columns=2,after_action='close',
   title=tx('特别终章 · 典狱长点评','gold'),
   body=[dict(type='minecraft:plain_message',contents=tx('第三天会议结束时定稿，结局和尾声之后全岛可见。请勿点名或揭示幕后身份、能力。','gray'),width=300)],
   inputs=[dict(type='minecraft:text',key='line',label=tx('新点评 · 保存会替换旧稿，最多 180 字','aqua'),width=300,label_visible=True,initial='',max_length=180)],
   actions=[dict(label=tx('保存点评','green'),width=143,action=dict(type='minecraft:dynamic/run_command',template='/wi_epilogue $(line)')),
            dict(label=tx('撤回原稿','red'),width=143,action=dict(type='minecraft:run_command',command='/trigger wi set 444')),
            dict(label=tx('返回主持台','gray'),width=143,action=dict(type='minecraft:run_command',command='/trigger wi set 400'))]))
meeting=[*stopclose('unless score #day wi.sys matches 3','仅第三天开会时可写点评。'),
         *stopclose('unless score #phase wi.sys matches 3','请在开始评估后、结束评估前写点评。')]
fn('warden/epilogue',
   'execute if data storage wi:review published run return run function wi:final/verdict_read',
   meeting,'execute if data storage wi:review epilogue run tellraw @s '+js(['',tx('当前稿 · ','gold'),dict(nbt='epilogue',storage='wi:review',interpret=False)]),
   'dialog show @s wi:epilogue')
fn('warden/withdraw',meeting,'data remove storage wi:review epilogue',CLEAR,note('点评已撤回，本局将跳过特别终章。'))
fn('replay/count','scoreboard players remove #credits wi.sys 1',
   'execute if score #credits wi.sys matches 0 unless score #loopwait wi.sys matches 1.. if score #ending wi.sys matches 1.. if data storage wi:review epilogue unless data storage wi:review published run function wi:final/verdict_publish',
   'execute if score #credits wi.sys matches 0 unless score #loopwait wi.sys matches 1.. run tellraw @a[tag=wi.dm] '+js(['',tx('结局播放完毕。复盘后可从主持台重开。','gold'),btn(' 打开主持台',400)]))
dialog('rollcall','日程与回房点名',['前两晚不召开评估。2 分钟内返回本人牢房并留到关门。','到时关门休息 60 秒，次日自动开门。计时调整仅限白天。'],
       [('查看剩余时间',406),('查看回房点名',420),('暂停计时',421),('恢复常速',422),('两倍计时',423),('延长五分钟',424),('结束当天活动',425),('返回',400)],after='none',back=400)
dialog('agenda','日程与评估',['探索时间依次为 30、25、20 分钟。','夜晚回牢房休息；评估只能在夜晚、公告满两分钟后开始。','公告与评估期间计时暂停，不会占用当天时间。'],
       [('查看剩余时间',406),('暂停计时',421),('恢复常速',422),('两倍计时',423),
        ('延长五分钟',424),('结束当天活动',425),('发布评估公告',426),('开始评估',428),('典狱长点评',429),('结束评估',427),('返回',400)],after='none',back=400)
dialog('patrol','巡场',['观战结束后返回中庭大厅。','白天点「夜晚」会直接结束当天活动。','夜晚与评估中不能用「白昼」。'],[('开启飞行',430),('关闭飞行',431),('隐身',432),('现身',433),
       ('进入观战',434),('返回大厅',435),('晴天',436),('下雨',437),('白昼',438),('夜晚',439),('返回',400)],after='none',back=400)
messages=['请到中庭大厅集合。','探索时间还剩最后五分钟。','请暂时停手，等待主持人说明。','可以继续自由探索。']
dialog('broadcast','全岛广播',['点击后立即向全岛发送。'],[(t,440+i) for i,t in enumerate(messages)]+[('返回',400)],1,after='none',back=400)
fn('warden/status',say(tx('第 '),shared('day'),tx(' 天 · 剩余 '),shared('remain'),tx(' 秒 · 倍率 × '),shared('rate')),
   [f'execute if score #phase wi.sys matches {i} run '+note(t,'aqua') for i,t in enumerate(['白天 · 自由探索','夜晚','评估会议进行中','最终评估已结束'],1)],
   'execute if score #phase wi.sys matches 2 if score #day wi.sys matches 1..2 if score #sealed wi.sys matches 0 run '+note('自行回房 · 倒计时结束关门。'),
   'execute if score #sealed wi.sys matches 1 run '+note('已关门 · 倒计时结束自动天亮。'),
   'execute if score #pause wi.sys matches 1 run '+note('计时已暂停。','gray'),
   'execute if score #day wi.sys matches 3 if score #phase wi.sys matches 2 if score #announced wi.sys matches 0 run '+note('评估公告：未发布。','gray'),
   'execute if score #phase wi.sys matches 2 if score #announced wi.sys matches 1 run '+say(tx('评估公告倒计时 '),shared('notice'),tx(' 秒。','gold')),
   'execute if score #phase wi.sys matches 2 if score #announced wi.sys matches 2 run '+note('两分钟公告已满，可以开始评估。','green'),
   'execute if score #phase wi.sys matches 2 if score #announced wi.sys matches 3 run '+note('本晚评估已召开。','gray'),
   'execute if score #day wi.sys matches 3 if score #phase wi.sys matches 2 if score #remain wi.sys matches 0 run '+note('第三晚必须召开最终评估，夜色才会退去。','yellow'),
   CLEAR)
fn('warden/daylight',*stopclose('if score #phase wi.sys matches 2..3','夜晚与评估阶段不能直接改成白天。'),'time set day',CLEAR)
fn('warden/nightfall','execute if score #phase wi.sys matches 1 run return run function wi:warden/enter_night','time set night',CLEAR)
fn('warden/enter_night',CLEAR,'function wi:warden/night')
fn('warden/restore','tag @s remove wi.patrol','effect clear @s invisibility',
   'execute if entity @s[tag=wi.watch] run gamemode adventure @s','tag @s remove wi.watch')
fn('warden/back',stop('if entity @s[tag=wi.fallen] unless score #phase wi.sys matches 4','观战期间仍可通过主持台管理流程。'),'function wi:warden/restore','execute in minecraft:overworld run tp @s -8.5 125 -19.5 90 0',CLEAR)
fn('warden/fly',stop('if score @s wi.broken matches 1','碎印已破坏巡场能力。'),'tag @s add wi.patrol')
fn('warden/watch',stop('if score @s wi.broken matches 1','碎印已破坏巡场能力。'),'tag @s add wi.watch','gamemode spectator @s',note('输入 /trigger wi 打开主持台，点巡场与天气 → 返回大厅。','aqua'),CLEAR)
fn('warden/clock',*stopclose('unless score #phase wi.sys matches 1','当前阶段不能调整探索时间。'),
   'execute if score @s wi matches 424 run scoreboard players add #remain wi.sys 300',
   'execute if score @s wi matches 424 run scoreboard players set #pause wi.sys 0',
   'execute if score @s wi matches 421 run scoreboard players set #pause wi.sys 1',
   'execute if score @s wi matches 422 run scoreboard players set #pause wi.sys 0',
   'execute if score @s wi matches 422 run scoreboard players set #rate wi.sys 1',
   'execute if score @s wi matches 423 run scoreboard players set #pause wi.sys 0',
   'execute if score @s wi matches 423 run scoreboard players set #rate wi.sys 2','function wi:warden/status')
for code,label,warn in [
    (425,'结束当天活动',['进入夜晚休息阶段。','前两晚自行回房点名，第三晚必须最终评估。']),
    (427,'结束评估',['请先评完在线在场学生并填写点评。','第三晚进入结束屋与结局公布。']),
    (428,'开始评估',['开会后锁定任务分，仅可填写终评自由分。','仅在夜晚、公告满两分钟后可以开始。'])]:
    dialog(f'confirm{code}',label,warn,[('确认'+label,code+30),('取消',403)],after='none',back=403)
for code,label,guard in [
    (425,'结束当天活动','unless score #phase wi.sys matches 1'),
    (427,'结束评估','unless score #phase wi.sys matches 3'),
    (428,'开始评估','unless score #phase wi.sys matches 2')]:
    ask=[*stopclose(guard,'当前阶段无法执行。')]
    if code!=425:ask+=stopclose('unless score #day wi.sys matches 3','仅第三晚开放最终评估。')
    if code==428:ask+=stopclose('unless score #announced wi.sys matches 2','请先发布评估公告，并等待满两分钟。')
    ask+=[f'scoreboard players set @s wi.dmconfirm {code}',f'dialog show @s wi:confirm{code}']
    fn(f'warden/ask{code}',*ask)
    yes=[f'execute unless score @s wi.dmconfirm matches {code} run return run '+note('请重新确认操作。','red'),
         'scoreboard players set @s wi.dmconfirm 0',*stopclose(guard,'该阶段已经处理。')]
    if code==428:yes+=stopclose('unless score #announced wi.sys matches 2','请先发布评估公告，并等待满两分钟。')
    yes.append('function wi:warden/'+{425:'endday',427:'endmeet',428:'meet'}[code])
    fn(f'warden/yes{code}',*yes)
for j,t in enumerate(messages):
    fn(f'warden/broadcast{j}',public(t),CLEAR)

personal=[('查看详细档案',411),('前往该玩家',412),('送入禁闭室',413),('解除禁闭',332),
          ('发布通缉',414),('撤销通缉',415),('终评自由分',313),('评分总览',408),('回到任务台',401)]
for i in range(1,8):
    t=participant(i)
    dialog(f'control{i}',f'典狱长 · 0{i} 号管理',['60 分及格。终评自由分仅用于提升已及格学生的成绩。','通缉为公开广播，评分为私密记录。'],personal,after='none',back=300+i)
    file_stats=[('grade','平时分'),('wanted','通缉')]
    show=lambda key:{'score':{'name':t,'objective':'wi.'+key},'color':'aqua'}
    info=[say(tx(f'0{i} 号 · ','gold'),{'selector':t}),
          say(*[c for k,label in file_stats for c in (tx(label+' '),show(k),tx('  '))]),
          say(*[c for k,label in enumerate(staff[:4]) for c in (tx(label+' '),show(f'favor{k}'),tx('  '))]),
          say(*[c for k,label in stats.items() for c in (tx(label+' '),show(k),tx('  '))]),
          f'execute if entity {t.replace("tag=wi.player","tag=wi.player,tag=wi.blocked")} run '+note('禁闭中','red')]
    fn(f'warden/file{i}',info,say(btn('继续管理',410)),CLEAR)
    ops=[act(410,f'dialog show @s wi:control{i}'),stop('unless entity '+t,'该编号离线、未入岛或互换中。'),
         stop('if score #phase wi.sys matches 4','评审已封存。'),jump(411,f'file{i}'),stop('if score #phase wi.sys matches 3 if score @s wi matches 413..415','会议期间暂停处分。'),act(412,'tp @s '+t),f'execute if score @s wi matches 412 run dialog clear @s',
         f'execute if score @s wi matches 413 as {t} unless score @s wi.jailed matches 1 run function wi:grade/jail',
         f'execute if score @s wi matches 414 as {t} unless score @s wi.wanted matches 1 run function wi:grade/want',
         act(413,f'execute as {t} at @s run function wi:jail'),f'execute if score @s wi matches 413 run dialog clear @s']
    for num,state in [(414,1),(415,0)]:
        ops.extend([f'execute if score @s wi matches {num} run scoreboard players set {t} wi.wanted {state}',
                    act(num,'tellraw @a '+js(['',tx(('发布通缉' if state else '撤销通缉')+f' · 0{i} 号 ','red' if state else 'green'),{'selector':t}])),
                    f'execute if score @s wi matches {num} run dialog clear @s'])
    fn(f'warden/person{i}',ops,f'function wi:warden/file{i}')
for i in range(1,8):
    t=participant(i)
    progress=[]
    for j in range(4):
        progress.append(say(tx(staff[j]+' ','gold'),*private_status(t,j)))
        for kind,counter,names in [('daily','today',(arcs[j][6],extras[j][0])),('bond','hearts',(arcs[j][8],extras[j][2]))]:
            active=f'execute if score {t} wi.{kind}{j} matches 1..2 '
            if j==0 and kind=='bond':
                progress.append(active+f'if score {t} wi.raid matches 1 run '+note('好感 · 潜入秘密房间'))
                active+=f'unless score {t} wi.raid matches 1 '
            for k,label in enumerate(names):
                progress.append(active+f'if score {t} wi.{counter}{j} matches {k} run '+note(('日常' if kind=='daily' else '好感')+' · '+label))
        active=f'execute if score {t} wi.task{j} matches 1 '
        branch=[('risk','离岛契约'),('hunt1','击杀溯源'),('hunt2','击杀雪莉'),None][j]
        if branch:
            key,label=branch
            progress.append(active+f'if score {t} wi.{key} matches 1..2 run '+note('委托 · '+label))
            active+=f'unless score {t} wi.{key} matches 1..2 '
        progress.append(active+'run '+note('委托 · '+('接受和好' if j==1 else tasks[j][0])))
        if j==3:progress.append(active+'run '+say(tx('已备料 '),{'score':{'name':t,'objective':'wi.portions'}},tx(' / 6 处')))
    fn(f'quest/progress{i}',CLEAR,stop('unless entity '+t,'该编号离线、出局或互换中。'),
       say(tx(f'0{i} 号 · '),{'selector':t}),note('日常和好感线 0未接 1进行中 2已报告 3已完成。委托 1已接 2核验 3已领。'),
       progress,
       say(btn('返回档案',300+i)))
    for name,label,inputs,command in [
        ('assign','派发自定义任务',[('goal','任务目标和汇报方式',140)],f'/wi_task {i} $(goal)'),
        ('adjust','终评自由分',[('delta','0–10 分，重填覆盖。仅系统及格后计入',2)],f'/wi_reason {i} $(delta)')]:
        backbtn=dict(label=tx('取消','gray'),width=143,action=dict(type='minecraft:run_command',command=f'/trigger wi set {300+i}'))
        put(f'data/wi/dialog/{name}{i}.json',dict(type='minecraft:multi_action',pause=False,columns=2,after_action='close',
            title=tx(f'0{i} 号 · '+label,'light_purple'),
            inputs=[dict(type='minecraft:text',key=k,label=tx(prompt,'aqua'),width=300,label_visible=True,initial='',max_length=length) for k,prompt,length in inputs],
            actions=[dict(label=tx('确认'+label,'green'),width=143,action=dict(type='minecraft:dynamic/run_command',template=command)),backbtn],exit_action=backbtn))

LIMIT=48
def rline(path):
    return ['',tx('第 ','gray'),{'nbt':f'{path}.day','storage':'wi:review'},tx(' 天 · ','gray'),
            {'nbt':f'{path}.seat','storage':'wi:review'},tx(' 号  ','gold'),
            {'nbt':f'{path}.before','storage':'wi:review'},tx(' → ','gray'),{'nbt':f'{path}.after','storage':'wi:review'},
            tx('   理由：','aqua'),{'nbt':f'{path}.reason','storage':'wi:review'},
            tx('   记录：','dark_gray'),{'nbt':f'{path}.by','storage':'wi:review'}]
def rprint(listkey):
    lines=[]
    for idx in range(LIMIT):
        lines.append(f'execute if data storage wi:review {listkey}[{idx}] run '+say(*rline(f'{listkey}[{idx}]')))
    lines.append(stop(f'unless data storage wi:review {listkey}[0]','没有符合条件的评审记录。'))
    lines.append(say(btn('返回评审记录',407)))
    lines.append(CLEAR)
    return lines
dialog('review_home','典狱长 · 评审记录',['任务记录实际分数，终评记录自由分的改填。','新记录排在最前，最多显示 48 条。'],
       [('评分总览',408),('最近记录',480),('按编号查看',481),('按日期查看',482),('清除记录',483),('返回',400)],after='none',back=400)
dialog('review_by_seat','评审记录 · 按编号',['选择要查看的编号。'],[(f'0{i} 号',489+i) for i in range(1,8)]+[('返回',407)],after='none',back=407)
dialog('review_by_day','评审记录 · 按日期',['按游戏日筛选。'],[(f'第 {d} 天',496+d) for d in (1,2,3)]+[('返回',407)],after='none',back=407)
dialog('review_clear','清除评审记录',['只清除评分记录，不会改动任何人的评分。','确认后无法恢复。'],[('确认清除',484),('取消',407)],after='none',back=407)
fn('review/board',CLEAR,'tag @s add wi.op_board')
fn('review/home','dialog show @s wi:review_home')
fn('review/all',*rprint('history'))
for i in range(1,8):
    fn(f'review/seat{i}',*rprint(f'seat{i}'))
for d in (1,2,3):
    fn(f'review/day{d}',*rprint(f'day{d}'))
fn('review/clear',['data remove storage wi:review '+key for key in ['history']+[f'seat{i}' for i in range(1,8)]+[f'day{d}' for d in (1,2,3)]],
   note('评审记录已清除。','green'),'dialog show @s wi:review_home')
endings=[('01 潮汐之外','END 01 · 潮汐之外','海岸线消失了。远处终于出现陆地。','gold'),
         ('02 云层之上','END 02 · 云层之上','云下又出现了那座岛，驾驶舱里的时钟正逆着走。','gold'),
         ('03 延毕 · 明日再见','END 03 · 明日再见','「明天的安排还是和往常一样吗？」「嗯。」','gold'),
         ('04 最后的自由','END 04 · 最后的自由','「监狱所有的门都打开了。广播里再也没有响起点名声。」','gold'),
         ('05 魔女之夜','END 05 · 魔女之夜','岛上只剩下最后一名魔女。','dark_red'),
         ('06 无人缺席的毕业典礼','END 06 · 无人缺席的毕业典礼','「根据第七条，批准本届全体预备魔女正式毕业。」','gold'),
         ('06+ 完美毕业','END 06+ · 第四天的早餐','日历终于翻到了第四天。食堂门口，明天的菜单已经贴好了。','gold'),
         ('钟声再起','钟声再起','钟声再次响起。墙上的日历又是第一天。','red'),
         ('意外放行','意外放行 · 多出来的乘客','船已离岸。码头登记了七张船票，甲板上却有八道影子。','light_purple')]
dialog('ending_home','典狱长 · 公布结局',['最终评估结束后，把本次结局公布给所有人。','选择后需要再次确认。'],
       [(short,460+i) for i,(short,_,_,_) in enumerate(endings)]+[('返回',400)],after='none',back=400)
for idx,(short,full,line,color) in enumerate(endings):
    dialog(f'endconfirm{idx}',full,[line,'确认后立即向全岛公布。'],[('确认公布',470+idx),('取消',408)],after='none',back=408)
    ident=10 if idx==8 else idx+1
    fn(f'ending/ask{idx}',*stopclose('unless score #phase wi.sys matches 4','请在最终评估结束后公布结局。'),f'dialog show @s wi:endconfirm{idx}')
    fn(f'ending/yes{idx}',*stopclose('unless score #phase wi.sys matches 4','请在最终评估结束后公布结局。'),
       stop('if score #ending wi.sys matches 1..','本局结局已经公布。'),stop('if score #reveal wi.sys matches 1..','结局正在公布。'),
       'function wi:final/audit',
       ([stop('unless score #eligible wi.sys matches 1','未通过毕业核验。')] if idx in (5,6,8) else []),
       (['execute if score #finalAJ wi.sys matches 2 run '+CLEAR,'execute if score #finalAJ wi.sys matches 2 run return run function wi:aj/curtain'] if idx in (5,6,8) else []),
       ([stop(f'unless score #recommended wi.sys matches {ident}','本局条件不同，请从毕业核验签署建议结局。')] if idx in (5,6,8) else
        [stop('if score #eligible wi.sys matches 1','已经通过毕业核验，请签署建议结局。')]+([stop('unless score #baked wi.sys matches 1','缺少毕业蛋糕，只能签署延毕。')] if idx!=2 else [])+['function wi:final/loop']),
       CLEAR,'tellraw @a '+js(['',tx('【结局 · '+full+'】','gold'),' ',tx(line,'white')]),
       'scoreboard players set #credits wi.sys 140','title @a times 10 100 30','title @a title '+js(tx(full,color)),'title @a subtitle '+js(tx(line,'gray')),
       'playsound minecraft:block.bell.use master @a ~ ~ ~ 1 1',f'scoreboard players set #ending wi.sys {ident}','execute as @a[tag=wi.player,tag=!wi.bot] run function wi:final/deliver')
fn('ending/menu',*stopclose('unless score #phase wi.sys matches 4','最终评估结束后才能公布结局。'),'dialog show @s wi:ending_home')
fn('warden/input','execute unless entity @s[tag=wi.dm,tag=wi.staff,tag=!wi.out,scores={wi.seat=12}] run return 0',
   'execute unless score #started wi.sys matches 1 run return 0',
   act(459,'function wi:replay/confirm'),
   'execute unless score @s wi matches 455..458 run scoreboard players set @s wi.dmconfirm 0',
   jump(400,'home'),act(409,'function wi:replay/ask'),act(401,'dialog show @s wi:quest_home'),act(402,'function wi:dm'),
   'execute if score @s wi matches 403 if score #day wi.sys matches 1..2 run return run dialog show @s wi:rollcall',act(403,'dialog show @s wi:agenda'),act(404,'dialog show @s wi:patrol'),act(405,'dialog show @s wi:broadcast'),jump(406,'status'),
   act(407,'function wi:review/home'),act(408,'function wi:review/board'),jump(429,'epilogue'),jump(444,'withdraw'),
   act(480,'function wi:review/all'),act(481,'dialog show @s wi:review_by_seat'),act(482,'dialog show @s wi:review_by_day'),
   act(483,'dialog show @s wi:review_clear'),act(484,'function wi:review/clear'),
   [act(489+i,f'function wi:review/seat{i}') for i in range(1,8)],
   [act(496+d,f'function wi:review/day{d}') for d in (1,2,3)],
   'execute if score @s wi matches 420 if score #phase wi.sys matches 2 if score #day wi.sys matches 1..2 run return run function wi:warden/roll',
   'execute if score @s wi matches 420 run return run function wi:warden/status',
   'execute if score @s wi matches 421..424 run return run function wi:warden/clock',
   'execute if score @s wi matches 426 run return run function wi:warden/announce',
   [jump(c,f'ask{c}') for c in (425,427,428)],[jump(c+30,f'yes{c}') for c in (425,427,428)],
   [act(460+i,f'function wi:ending/ask{i}') for i in range(len(endings))],
   [act(470+i,f'function wi:ending/yes{i}') for i in range(len(endings))],
   jump(430,'fly'),act(431,'tag @s remove wi.patrol'),
   act(432,'effect give @s invisibility infinite 0 true'),act(433,'effect clear @s invisibility'),
   jump(434,'watch'),jump(435,'back'),act(436,'weather clear'),act(437,'weather rain'),
   jump(438,'daylight'),jump(439,'nightfall'),
   [act(440+j,f'function wi:warden/broadcast{j}') for j in range(4)],
   [f'execute if score @s wi.targetq matches {i} run return run function wi:warden/person{i}' for i in range(1,8)],
   'function wi:warden/home')
