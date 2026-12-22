"""Built by build.py. All task mutations are checked on the server."""
def unique_tool(i,name,kind):
    return (wand.replace('wi_wand:1b',f'{kind}:1b,wi_owner:{i}').replace('魔女岛 · 手杖',name)
            .replace('minecraft:custom_name=',f'minecraft:item_model="wi:role{i}",minecraft:custom_name=')
            .replace('右键施法  /  潜行右键选择技能','右键打开任务台' if i>7 else '右键施法  /  潜行右键选择技能'))
def issue(i,name,kind):
    item=f'carrot_on_a_stick[custom_data~{{{kind}:1b,wi_owner:{i}}}]'
    checks=' '.join(f'unless items entity @s {slot} {item}' for slot in ('inventory.*','hotbar.*','weapon.offhand'))
    return f'execute if score @s wi.seat matches {i} {checks} run give @s '+unique_tool(i,name,kind)
# A witch's model is determined by the signed spell, independent of prison seat.
def spell_wand(k):
    return (wand.replace('wi_wand:1b',f'wi_wand:1b,wi_spell:{k}')
            .replace('魔女岛 · 手杖',spells[k]+' · 手杖')
            .replace('minecraft:custom_name=',f'minecraft:item_model="wi:spell{k}",minecraft:custom_name='))
fn('wand',
   [f'execute if items entity @s {slot} carrot_on_a_stick[custom_data~{{wi_wand:1b}}] run return 0' for slot in ('inventory.*','hotbar.*','weapon.offhand')],
   'execute if entity @s[tag=wi.exchange] run return 0',
   [f'execute if score @s wi.pick matches {k} run return run give @s '+spell_wand(k) for k in range(1,14)])
fn('quest/tool',[issue(i,name,'wi_desk') for i,name in enumerate(['阿基维利的羽毛笔','橘雪莉的档案簿','溯源的相机','小白米的煎锅','典狱长的评审印'],8)])
fn('quest/use','scoreboard players set @s wi.use 0',
   [f'execute if score @s wi.seat matches {i} if items entity @s weapon.mainhand carrot_on_a_stick[custom_data~{{wi_desk:1b,wi_owner:{i}}}] run function wi:quest/home' for i in range(8,13)])
tasks=[('七人旧约','与秘书核对七人最初的约定','星形蜡烛'),
       ('档案散页','找到散页，向雪莉说明出处并核对页码','蓝色糖霜'),
       ('毕业合照','召集同伴，请溯源拍摄毕业合照','特制奶油'),
       ('七人聚餐','协助厨娘准备聚餐，七人同桌用餐','毕业蛋糕'),
       ('评估面谈','向典狱长提交调查见闻，完成一次面谈','面谈回执')]
dialog('quest_home','任务台 · 选择参与者',['按牢房编号选择，操作前请核对玩家名。'],[(f'预备魔女 0{i}',300+i) for i in range(1,8)]+[('在线名单',329),('补领道具和角色册',330),('本局共同进度',331)],after='none',back=399)
fn('quest/shared',[f'execute {cond} score #quest{j} wi.sys = #round wi.sys run '+note(title+' · '+state,color)
   for j,(title,_,_) in enumerate(tasks) for cond,state,color in [('if','已有人完成','green'),('unless','尚未完成','gray')]],'execute if entity @s run dialog clear @s')
fn('quest/home','execute unless entity @s[tag=wi.staff,tag=!wi.out,gamemode=!spectator] run return 0','execute if entity @s[tag=wi.dm] run return run function wi:warden/home',[f'execute if entity @s[tag=wi.n{8+j}] run return run dialog show @s wi:desk{j}' for j in range(4)])
fn('quest/reissue','function wi:quest/tool','function wi:staff/info','execute if entity @s run dialog clear @s')
def participant(i):
    return f'@a[tag=wi.player,tag=!wi.bot,tag=!wi.out,tag=!wi.exchange,gamemode=!spectator,scores={{wi.seat={i}}},limit=1]'
