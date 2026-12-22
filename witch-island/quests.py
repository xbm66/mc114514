"""Built by build.py. All task mutations are checked on the server."""
def unique_tool(i,name,kind):
    return (wand.replace('wi_wand:1b',f'{kind}:1b,wi_owner:{i}').replace('魔女岛 · 手杖',name)
            .replace('minecraft:custom_name=',f'minecraft:item_model="wi:role{i}",minecraft:custom_name=')
            .replace('右键施法  /  潜行右键选择技能','右键打开任务台' if i>7 else '右键施法  /  潜行右键选择技能'))
def issue(i,name,kind):
    item=f'carrot_on_a_stick[custom_data~{{{kind}:1b,wi_owner:{i}}}]'
    checks=' '.join(f'unless items entity @s {slot} {item}' for slot in ('inventory.*','hotbar.*','weapon.offhand'))
    return f'execute if score @s wi.seat matches {i} {checks} run give @s '+unique_tool(i,name,kind)
fn('wand',[issue(i,f'0{i} · {name}手杖','wi_wand') for i,name in enumerate('绯心 弦月 叶脉 日冕 星芒 蝶梦 霜花'.split(),1)],
   f'execute unless score @s wi.seat matches 1..7 unless items entity @s hotbar.* carrot_on_a_stick[custom_data~{{wi_wand:1b}}] unless items entity @s inventory.* carrot_on_a_stick[custom_data~{{wi_wand:1b}}] run give @s {wand}')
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
fn('quest/menu','execute if entity @s[tag=wi.dm,tag=!wi.out] if score @s wi matches 400..499 run return run function wi:warden/input','execute if entity @s[tag=wi.dm,tag=wi.watch] run return run function wi:warden/home','execute unless entity @s[tag=wi.staff,tag=!wi.out,gamemode=!spectator] run return 0',
   [f'execute if entity @s[tag=wi.dm] if score @s wi matches 332 if score @s wi.targetq matches {i} run return run function wi:quest/release{i}' for i in range(1,8)],
   [f'execute if score @s wi matches 333 if entity @s[tag=wi.n{8+j}] run return run function wi:field/board{j}' for j in range(4)],
   'execute if score @s wi matches 329 run return run function wi:quest/list',
   'execute if score @s wi matches 330 run return run function wi:quest/reissue',
   'execute if score @s wi matches 331 run return run function wi:quest/shared',
   [f'execute if score @s wi matches {300+i} run return run function wi:quest/select{i}' for i in range(1,8)],
   [f'execute if score @s wi matches {310+j} if entity @s[tag=wi.dm] run return run function wi:quest/open{j}' for j in range(5)],
   [f'execute if score @s wi matches 320..325 if score @s wi.desk matches {j+1} run return run function wi:quest/check{j}' for j in range(5)],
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
log=[]
for j,(title,goal,reward) in enumerate(tasks):
    auth=[] if j==4 else [f'unless entity @s[tag=wi.n{8+j}]']
    guard=' '.join(['execute unless entity @s[tag=wi.dm]',*auth,'run return 0'])
    q=f'wi.task{j}'; favor=f'wi.favor{j}'
    log.extend([f'execute if score @s {q} matches {k} run '+note(f'{title} · {label}','aqua') for k,label in enumerate(['未接取','进行中 · '+goal,'已完成','已领取 · '+reward])])
    fn(f'quest/open{j}',guard,f'scoreboard players set @s wi.desk {j+1}',
       [f'execute if score @s wi.targetq matches {i} run dialog show @s wi:quest_{i}_{j}' for i in range(1,8)])
    fn(f'quest/check{j}',guard,[f'execute if score @s wi.targetq matches {i} run return run function wi:quest/do{i}_{j}' for i in range(1,8)])
    for i in range(1,8):
        target=participant(i)
        dialog(f'quest_{i}_{j}',f'0{i} 号 · {title}',[goal,'奖励 · '+reward+'   /   先交证物，核验互动后发放。'],
            [('查看姓名和状态',320),('委托任务',321),('标记完成',322),('发放奖励',323),('好感 +1',324),('好感 −1',325),('重选参与者',328)],back=328)
        model=f'wi:role{13+j}' if j<4 else 'wi:receipt'
        prize=f'paper[item_model="{model}",custom_name={{text:"0{i} · {reward}",italic:false,color:"gold"}},custom_data={{wi_reward:{j+1},wi_owner:{i}}}]'
        # Evaluate the action as the staff member, never as the recipient.
        ops=[guard,stop('unless entity '+target,'该编号离线、未入岛或互换中。'),
             say(tx(f'0{i} · {title}  ','gold'),{'selector':target},tx('  好感 '),{'score':{'name':target,'objective':favor}})]
        ops.extend([f'execute if score {target} wi.find{j} matches {k} run '+note(label) for k,label in enumerate(['证物未找到','证物已拾取','证物已交付'])])
        for k,action in enumerate(['委托','完成','发奖']):
            op=321+k
            ops.append(stop(f'if score @s wi matches {op} unless score {target} {q} matches {k}',f'当前阶段不能{action}。'))
            if k==1:
                ops.append(stop(f'if score @s wi matches 322 unless score {target} wi.find{j} matches 2','该玩家尚未交付证物。'))
            if k==2:
                fn(f'quest/prize{i}_{j}',f'give @s {prize}')
                ops.extend([f'execute if score @s wi matches 323 as {target} run function wi:field/space',
                            stop(f'if score @s wi matches 323 unless score {target} wi.space matches 1','请让玩家先空出一格。'),
                            f'execute if score @s wi matches 323 as {target} run function wi:quest/prize{i}_{j}'])
            if k==1:ops.append(f'execute if score @s wi matches {op} run scoreboard players operation #quest{j} wi.sys = #round wi.sys')
            ops.extend([f'execute if score @s wi matches {op} run scoreboard players set {target} {q} {k+1}',
                        f'execute if score @s wi matches {op} run tellraw {target} '+js(tx([title+' · '+goal,title+' · 已完成','收到奖励 · '+reward][k],'aqua'))])
        for op,verb in [(324,'add'),(325,'remove')]:
            ops.append(f'execute if score @s wi matches {op} run scoreboard players {verb} {target} {favor} 1')
        ops.extend([f'execute if score {target} {q} matches {k} run '+say(tx(state+' · 当前好感 ','aqua'),{'score':{'name':target,'objective':favor}},btn('  继续操作',300+i)) for k,state in enumerate(['未委托','进行中','已完成，待发奖','已发奖'])])
        fn(f'quest/do{i}_{j}',ops)
fn('quest/log',log)
