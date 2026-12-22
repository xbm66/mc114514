"""Original 16px sprites, packed for Java 1.21.11. No graphics dependencies."""
import json,struct,zlib,zipfile
from pathlib import Path
palette=dict(zip('#dkvmhWcCtrgGybBpx','171526 292438 413952 705677 a08299 d6c4b7 fff5d7 14617b 40c7c7 a3fff3 b54b47 e28c48 ffc65f 613e43 425097 7f91df da6c96 914064'.split()))
sprites={
'camera':[
'................',
'.....####.......',
'..##.#GWG#..###.',
'.#hh##ggg###Gr#.',
'#WhhhhhhhhhhWWh#',
'#hvmv#####vmvvv#',
'#kk##hhhhh##dkr#',
'#d#hWmkkkmhh#kd#',
'#d#hk#CCc#km#kd#',
'#d#hkCtCcckv#kk#',
'#k#mkcCccdkk#dd#',
'#vk#mkdddkm#kkv#',
'#hhk##vmv##khhv#',
'.#vvvk###kkvvv#.',
'..############..',
'................'],
'photo':[
'................',
'..############..',
'..#WWWWWWWWWh#..',
'..#WbbbbbbBWh#..',
'..#WbBWWbbBWh#..',
'..#WBBGgBBBWh#..',
'..#WpBBBBppWh#..',
'..#WpxxppkxWh#..',
'..#WkkdkdkdWh#..',
'..#WdCCtCccWh#..',
'..#WcctCcccWh#..',
'..#WWWWWWWWWm#..',
'..#WWWhhhWWWm#..',
'..#hhhhhhhhhM#..'.replace('M','m'),
'..############..',
'................']}
# Pixel art for field tools, physical evidence and the interview receipt.
sprites.update({
'lens':[
'....#####.......',
'..##yyGGG##.....',
'.#yG#####rG#....',
'.#G#tWttC#r#....',
'#y#tWWtCCc#G#...',
'#y#WWtCCcc#G#...',
'#G#ttCCccB#r#...',
'#G#CCCccBb#r#...',
'.#r#ccBbb#r#....',
'.#Gr#####rG#....',
'..##Grrr##Gy#...',
'....#####.#Gv#..',
'...........#vm#.',
'............#vk#',
'.............#G#',
'..............#.'],
'seal':[
'................',
'................',
'..############..',
'.#WWhhhhhhhhhy#.',
'.#h#WWWWWWWWhG#.',
'.#Wh#WWWWWW#hy#.',
'.#WWh#hhhh#WWy#.',
'.#hWWh####hWWh#.',
'.#Whh#prrr#hhy#.',
'.#hh#rpyrGr#hy#.',
'.#h#hrGyrGrh#G#.',
'.#yyy#rrr#yyyG#.',
'..####r#r#####..',
'.....#r#r#......',
'.....##.##......',
'................'],
'leaf':[
'...#########....',
'..#WWWWWWWhG#...',
'..#WhhhhhhhyG#..',
'..#WBbbWWWh###..',
'..#WWWWWWWWWh#..',
'..#WvvvvvvWWh#..',
'..#WWWWWWWWWh#..',
'..#WvvvvWWWWh#..',
'..#WWWWWWWWh#...',
'..#WvvvvvvWWh#..',
'..#WWWWWWWWWh#..',
'..#WWWWBbbWWh#..',
'..#hhhhhhhhhh#..',
'..#yy#yy#yyyG#..',
'...##.##.####...',
'................'],
'film':[
'................',
'.........#####..',
'......###h#h#k#.',
'...###h#k#####..',
'.##h#k###bBBB#..',
'.#k###b#bBtBbk#.',
'.##bBBB#bbBB#h#.',
'.#bBtBb#bb##k#..',
'.#bbBBb###h##...',
'.#bb###h#k#.....',
'.###h#k###......',
'.#h#k##.........',
'..###...........',
'................',
'................',
'................'],
'recipe':[
'................',
'..###########...',
'.#yyGyyyyyyGy#..',
'.#Wh#WWWWWWWh#..',
'..##WWWrWWWhh#..',
'...#WhrrrWWhh#..',
'...#WrrpprWhh#..',
'...#WhrrrWWhh#..',
'...#WWWWWWWhh#..',
'...#WvvvvvWhh#..',
'...#WvvvWWWhh#..',
'..##########h#..',
'.#hyGyyyyyyG##..',
'.#yGrrrrrrrG#...',
'..##########....',
'................'],
'report':[
'.....######.....',
'..###GyhhyG###..',
'.#xrr######rrx#.',
'.#rWWhhhhhWWWx#.',
'.#rWWWWWWWWWhx#.',
'.#rWCWWvvvvWhx#.',
'.#rWcWWWWWWhhx#.',
'.#rWCWWvvvvWhx#.',
'.#rWcWWWWWWWhx#.',
'.#rWCWWvvWWWyx#.',
'.#rWcWWWWWWhGx#.',
'.#rWWWWWWWhGxx#.',
'.#rhhhhhhhGxxx#.',
'.#xxxxxxxxxxxx#.',
'..############..',
'................'],
'receipt':[
'................',
'................',
'................',
'..############..',
'.#yWWWWWWWWWGy#.',
'.#GWBWvvvvWBWG#.',
'..#WBWWWWWWBW#..',
'...#BWWWWCWB#...',
'..#WBWCWCWWBW#..',
'.#yWBWWCWWWBWy#.',
'.#GhhhhhhhhhhG#.',
'..############..',
'................',
'................',
'................',
'................']})
def png(rows):
    assert len(rows)==16 and all(len(row)==16 for row in rows)
    def num(i):return struct.pack('>I',i)
    def chunk(key,data):return num(len(data))+key+data+num(zlib.crc32(key+data))
    data=b''.join(bytes(1)+b''.join(bytes(4) if ch=='.' else bytes.fromhex(palette[ch]+'ff') for ch in row) for row in rows)
    return bytes.fromhex('89504e470d0a1a0a')+chunk(b'IHDR',num(16)*2+bytes([8,6,0,0,0]))+chunk(b'IDAT',zlib.compress(data))+chunk(b'IEND',b'')
def build():
    with zipfile.ZipFile(Path('dist')/'WitchIsland-Art-1.21.11.zip','w',compression=8) as z:
        def add(p,d):z.writestr(p,json.dumps(d,ensure_ascii=False).encode('utf8'))
        for k in [f'role{i}' for i in range(8,17)]+[f'spell{i}' for i in range(1,14)]:
            add(f'assets/wi/items/{k}.json',{'model':{'type':'minecraft:model','model':'wi:item/'+k}})
            add(f'assets/wi/models/item/{k}.json',{'parent':'minecraft:item/'+('handheld' if k.startswith('spell') else 'generated'),'textures':{'layer0':'wi:item/'+k}})
            z.write(Path('item_art')/(k+'.png'),f'assets/wi/textures/item/{k}.png')
        add('pack.mcmeta',{'pack':{'description':'魔女岛 · 调查簿与角色道具','min_format':[75,0],'max_format':[75,0]}})
        for k,rows in sprites.items():
            add(f'assets/wi/items/{k}.json',{'model':{'type':'minecraft:model','model':'wi:item/'+k}})
            add(f'assets/wi/models/item/{k}.json',{'parent':'minecraft:item/generated','textures':{'layer0':'wi:item/'+k}})
            z.writestr(f'assets/wi/textures/item/{k}.png',png(rows))
if __name__=='__main__':build()