fn('quest/list',[say(tx(f'0{i}  ','gold'),{'selector':participant(i)}) for i in range(1,8)],'execute if entity @s run dialog clear @s')
fn('quest/menu','execute if entity @s[tag=wi.dm,tag=!wi.out] if score @s wi matches 600..619 run return run function wi:final/menu','execute if entity @s[tag=wi.dm,tag=!wi.out] if score @s wi matches 400..499 run return run function wi:warden/input','execute if entity @s[tag=wi.dm,tag=wi.watch] run return run function wi:warden/home','execute unless entity @s[tag=wi.staff,tag=!wi.out,gamemode=!spectator] run return 0',
   [f'execute if entity @s[tag=wi.dm] if score @s wi matches 332 if score @s wi.targetq matches {i} run return run function wi:quest/release{i}' for i in range(1,8)],
   [f'execute if score @s wi matches 333 if entity @s[tag=wi.n{8+j}] run return run function wi:field/board{j}' for j in range(4)],
   'execute if score @s wi matches 329 run return run function wi:quest/list',
   'execute if score @s wi matches 330 run return run function wi:quest/reissue',
   'execute if score @s wi matches 331 run return run function wi:quest/shared',
   [f'execute if score @s wi matches {300+i} run return run function wi:quest/select{i}' for i in range(1,8)],
   [f'execute if score @s wi matches {310+j} if entity @s[tag=wi.dm] run return run function wi:quest/open{j}' for j in range(5)],
   [f'execute if score @s wi matches 320..327 if score @s wi.desk matches {j+1} run return run function wi:quest/check{j}' for j in range(5)],
   [f'execute if score @s wi matches 334..335 if score @s wi.desk matches {j+1} run return run function wi:quest/check{j}' for j in range(5)],
   'function wi:quest/home')
for i in range(1,8):
    dialog(f'quest_dm{i}',f'典狱长 · 0{i} 号档案',['选择要核对的任务。'],[(t[0],310+j) for j,t in enumerate(tasks)]+[('解除禁闭',332),('个人管理',410),('返回',328)],after='none',back=401)
    prisoner=participant(i).replace('tag=wi.player','tag=wi.player,tag=wi.blocked')
    fn(f'quest/release{i}','execute unless entity '+prisoner+' run dialog clear @s',stop('unless entity '+prisoner,'该编号未被禁闭或当前不在线。'),
       f'execute as {prisoner} at @s run function wi:hall/release',note(f'已解除 0{i} 号禁闭。','green'),'execute if entity @s run dialog clear @s')
    fn(f'quest/select{i}','scoreboard players set @s wi.desk 0',f'scoreboard players set @s wi.targetq {i}',
       say(tx(f'0{i} 号 · '),{'selector':participant(i)}),
       f'execute if entity @s[tag=wi.dm] run return run dialog show @s wi:quest_dm{i}',
       [f'execute if entity @s[tag=wi.n{8+j}] run return run function wi:quest/open{j}' for j in range(4)])
# Public leads, daily interviews and private relationship arcs.
arcs=[
 ('阿基','办公室',-15,-40,'旧纽扣','纽扣背面刻着七道细痕。去办公室找阿基。','晨间点名','问一位同伴毕业后想去哪里，把回答带回。','空白的第八行','请她也写下毕业愿望，亲口邀请她同行。','她把自己的名字写在第八行，笔尖抖了一下。'),
 ('雪莉','二楼图书室',12,-45,'借书签','这张借书签一直没有归还日期。问问雪莉。','归还书目','挑一本愿意带出岛的书，向雪莉说说理由。','没寄出的信','听她讲完姐姐的事，征求同意后替她传话给溯源。','她合上日记。这次，她愿意听另一个人的说法。'),
 ('溯源','放映室',17,-22,'镜头盖','盖子内侧粘着一张过曝的照片。去找溯源。','取景练习','找一处适合合影的地方，描述光线和站位。','画框之外','问他为何从不入镜，邀请他向雪莉解释缺席的原因。','快门响时，他第一次站在了镜头前。'),
 ('小白米','厨房',-30,5,'餐巾环','餐巾环内刻着十二个小点。去厨房问问。','今日菜单','记下一位同伴的忌口，回厨房和小白米确认。','多留一副碗筷','逐一说出同桌的人，帮厨娘给缺席者留座。','她端出最后一份甜点，自己也坐了下来。'),
 ('典狱长','中庭',-9,-20,'铅笔头','笔杆上刻着一句话：评估也要听本人陈述。','巡场问答','指出一处容易受伤的地方并提出改进办法。','最后的陈述','为一位同伴作证，说清你亲眼见到的一次选择。','评审印停了一瞬。他在档案旁写下了你的证词。')]
