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
fn('warden/start','function wi:final/reset','scoreboard players set #rate wi.sys 1','scoreboard players set #pause wi.sys 0',
   'scoreboard players set #phase wi.sys 1','scoreboard players set #remain wi.sys 1800',
   'scoreboard players set #notice wi.sys 0','scoreboard players set #announced wi.sys 0',
   'scoreboard players set #ending wi.sys 0','data remove storage wi:review history','time set day')
fn('warden/tick','execute unless score #phase wi.sys matches 1..2 run return 0',
   'execute if score #phase wi.sys matches 2 run function wi:warden/rest',
   'execute if score #phase wi.sys matches 2 if score #announced wi.sys matches 1 if score #notice wi.sys matches 1.. run function wi:warden/notice',
   'execute if score #pause wi.sys matches 1 run return 0',
   'scoreboard players operation #remain wi.sys -= #rate wi.sys',
   'execute if score #remain wi.sys matches ..-1 run scoreboard players set #remain wi.sys 0',
   'execute if score #phase wi.sys matches 1 if score #remain wi.sys matches 0 run return run function wi:warden/night',
   'execute if score #phase wi.sys matches 2 if score #remain wi.sys matches 0 if score #day wi.sys matches ..2 run return run function wi:warden/dawn')
fn('warden/notice','scoreboard players remove #notice wi.sys 1',
   'execute if score #notice wi.sys matches ..0 run scoreboard players set #notice wi.sys 0',
   'execute if score #notice wi.sys matches 0 run scoreboard players set #announced wi.sys 2',
   'execute if score #notice wi.sys matches 0 run tellraw @a[tag=wi.dm] '+js(tx('两分钟公告已满，可以开始评估。','gold')))
fn('warden/night','scoreboard players set #phase wi.sys 2','scoreboard players set #rate wi.sys 1','scoreboard players set #pause wi.sys 0',
   'scoreboard players set #remain wi.sys 300','scoreboard players set #notice wi.sys 0','scoreboard players set #announced wi.sys 0',
   'time set night',public('今天到此为止。请所有预备魔女回到自己的牢房休息。','gold'),
   'execute in minecraft:overworld as @a[tag=wi.player,tag=!wi.out,gamemode=!spectator] run function wi:warden/to_cell')
