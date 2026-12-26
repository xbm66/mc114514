# Compile the only public ending route after all quest and ending decorators.
def automatic():
    def path(k):return 'data/wi/function/'+k+'.mcfunction'
    def get(k):return files[path(k)]
    def write(k,*parts):
        files.pop(path(k),None)
        fn(k,*parts)
    def setv(k,n=0):return f'scoreboard players set #{k} wi.sys {n}'
    def drop(k,text):write(k,[l for l in get(k).splitlines() if text not in l])
    def once(k,*parts):write(k,get(k),*parts)
    for name in list(files):
        if name.startswith(('data/wi/function/ending/','data/wi/dialog/endconfirm')) or name in ('data/wi/dialog/ending_home.json',path('final/suggest')):del files[name]
    write('offline/leave','tag @s add wi.op_snapshot',get('offline/leave'))
    write('day','scoreboard players operation @s wi.gday = @s wi.grade',get('day'))
    drop('warden/input','wi:ending/')
    drop('final/menu','wi:final/suggest')
    drop('final/audit','建议 · ')
    write('warden/backup',get('warden/backup').split('function wi:final/audit')[0],'function wi:final/autoplay')
    once('final/reset',[setv(k) for k in ['chosen','regicide','watchBroken','heroVote','votedWitch','savior','loop','loopwait','reveal','autoplay']+
        [a+str(i) for a in ('lastState','lastEye') for i in range(1,8)]])
    # Resolve only real kills. The seer must personally discover the watch before the kill.
    kill=get('event/victim_8')
    marker='execute if score @s wi.pick matches 8 if score @s wi.witch matches 0 run function wi:awaken'
    assert marker in kill
    write('event/victim_8',kill.replace(marker,
        'execute if score @s wi.pick matches 8 if score @s wi.witch matches 0 if entity @s[tag=wi.watchFound] run scoreboard players operation #savior wi.sys = @s wi.seat\n'+marker),
        'function wi:aj/scan',
        'execute if score #aj wi.sys matches 2 unless score #thorn wi.sys = @s wi.seat run '+setv('watchBroken',1))
    # The tick checks this before beginning any normal ending, including a late verdict.
    lock=['execute if score #ending wi.sys matches 1.. run return 0','execute if score #reveal wi.sys matches 1.. run return 0',
          'execute if score #restarting wi.sys matches 1 run return 0']
    for k in ('thorn/end','mask/end11','mask/end12','warden/final'):
        write(k,lock,get(k).replace('function wi:final/freeze',setv('court')+'\n'+setv('ctLeft')+'\nfunction wi:final/freeze'))
    write('final/autoplay',lock,'execute unless score #phase wi.sys matches 4 run return 0',
          'function wi:final/audit','function wi:final/resolve')
    fn('final/resolve',lock,'execute if score #court wi.sys matches 3.. run return 0',
       'execute if score #collapse wi.sys matches 1 run return run function wi:thorn/end',
       'execute if score #shatter wi.sys matches 1 run return 0',setv('chosen'),'execute as @a[limit=1] run tag @s add wi.op_outcome',
       'execute if score #chosen wi.sys matches 1.. run function wi:final/commit')
    fn('final/close',setv('phase',4),setv('pause',1),setv('shatter'),setv('court'),setv('ctLeft'),
       'function wi:final/freeze','function wi:warden/endgather','dialog clear @a')
    ids=[1,2,3,4,5,6,7,8,10]
    stories={n:(name,body,color) for n,(_,name,body,color) in zip(ids,endings)}
    del stories[4] # Owned by thorn/end
    stories[8]=('END 08 · 钟声再起',*stories[8][1:])
    stories.update({
       13:('END 13 · 空无一人的点名册','广播从第一号念到最后一号。食堂的汤凉了，还是没有人应答。','dark_red'),
       14:('END 14 · 越狱者','海面拖着一道白线，云上飘着一封信。约好在岸边见的人，一个也没失约。','aqua'),
       15:('END 15 · 弑神','印章安然无恙，握住它的手却松开了。第一次，广播里传来了风声。','dark_red'),
       16:('END 16 · 最后的审判','最后一名魔女的席位空了。有人把投票纸翻过来，在背面写了一句对不起。','gold'),
       17:('END 17 · 沉默的英雄','毕业照里少了一个人。多年后，那只停摆的怀表里掉出一张名单。七个名字，一个也没有被划掉。','light_purple'),
       18:('END 18 · 十二人的晚餐','第十二把椅子终于有人坐下。小白米收起了留给缺席者的纸盒，把最后一块蛋糕递给了典狱长。','gold'),
       19:('END 19 · 坏掉的怀表','第九朵花从表盖滑落。阿基没能登船，也没人再记得那艘船原本要开往哪里。','light_purple'),
       20:('END 20 · 被遗忘的人','最后一班船已经离岸。广播只念了你的名字，一遍，又一遍。','gray')})
    # The reveal owns its 65 ticks. All other endings lock their id before sending titles.
    fn('final/commit',lock,setv('autoplay'),
       'execute unless score #phase wi.sys matches 4 run function wi:final/close',
       'execute if score #chosen wi.sys matches 9 run return run function wi:aj/curtain',
       [f'execute if score #chosen wi.sys matches {n} run return run function wi:final/show{n}' for n in stories])
    for n,(title,line,color) in stories.items():
        fn(f'final/show{n}',lock,setv('ending',n),setv('credits',140),
           'function wi:final/loop' if n in (3,8) else setv('loop'),
           'title @a times 10 100 30','title @a title '+js(tx(title,color)),
           'title @a subtitle '+js(tx(line if len(line)<=32 else '结局已揭晓，详见聊天栏。','gray')),
           'tellraw @a '+js([tx('【'+title+'】 ','gold'),tx(line)]),
           'execute as @a at @s run playsound minecraft:block.bell.use master @s ~ ~ ~ 1 1',
           'execute as @a[tag=wi.player,tag=!wi.bot] run function wi:final/deliver')
        if n>=13:once('final/private',f'execute if score #ending wi.sys matches {n} run '+note(title+' · '+line,color))
    once('final/private','execute if score #ending wi.sys matches 17 if score @s wi.seat = #heroVote wi.sys run '+note('你的名字也在毕业名单上。','gold'),
         'execute if score #ending wi.sys matches 17..18 if score @s wi.personal matches 1..1 run '+note('毕业许可已签发。','green'),
         'execute if score #ending wi.sys matches 17..18 if score @s wi.personal matches 9 run '+note('毕业许可已签发。','green'))
    once('tick','execute if score #started wi.sys matches 1 if score #hall wi.sys matches 1 if score #phase wi.sys matches 1..3 if score #tick wi.sys matches 0 run function wi:final/resolve')
automatic()