def route(code,path):
    return f'execute if score @s wi matches {code} run return run function wi:{path}'
def private_status(t,j):
    return [c for key,label in [('daily',' 日常 '),('task',' 委托 '),('bond',' 好感线 '),('favor',' 关系 ')] for c in (tx(label),{'score':{'name':t,'objective':f'wi.{key}{j}'},'color':'aqua'})]
def clerk(message):
    return 'tellraw @a[tag=wi.clerk] '+js(['',{'selector':'@s'},tx(' · '+message,'yellow')])
def refuse(test,message):
    return [f'execute {test} run '+clerk(message),stop(test,message)]
fn('quest/credit','execute if score @s wi.ordinary matches 5.. run return 0','scoreboard players add @s wi.ordinary 1','scoreboard players add @s wi.grade 2','execute if score @s wi.grade matches 101.. run scoreboard players set @s wi.grade 100')
for j,(title,goal,reward) in enumerate(tasks):
    name,place,hx,hz,token,tease,daily,errand,bond,trust,after=arcs[j]
    host='wi.dm' if j==4 else f'wi.n{8+j}'
    guard=f'execute unless entity @s[tag=wi.dm] unless entity @s[tag={host}] run return 0'
    q,fav,d,b,found,h=[f'wi.{k}{j}' for k in ('task','favor','daily','bond','find','hint')]
    if j<4:
        dialog(f'desk{j}',name+' · 今日来访',[place+'  /  点编号查看三条任务及发布条件。','日常每天刷新。委托凭「'+token+'」或第二天开放。','委托核验、关系达到 2 后，可开启好感任务。'],
           [(f'预备魔女 0{i}',300+i) for i in range(1,8)]+[('七人进度',333),('在线名单',329),('补领角色道具',330),('共同进度',331)])
        fn(f'field/board{j}',note('0 未发 · 1 进行 · 2 已报告 / 委托待发奖 · 3 完成'),
           [f'execute if entity {participant(i)} run '+say(btn(f'0{i} ',300+i),{'selector':participant(i)},*private_status(participant(i),j)) for i in range(1,8)])
    fn(f'quest/open{j}',guard,f'scoreboard players set @s wi.desk {j+1}',
       [f'execute if score @s wi.targetq matches {i} run return run dialog show @s wi:quest_{i}_{j}' for i in range(1,8)])
    fn(f'quest/check{j}',guard,[f'execute if score @s wi.targetq matches {i} run return run function wi:quest/do{i}_{j}' for i in range(1,8)])
    for i in range(1,8):
        t=participant(i)
        dialog(f'quest_{i}_{j}',f'{name}  /  0{i} 号 · 任务台',
            [f'日常 · {daily}  {errand}',f'委托 · {title}  {goal}。',f'好感 · {bond}  {trust}',f'持有{token}或次日可发委托。核验委托且关系 ≥ 2 可发好感任务。'],
            [('查状态与条件',320),('换人',328),('发布日常',326),('核验日常',327),('发布委托',321),('核验交付',322),('发放'+reward,323),('发布好感任务',334),('核验好感任务',335),('好感 +1',324),('好感 −1',325)],back=328)
        ops=[guard,stop('unless entity '+t,'该编号离线、出局或互换中。'),
             'tag @s add wi.clerk']
        for code,action in [(321,'issue'),(322,'verify'),(323,'reward'),(326,'offerday'),(327,'endday'),(334,'offerbond'),(335,'endbond'),(324,'plus'),(325,'minus')]:
            ops.append(f'execute if score @s wi matches {code} as {t} at @s run function wi:quest/{action}{j}')
        ops.extend(['tag @s remove wi.clerk',say(tx(f'0{i} 号 '),{'selector':t},*private_status(t,j)),
           note('0 未发 · 1 进行 · 2 已报告 / 委托待发奖 · 3 完成','gray'),
           f'execute if score {t} {q} matches 0 unless score {t} {h} matches 1 unless score #day wi.sys matches 2.. run '+note('暂不可发委托 · 等对方找到'+token+'或等到第二天。'),
           f'execute if score {t} {q} matches 0 if score {t} {h} matches 1 run '+note('已发现'+token+' · 可以发布委托。','green'),
           f'execute if score {t} {q} matches 0 unless score {t} {h} matches 1 if score #day wi.sys matches 2.. run '+note('时间已到 · 可以发布委托。','green'),
           f'execute if score {t} {q} matches 1 unless score {t} {found} matches 2 run '+note('等待搜证和交付。'),
           f'execute if score {t} {q} matches 1 if score {t} {found} matches 2 run '+note('证物已收，请核实现场互动。','green'),
           say(btn('继续处理 0'+str(i),300+i if j<4 else 310+j))])
        fn(f'quest/do{i}_{j}',ops)
        model=f'wi:role{13+j}' if j<4 else 'wi:receipt'
        fn(f'quest/prize{i}_{j}',f'give @s paper[item_model="{model}",custom_name={{text:"0{i} · {reward}",italic:false,color:"gold"}},custom_data={{wi_reward:{j+1},wi_owner:{i}}}]')
    safe=[*refuse('unless score #phase wi.sys matches 1..2','评估期间暂停办理。'),*refuse('if entity @s[tag=wi.blocked]','禁闭结束后再办理。')]
    for verb,op in [('plus','add'),('minus','remove')]:
        fn(f'quest/{verb}{j}',safe,f'scoreboard players {op} @s {fav} 1')
    for key,state,label,content,op in [('offerday',d,daily,errand,370),('offerbond',b,bond,trust,380)]:
        conditions=[] if state==d else [*refuse(f'unless score @s {q} matches 2..','先核验这条委托。'),*refuse(f'unless score @s {fav} matches 2..','还需要多相处，关系至少 2。')]
        fn(f'quest/{key}{j}',safe,refuse(f'unless score @s {state} matches 0','已经发布过了。'),conditions,
           f'scoreboard players set @s {state} 1',clerk('已发布 · '+label),say(tx(name+'交给你「'+label+'」 · '+content,'aqua'),btn('  追踪',340+j)))
        end='endday' if state==d else 'endbond'
        points=['function wi:quest/credit'] if state==d else ['scoreboard players add @s wi.grade 5','execute if score @s wi.grade matches 101.. run scoreboard players set @s wi.grade 100',note(after,'light_purple')]
        fn(f'quest/{end}{j}',safe,refuse(f'unless score @s {state} matches 2','还没有收到本人的报告。'),
           f'scoreboard players set @s {state} 3',f'scoreboard players add @s {fav} 1',points,clerk('核验完成 · '+label),note('完成「'+label+'」 · '+name+'更信任你了。','green'))
    fn(f'quest/issue{j}',safe,refuse(f'unless score @s {q} matches 0','委托已经发布。'),
       refuse(f'unless score @s {h} matches 1 unless score #day wi.sys matches 2..','等找到'+token+'或第二天再谈。'),
       f'scoreboard players set @s {q} 1',clerk('委托已送达'),say(tx(name+'向你发布「'+title+'」 · '+goal,'aqua'),btn('  查看搜查指引',340+j)),f'function wi:field/directions{j}')
    fn(f'quest/verify{j}',safe,refuse(f'unless score @s {q} matches 1','请先发布委托，已核验的不能重复操作。'),
       refuse(f'unless score @s {found} matches 2','等待本人交付证物。'),
       f'scoreboard players set @s {q} 2',f'scoreboard players operation #quest{j} wi.sys = #round wi.sys',f'scoreboard players add @s {fav} 1','function wi:quest/credit',
       clerk('已核验，请发放'+reward),note('「'+title+'」通过核验。等待领取'+reward+'。','green'))
    fn(f'quest/reward{j}',safe,refuse(f'unless score @s {q} matches 2','需要核验完成且尚未发奖。'),
       'function wi:field/space',refuse('unless score @s wi.space matches 1','背包已满，请先腾出一格。'),
       [f'execute if score @s wi.seat matches {i} run function wi:quest/prize{i}_{j}' for i in range(1,8)],
       f'scoreboard players set @s {q} 3',clerk('已发奖'),note('收到'+reward+'，再和'+name+'聊聊吧。','green'))
