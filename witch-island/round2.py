# Final datapack pass for the second multiplayer test.
def feedback(get,write,pre,post,replace):
    import re,json
    for j in range(4):
        key=f'quest/offerday{j}'
        write(key,'\n'.join(l for l in get(key).splitlines() if 'missions/near' not in l))
        replace(f'missions/request{j}',f'execute unless score @s wi.daily{j} matches 0',
            f'execute if score #busy{8+j} wi.sys matches 1.. run return run title @s actionbar {{"text":"对方正忙或暂时离开，请稍后再来。","color":"gold"}}\nexecute unless score @s wi.daily{j} matches 0')
        write(f'missions/near{j}',f'execute if entity @a[tag=wi.n{j+8},tag=wi.staff,tag=!wi.out,gamemode=!spectator,distance=..3] run return 1\nreturn 0')
        write(f'flex/post{j}', 'tellraw @s {"text":"请找本人交谈。"}')
        write(f'field/talk{j}','\n'.join(l for l in get(f'field/talk{j}').splitlines() if 'flex/post' not in l))
        post(f'staff/pick{j}',f'scoreboard players set #busy{8+j} wi.sys 0')
    # Three physical bottles, one pickup per hut per round. Keep the crafting clue.
    write('brew/roll','\n'.join(f'scoreboard players set #hut{i} wi.sys 1' for i in range(3)))
    for i in range(3):
        anchor=f'if score #hut{i} wi.sys matches 1..4 unless score @s wi.formula matches 1'
        for k in ('field/use','field/pulse'):
            line=next(l for l in get(k).splitlines() if anchor in l)
            bottle=line.replace(anchor,f'if score #hut{i} wi.sys matches 1').replace('wi:brew/find',f'wi:brew/bottle{i}')
            replace(k,line,bottle+'\n'+line)
        fn(f'brew/bottle{i}','function wi:field/space','execute unless score @s wi.space matches 1 run return run tellraw @s {"text":"请空出一格背包。"}',
           'give @s carrot_on_a_stick[item_model="wi:vial",custom_data={wi_elixir:1b},custom_name={text:"暮色药剂",italic:false,color:"light_purple"},unbreakable={}]',
           f'scoreboard players set #hut{i} wi.sys 2','tellraw @s {"text":"找到了暮色药剂。这里似乎还留着一张药方。","color":"light_purple"}')
    for key in ('field/pulse','vision/scan','duo/glow','kitchen/glow','aj/glow','isle/pulse','isle/far'):
        def dot(m):
            color=sum(round(float(c.rstrip('f'))*255)<<shift for c,shift in zip(m[1].split(','),(16,8,0)))
            return f'execute positioned {m[2]} run wi_dot {color}'
        write(key,re.sub(r'particle minecraft:dust\{color:\[([^\]]+)\],scale:[^}]+\} (\S+ \S+ \S+) [^\n]*force @s *',dot,get(key)))
    pre('load','gamerule minecraft:immediate_respawn true\nteam add wi_red\nteam modify wi_red color red\nscoreboard objectives add wi.cold dummy')
    pre('init','team leave @s[team=wi_red]\nscoreboard players set @s wi.cold 0')
    pre('staff/respawn','execute if entity @s[nbt={Health:0.0f}] run return 0\nscoreboard players add @s wi.dead 1')
    for key in ('death','staff/respawn'):
        pre(key,'execute if score #hall wi.sys matches 1 unless score #started wi.sys matches 1 run return run scoreboard players set @s wi.death 0')
    pre('tick','execute if score #hall wi.sys matches 1 unless score #started wi.sys matches 1 run scoreboard players set @a[scores={wi.death=1..}] wi.death 0')
    pre('activate','scoreboard players set @s wi.death 0')
    pre('staff/activate','scoreboard players set @s wi.death 0')
    pre('hearing/execute','scoreboard players add @s wi.dead 1\nscoreboard players set @s wi.revive 0\nscoreboard players set @s wi.wanted 0')
    pre('sea/fall','scoreboard players add @s wi.dead 1')
    pre('hunted','scoreboard players set @s wi.wanted 0')
    replace('hunted','被魔女化玩家击杀','永久死亡')
    write('quest/list','dialog clear @s\n'+'\n'.join(f'execute as @a[tag=!wi.bot,scores={{wi.seat={i}}}] run tellraw @a[tag=wi.reader] ["",{{"text":"{i:02}  ","color":"gold"}},{{"selector":"@s"}},{{"text":"  死亡 "}},{{"score":{{"name":"@s","objective":"wi.dead"}}}},{{"text":" 次  "}},{{"text":"{status}","color":"{color}"}}]' .replace('tag=!wi.bot,',f'tag=!wi.bot,{guard},') for i in range(1,13) for guard,status,color in [('tag=wi.fallen','死亡','red'),('tag=!wi.fallen,tag=wi.out','已离场','gray'),('tag=!wi.fallen,tag=!wi.out,gamemode=spectator','观战','yellow'),('tag=!wi.fallen,tag=!wi.out,gamemode=!spectator','存活','green')]))
    pre('quest/list','tag @s add wi.reader')
    post('quest/list','tag @s remove wi.reader\nexecute if entity @s[tag=wi.dm] run tellraw @s {"text":"‹ 返回参与者名单","color":"gold","click_event":{"action":"run_command","command":"/trigger wi set 401"}}')
    wanted='@a[tag=wi.player,tag=!wi.out,gamemode=!spectator,scores={wi.wanted=1}]'
    fn('warden/hunt','execute if score #huntNight wi.sys matches 1 run return 0','scoreboard players set #huntNight wi.sys 1','scoreboard players set #sealed wi.sys 0',
        'execute in minecraft:overworld run function wi:hall/close_rooms','tellraw @a {"text":"全岛通缉 · 暂停归寝，请协助典狱长击杀红框目标。解除全部通缉后恢复。","color":"red"}')
    fn('warden/resume','scoreboard players set #huntNight wi.sys 0','execute if score #day wi.sys matches 1..2 run return run function wi:warden/call','execute in minecraft:overworld run function wi:hall/open_rooms')
    pre('warden/start','scoreboard players set #huntNight wi.sys 0')
    for k in ('warden/dawn','warden/call','warden/curfew','warden/seal','warden/sleep','warden/meet','warden/backup'):
        pre(k,f'execute if score #phase wi.sys matches 2 if entity {wanted} run return run function wi:warden/hunt')
    replace('warden/night','time set night',f'time set night\nexecute if entity {wanted} run return run function wi:warden/hunt')
    replace('warden/tick','execute unless score #phase wi.sys matches 1..2 run return 0',f'execute unless score #phase wi.sys matches 1..2 run return 0\nexecute if score #phase wi.sys matches 2 if entity {wanted} run return run function wi:warden/hunt\nexecute if score #phase wi.sys matches 2 if score #huntNight wi.sys matches 1 run return run function wi:warden/resume')
    for i in range(1,8):
        replace(f'warden/person{i}','发布通缉 · ', '全员协助击杀红框目标，通缉解除前无法归寝 · ')
    post('tick',f'''execute if score #hall wi.sys matches 1 if score #started wi.sys matches 1 if score #tick wi.sys matches 0 run function wi:round/refresh''')
    fn('round/refresh',f'team join wi_red {wanted}',f'effect give {wanted} glowing 2 0 true',
       'execute as @a[team=wi_red] unless score @s wi.wanted matches 1 run team leave @s',
       'execute if score #phase wi.sys matches 1..2 as @a[tag=wi.player,tag=!wi.out,tag=!wi.exchange,tag=!wi.bot,gamemode=adventure] at @s run function wi:round/recover')
    fn('round/recover','execute unless score @s wi.pick matches 1..13 run return 0','execute if entity @s[nbt={Health:0.0f}] run return 0',
       'execute unless function wi:round/space run return 0','function wi:wand',
       'execute if function wi:round/space unless items entity @s inventory.* carrot_on_a_stick[custom_data~{wi_lens:1b}] unless items entity @s hotbar.* carrot_on_a_stick[custom_data~{wi_lens:1b}] unless items entity @s weapon.offhand carrot_on_a_stick[custom_data~{wi_lens:1b}] run function wi:field/lens')
    fn('round/space',[f'execute unless items entity @s {group}.{i} * run return 1' for group,count in [('hotbar',9),('inventory',27)] for i in range(count)],'return 0')


    pre('hall/open_rooms','execute if score #phase wi.sys matches 2 if score #huntNight wi.sys matches 1 run return run function wi:hall/close_rooms')
    pre('warden/scan','execute if score #huntNight wi.sys matches 1 run return 0')
    pre('reset','scoreboard players set #huntNight wi.sys 0')
    replace('warden/hunt','execute in minecraft:overworld run function wi:hall/close_rooms','execute in minecraft:overworld as @a[tag=wi.player,tag=!wi.out,gamemode=adventure,x=-39,y=108,z=-62,dx=6,dy=5,dz=54] at @s run tp @s -30.5 108 ~\nexecute in minecraft:overworld run function wi:hall/close_rooms')
    pre('staff/respawn','execute if score #hall wi.sys matches 1 unless score #started wi.sys matches 1 run return 0')
    for i in range(4):
        k=f'field/submit{i}'
        write(k,re.sub('再交付。岗位[^"]*','再交付。',get(k)))