def detention(i):
    x=1 if i%2 else 10
    return (x+.5,-67-8*((i-1)//2)+.5,-90 if x==1 else 90)
fn('warden/to_cell',[
   item for i in range(1,8) for item in (
     f'execute if score @s wi.slot matches {i} if entity @s[tag=wi.blocked] in minecraft:overworld run tp @s {detention(i)[0]} 108 {detention(i)[1]} {detention(i)[2]} 0',
     f'execute if score @s wi.slot matches {i} unless entity @s[tag=wi.blocked] in minecraft:overworld run tp @s -33.5 108 {-8*i-2.5} -90 0')])
fn('warden/rest',[
   item for i in range(1,8) for item in (
     f'execute in minecraft:overworld as @a[tag=wi.player,tag=!wi.out,gamemode=!spectator,tag=wi.blocked,scores={{wi.slot={i}}}] at @s positioned {detention(i)[0]} 108 {detention(i)[1]} unless entity @s[distance=..6] run tp @s {detention(i)[0]} 108 {detention(i)[1]} {detention(i)[2]} 0',
     f'execute in minecraft:overworld as @a[tag=wi.player,tag=!wi.out,gamemode=!spectator,tag=!wi.blocked,scores={{wi.slot={i}}}] at @s positioned -33.5 108 {-8*i-2.5} unless entity @s[distance=..6] run tp @s -33.5 108 {-8*i-2.5} -90 0')])
fn('warden/dawn',stop('if score #day wi.sys matches 3..','第三晚必须召开最终评估，夜色才会退去。'),
   'function wi:morning',
   'scoreboard players set #phase wi.sys 1','scoreboard players set #pause wi.sys 0','scoreboard players set #rate wi.sys 1',
   'scoreboard players set #notice wi.sys 0','scoreboard players set #announced wi.sys 0',
   'scoreboard players set #remain wi.sys 1500',
   'execute if score #day wi.sys matches 3 run scoreboard players set #remain wi.sys 1200',
   'scoreboard players set @a[tag=wi.player] wi.ruling 0','execute if score #day wi.sys matches 2 run tellraw @a[tag=wi.staff] '+js(tx('第二天起，各岗位可向尚未受托的玩家发布委托，无需小物件。','aqua')),'time set day',public('新的一天开始，恢复探索。','aqua'))
fn('warden/endday',*stopclose('unless score #phase wi.sys matches 1','当前不是白天活动时间。'),
   CLEAR,'function wi:warden/night')
fn('warden/announce',*stopclose('unless score #phase wi.sys matches 2','只有在夜晚才能发布评估公告。'),
   *stopclose('unless score #announced wi.sys matches 0','今晚已经发布过评估公告。'),
   'scoreboard players set #announced wi.sys 1','scoreboard players set #notice wi.sys 120',
   'scoreboard players set #pause wi.sys 1',
   public('【评估公告】今晚将召开评估会议，请各位做好准备。两分钟后开始。','yellow'),CLEAR)
fn('warden/meet',*stopclose('unless score #phase wi.sys matches 2','只能在夜晚开始评估。'),
   *stopclose('unless score #announced wi.sys matches 2','请先发布评估公告，并等待满两分钟。'),
   'scoreboard players set #phase wi.sys 3','scoreboard players set #pause wi.sys 1','scoreboard players set #announced wi.sys 3',
   'scoreboard players set @a[tag=wi.player] wi.ruling 0',CLEAR,'function wi:warden/gather',
   'execute if score #day wi.sys matches ..2 run '+public('评估会议开始，请依次陈述。','gold'),
   'execute if score #day wi.sys matches 3 run '+public('最终评估开始，请准备陈述与申诉。','gold'))
fn('warden/gather',[f'execute as @a[tag=!wi.bot,tag=!wi.out,scores={{wi.seat={s}}}] run tp @s {o}' for s,o in enumerate(
   ['^-2 ^ ^2','^-1 ^ ^2','^0 ^ ^2','^1 ^ ^2','^2 ^ ^2','^-2.5 ^ ^3.5','^-1.5 ^ ^3.5','^-0.5 ^ ^3.5','^0.5 ^ ^3.5','^1.5 ^ ^3.5','^2.5 ^ ^3.5'],1)])
# The map's own return button goes indoors to -591 137 176.
end_slots=[(x,z) for z in (175.5,177.5,178.5) for x in (-594.5,-592.5,-590.5,-588.5)]
fn('warden/endseat','execute if entity @s[gamemode=spectator] run spectate',
   [f'execute if score @s wi.seat matches {seat} in minecraft:overworld run tp @s {x} 137 {z} 180 0'
    for seat,(x,z) in enumerate(end_slots,1)],
   'execute if entity @s[tag=wi.fallen] run gamemode adventure @s',
   'execute if entity @s[tag=wi.fallen] run tag @s remove wi.watch',
   'scoreboard players set @s wi.arrivedEnd 1')
fn('warden/endgather','execute as @a[tag=!wi.bot,scores={wi.seat=1..12}] unless entity @s[nbt={Health:0.0f}] run function wi:warden/endseat')
fn('warden/endmeet',*stopclose('unless score #phase wi.sys matches 3','当前没有进行中的评估会议。'),
   'execute if score #day wi.sys matches 3 run return run function wi:warden/final',
   'scoreboard players set #phase wi.sys 2','scoreboard players set #pause wi.sys 0','scoreboard players set #rate wi.sys 1',
   'scoreboard players set #notice wi.sys 0','scoreboard players set #announced wi.sys 0',
   CLEAR,public('评审结束，请回到牢房休息。','gold'),'function wi:warden/rest')
fn('warden/final','execute unless score #phase wi.sys matches 3 run return 0',
   'function wi:dusk','scoreboard players set #phase wi.sys 4','scoreboard players set #pause wi.sys 1',
   'scoreboard players set #rate wi.sys 1','scoreboard players set #notice wi.sys 0','scoreboard players set #announced wi.sys 0',
   CLEAR,'function wi:final/freeze','function wi:warden/endgather',public('最终评估结束。请所有人回到结束屋，等待结局公布。','gold'))
dialog('warden','典狱长 · 主持台',['评分与档案仅你可见。主持操作不授予 OP。','观战时输入 /trigger wi 返回此处。','按 Esc 关闭本窗口。'],
       [('七人档案与任务',401),('在线概览',402),('日程与评估',403),('巡场与天气',404),
        ('广播',405),('评审记录',407),('毕业核验',600),('其他结局',408),('共同进度',331),('补领评审印',330),('当前日程',406)],after='none',back=None)
fn('warden/home','scoreboard players set @s wi.dmconfirm 0','dialog show @s wi:warden')
dialog('agenda','日程与评估',['探索时间依次为 30、25、20 分钟。','夜晚回牢房休息；评估只能在夜晚、公告满两分钟后开始。','公告与评估期间计时暂停，不会占用当天时间。'],
       [('查看剩余时间',406),('暂停计时',421),('恢复常速',422),('两倍计时',423),
        ('延长五分钟',424),('结束当天活动',425),('发布评估公告',426),('开始评估',428),('结束评估',427),('返回',400)],after='none',back=400)
dialog('patrol','巡场',['观战结束后返回中庭大厅。','白天点「夜晚」会直接结束当天活动。','夜晚与评估中不能用「白昼」。'],[('开启飞行',430),('关闭飞行',431),('隐身',432),('现身',433),
       ('进入观战',434),('返回大厅',435),('晴天',436),('下雨',437),('白昼',438),('夜晚',439),('返回',400)],after='none',back=400)
messages=['请到中庭大厅集合。','探索时间还剩最后五分钟。','请暂时停手，等待主持人说明。','可以继续自由探索。']
dialog('broadcast','全岛广播',['点击后立即向全岛发送。'],[(t,440+i) for i,t in enumerate(messages)]+[('返回',400)],1,after='none',back=400)
fn('warden/status',say(tx('第 '),shared('day'),tx(' 天 · 剩余 '),shared('remain'),tx(' 秒 · 倍率 × '),shared('rate')),
   [f'execute if score #phase wi.sys matches {i} run '+note(t,'aqua') for i,t in enumerate(['白天 · 自由探索','夜晚 · 牢房休息','评估会议进行中','最终评估已结束'],1)],
   'execute if score #pause wi.sys matches 1 run '+note('计时已暂停。','gray'),
   'execute if score #phase wi.sys matches 2 if score #announced wi.sys matches 0 run '+note('评估公告：未发布。','gray'),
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
fn('warden/watch','tag @s add wi.watch','gamemode spectator @s',note('输入 /trigger wi 打开主持台，点巡场与天气 → 返回大厅。','aqua'),CLEAR)
fn('warden/clock',stop('unless score #phase wi.sys matches 1..2','当前阶段不能调整探索时间。'),
   'execute if score @s wi matches 424 run scoreboard players add #remain wi.sys 300',
   'execute if score @s wi matches 424 run scoreboard players set #pause wi.sys 0',
   'execute if score @s wi matches 421 run scoreboard players set #pause wi.sys 1',
   'execute if score @s wi matches 422 run scoreboard players set #pause wi.sys 0',
   'execute if score @s wi matches 422 run scoreboard players set #rate wi.sys 1',
   'execute if score @s wi matches 423 run scoreboard players set #pause wi.sys 0',
   'execute if score @s wi matches 423 run scoreboard players set #rate wi.sys 2','function wi:warden/status')
for code,label,warn in [
    (425,'结束当天活动',['进入夜晚休息阶段。','预备魔女会被送回牢房。夜里可发布评估公告。']),
    (427,'结束评估',['前两晚回到牢房休息，随后自动迎来次日。','第三晚进入结束屋与结局公布。']),
    (428,'开始评估',['全员传送到典狱长身边。','仅在夜晚、公告满两分钟后可以开始。'])]:
    dialog(f'confirm{code}',label,warn,[('确认'+label,code+30),('取消',403)],after='none',back=403)
for code,label,guard in [
    (425,'结束当天活动','unless score #phase wi.sys matches 1'),
    (427,'结束评估','unless score #phase wi.sys matches 3'),
    (428,'开始评估','unless score #phase wi.sys matches 2')]:
    ask=[*stopclose(guard,'当前阶段无法执行。')]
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
          ('发布通缉',414),('撤销通缉',415),('评分 +1',416),('评分 −1',417),('评分 +5',418),('评分 −5',419),
          ('本晚合格',450),('待申诉',451),('本晚不合格',452),('回到任务台',401)]
for i in range(1,8):
    t=participant(i)
    dialog(f'control{i}',f'典狱长 · 0{i} 号管理',['按编号操作。评估结果仅在会议期间登记。','通缉为公开广播，评分为私密记录。'],personal,after='none',back=300+i)
    file_stats=[('grade','评分'),('pick','魔法编号'),('rot','侵蚀‰'),('dead','死亡'),('kills','今日猎杀'),('wanted','通缉')]
    show=lambda key:{'score':{'name':t,'objective':'wi.'+key},'color':'aqua'}
    info=[say(tx(f'0{i} 号 · ','gold'),{'selector':t}),
          say(*[c for k,label in file_stats for c in (tx(label+' '),show(k),tx('  '))]),
          say(*[c for k,label in enumerate(staff) for c in (tx(label+' '),show(f'favor{k}'),tx('  '))]),
          say(*[c for k,label in stats.items() for c in (tx(label+' '),show(k),tx('  '))]),
          f'execute if entity {t.replace("tag=wi.player","tag=wi.player,tag=wi.blocked")} run '+note('禁闭中','red')]
    for r,text in enumerate(['未裁定','合格','待申诉','不合格']):
        info.append(f'execute if score {t} wi.ruling matches {r} run '+note('本晚 · '+text,'aqua'))
    fn(f'warden/file{i}',info,say(btn('继续管理',410)),CLEAR)
    ops=[act(410,f'dialog show @s wi:control{i}'),stop('unless entity '+t,'该编号离线、未入岛或互换中。'),
         jump(411,f'file{i}'),act(412,'tp @s '+t),f'execute if score @s wi matches 412 run dialog clear @s',
         act(413,f'execute as {t} at @s run function wi:jail'),f'execute if score @s wi matches 413 run dialog clear @s']
    for num,state in [(414,1),(415,0)]:
        ops.extend([f'execute if score @s wi matches {num} run scoreboard players set {t} wi.wanted {state}',
                    act(num,'tellraw @a '+js(['',tx(('发布通缉' if state else '撤销通缉')+f' · 0{i} 号 ','red' if state else 'green'),{'selector':t}])),
                    f'execute if score @s wi matches {num} run dialog clear @s'])
    for num,(key,delta) in enumerate([('p1',1),('m1',-1),('p5',5),('m5',-5)],416):
        ops.append(jump(num,f'score{i}_{key}'))
    ops.append(stop('unless score #phase wi.sys matches 3','请先召开评估会议。'))
    for num,label in enumerate(['合格','待申诉','不合格'],450):
        ops.extend([f'execute if score @s wi matches {num} run scoreboard players set {t} wi.ruling {num-449}',
                    f'execute if score @s wi matches {num} run tellraw {t} '+js(tx('个人评审 · '+label,'gold')),
                    f'execute if score @s wi matches {num} run dialog clear @s'])
    fn(f'warden/person{i}',ops,f'function wi:warden/file{i}')
    for key,delta in (('p1',1),('m1',-1),('p5',5),('m5',-5)):
        fn(f'warden/score{i}_{key}',f'dialog show @s wi:score{i}_{key}')

# Manual score changes ask for a reason and keep a searchable per-round log.
def score_reason_dialog(i,delta,key):
    label=f'{delta:+d}'
    put(f'data/wi/dialog/score{i}_{key}.json',dict(type='minecraft:multi_action',pause=False,columns=2,after_action='none',
        title=tx(f'0{i} 号 · 评分 {label}','light_purple'),
        body=[dict(type='minecraft:plain_message',contents=tx(line,'gray'),width=300) for line in
              ['确认后立即改分，并写入本局评审记录。','关闭或取消不会改分。评分范围 0–100。']],
        inputs=[dict(key='reason',type='minecraft:text',width=260,label=tx('改分理由（可留空）','aqua'),
                 label_visible=True,initial='',max_length=48)],
        actions=[dict(label=tx('确认 '+label+' 分','green'),width=143,
                      action=dict(type='minecraft:dynamic/run_command',template=f'/wi_reason {i} {delta} $(reason)')),
                 dict(label=tx('取消','gray'),width=143,action=dict(type='minecraft:run_command',command='/trigger wi set 410'))],
        exit_action=dict(label='返回上一页',width=200,
            action=dict(type='minecraft:run_command',command='/trigger wi set 410'))))
for i in range(1,8):
    for key,delta in (('p1',1),('m1',-1),('p5',5),('m5',-5)):
        score_reason_dialog(i,delta,key)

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
dialog('review_home','典狱长 · 评审记录',['手动改分的日期、编号、前后分值与理由。','新记录排在最前，最多显示 48 条。'],
       [('最近记录',480),('按编号查看',481),('按日期查看',482),('清除记录',483),('返回',400)],after='none',back=400)
dialog('review_by_seat','评审记录 · 按编号',['选择要查看的编号。'],[(f'0{i} 号',489+i) for i in range(1,8)]+[('返回',407)],after='none',back=407)
dialog('review_by_day','评审记录 · 按日期',['按游戏日筛选。'],[(f'第 {d} 天',496+d) for d in (1,2,3)]+[('返回',407)],after='none',back=407)
dialog('review_clear','清除评审记录',['只清除评分记录，不会改动任何人的评分。','确认后无法恢复。'],[('确认清除',484),('取消',407)],after='none',back=407)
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
         ('03 明日再见','END 03 · 明日再见','「明天的安排还是和往常一样吗？」「嗯。」','gold'),
         ('04 最后的自由','END 04 · 最后的自由','「我宣布，本届所有预备魔女……全部合格！」','gold'),
         ('05 魔女之夜','END 05 · 魔女之夜','岛上只剩下最后一名魔女。','dark_red'),
         ('06 无人缺席的毕业典礼','END 06 · 无人缺席的毕业典礼','「根据第七条，批准本届全体预备魔女正式毕业。」','gold'),
         ('06+ 第八位毕业生','END 06+ · 第八位毕业生','「更正。本届毕业人数，八人。」','gold'),
         ('失败轮回','失败轮回','钟声再次响起。故事退回到了第一天。','red')]
dialog('ending_home','典狱长 · 公布结局',['最终评估结束后，把本次结局公布给所有人。','选择后需要再次确认。'],
       [(short,460+i) for i,(short,_,_,_) in enumerate(endings)]+[('返回',400)],after='none',back=400)
for idx,(short,full,line,color) in enumerate(endings):
    dialog(f'endconfirm{idx}',full,[line,'确认后立即向全岛公布。'],[('确认公布',470+idx),('取消',408)],after='none',back=408)
    fn(f'ending/ask{idx}',*stopclose('unless score #phase wi.sys matches 4','请在最终评估结束后公布结局。'),f'dialog show @s wi:endconfirm{idx}')
    fn(f'ending/yes{idx}',*stopclose('unless score #phase wi.sys matches 4','请在最终评估结束后公布结局。'),
       stop('if score #ending wi.sys matches 1..','本局结局已经公布。'),
       (['function wi:final/audit',stop('unless score #eligible wi.sys matches 1','未通过毕业核验。')] if idx in (5,6) else []),
       ([stop('unless score #fact5 wi.sys matches 1','请先核验同行条件。')] if idx==6 else []),
       CLEAR,'tellraw @a '+js(['',tx('【结局 · '+full+'】','gold'),' ',tx(line,'white')]),
       'title @a times 10 100 30','title @a title '+js(tx(full,color)),'title @a subtitle '+js(tx(line,'gray')),
       'playsound minecraft:block.bell.use master @a ~ ~ ~ 1 1',f'scoreboard players set #ending wi.sys {idx+1}','execute as @a[tag=wi.player,tag=!wi.bot] run function wi:final/deliver')
fn('ending/menu',*stopclose('unless score #phase wi.sys matches 4','最终评估结束后才能公布结局。'),'dialog show @s wi:ending_home')
fn('warden/input','execute unless entity @s[tag=wi.dm,tag=wi.staff,tag=!wi.out,scores={wi.seat=12}] run return 0',
   'execute unless score #started wi.sys matches 1 run return 0',
   'execute unless score @s wi matches 455..458 run scoreboard players set @s wi.dmconfirm 0',
   jump(400,'home'),act(401,'dialog show @s wi:quest_home'),act(402,'function wi:dm'),
   act(403,'dialog show @s wi:agenda'),act(404,'dialog show @s wi:patrol'),act(405,'dialog show @s wi:broadcast'),jump(406,'status'),
   act(407,'function wi:review/home'),act(408,'function wi:ending/menu'),
   act(480,'function wi:review/all'),act(481,'dialog show @s wi:review_by_seat'),act(482,'dialog show @s wi:review_by_day'),
   act(483,'dialog show @s wi:review_clear'),act(484,'function wi:review/clear'),
   [act(489+i,f'function wi:review/seat{i}') for i in range(1,8)],
   [act(496+d,f'function wi:review/day{d}') for d in (1,2,3)],
   'execute if score @s wi matches 421..424 run return run function wi:warden/clock',
   'execute if score @s wi matches 426 run return run function wi:warden/announce',
   [jump(c,f'ask{c}') for c in (425,427,428)],[jump(c+30,f'yes{c}') for c in (425,427,428)],
   [act(460+i,f'function wi:ending/ask{i}') for i in range(8)],
   [act(470+i,f'function wi:ending/yes{i}') for i in range(8)],
   act(430,'tag @s add wi.patrol'),act(431,'tag @s remove wi.patrol'),
   act(432,'effect give @s invisibility infinite 0 true'),act(433,'effect clear @s invisibility'),
   jump(434,'watch'),jump(435,'back'),act(436,'weather clear'),act(437,'weather rain'),
   jump(438,'daylight'),jump(439,'nightfall'),
   [act(440+j,f'function wi:warden/broadcast{j}') for j in range(4)],
   [f'execute if score @s wi.targetq matches {i} run return run function wi:warden/person{i}' for i in range(1,8)],
   'function wi:warden/home')
