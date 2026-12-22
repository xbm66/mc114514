"""Generate original pixel sprites for the 13 spell models. Run from witch-island with Pillow."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from math import sin,cos,pi
titles='魔女杀手 死亡回溯 洗脑 操控液体 视线诱导 灵魂互换 模仿 幻视 点火 怪力 漂浮 千里眼 治疗'.split()
colors='ed2453 32dfdc cd62ff 189afe f84590 46efdc f79e39 9660ff ff5b1b ffbd36 96e3ff 4cf3bb 68e465'.split()
black='#1a102c';white='#fffde3';gold='#ffbe4b';bronze='#b75b29';silver='#d2e7ff';steel='#67719c'
def tint(c,f):return tuple(min(255,int(int(c[i:i+2],16)*f)) for i in (1,3,5))
def line(p,c,w=1):d.line(p,fill=c,width=w,joint='curve')
def disc(x,y,r,c):d.ellipse((x-r,y-r,x+r,y+r),fill=c)
def ring(x,y,r,c,w=1):d.ellipse((x-r,y-r,x+r,y+r),outline=c,width=w)
def poly(p,c,edge=black):
    d.polygon(p,fill=c)
    if edge:line(p+[p[0]],edge,1)
def gem(x,y,r,c):
    for k,v in [(r,black),(r-1,tint(c,.51)),(r-2,c)]:
        if k>=0:disc(x,y,k,v)
    if r>=4:disc(x-1,y-1,1,tint(c,1.48))
    d.point((x-1,y-1),white)
def star(x,y,r,c):
    poly([(x,y-r),(x+1,y-1),(x+r,y),(x+1,y+1),(x,y+r),(x-1,y+1),(x-r,y),(x-1,y-1)],c,None)
    d.point((x,y),white)
def arc(x,y,r,a,b,c,w):d.arc((x-r,y-r,x+r,y+r),a,b,fill=c,width=w)
def sprite(i):
    global d
    im=Image.new('RGBA',(64,64))
    d=ImageDraw.Draw(im)
    c='#'+colors[i-1];dark=tint(c,.53)
    metal,shade=(silver,steel) if i in (1,4,6,8,11,12) else (gold,bronze)
    path=[(7,56),(18,45),(26,37),(45,18)]
    if i in (3,4,8,13):path=[(7,56),(16,47),(21,39),(31,34),(35,26),(45,18)]
    for w,col in [(7,black),(5,shade),(3,metal),(1,white)]:line(path,col,w)
    for t in range(9,19,3):
        line([(t-2,61-t),(t+2,65-t)],black,4)
        line([(t-2,61-t),(t+2,65-t)],c,2)
    gem(6,57,5,c)
    for t in (20,30):
        line([(t-3,60-t),(t+3,66-t)],black,5)
        line([(t-3,60-t),(t+3,66-t)],metal,3)
        line([(t-3,59-t),(t+3,65-t)],white)
    if i==1: # garnet blade
        poly([(33,24),(44,10),(61,2),(54,20),(39,30)],steel)
        poly([(34,24),(47,10),(60,3),(40,25)],silver)
        line([(40,22),(56,7)],white,2)
        poly([(24,13),(34,18),(37,24),(46,28),(50,40),(39,31),(31,26)],metal)
        gem(37,24,6,c);star(51,6,3,white)
    elif i==2: # clock
        for r,v in [(16,black),(14,bronze),(13,gold),(11,black),(10,'#134460')]:disc(45,18,r,v)
        for k in range(12):
            a=k*pi/6
            line([(45+round(q*cos(a)),18+round(q*sin(a))) for q in [8,10]],white,1)
        line([(45,11),(45,18),(51,21)],c,2);gem(45,18,3,gold)
        arc(45,18,17,55,217,c,2);poly([(26,5),(35,6),(30,13)],c)
    elif i==3: # hypnosis
        disc(45,18,16,black);ring(45,18,15,gold,2)
        for k in range(160):
            a=k*.102;r=k*.076
            disc(round(45+cos(a)*r),round(18+sin(a)*r),1,c if k>55 else '#ffa6fc')
        gem(45,18,3,white);gem(57,34,3,c);gem(26,14,3,c)
    elif i==4:
        poly([(55,1),(56,17),(54,26),(48,32),(37,32),(31,26),(31,17),(36,11),(47,7)],dark)
        poly([(54,4),(51,17),(50,25),(44,30),(35,27),(33,19),(37,13)],c,None)
        line([(36,22),(37,16),(43,12),(49,10)],'#90fcff',3)
        arc(43,20,16,5,165,silver,2);gem(27,11,4,'#41e6ff');gem(59,29,3,c)
    elif i==5:
        poly([(24,17),(34,8),(46,6),(54,9),(62,18),(53,26),(44,29),(34,26)],gold)
        poly([(27,17),(39,10),(49,10),(59,17),(49,25),(38,24)],white)
        gem(44,17,9,c);disc(44,17,4,black);disc(42,15,1,white)
        for x in (33,43,53):line([(x,8),(x+(x-43)//3,2)],gold,2)
        gem(49,33,4,c)
    elif i==6:
        for x,y,col in [(39,13,c),(51,23,'#dd77ff')]:
            ring(x,y,11,black,6);ring(x,y,10,col,4);arc(x,y,10,179,305,white,1)
            gem(x,y,4,col)
        line([(42,22),(47,17)],c,3);star(56,6,5,white)
    elif i==7: # twin masks
        for x,y,col,ink in [(28,5,white,black),(42,13,black,gold)]:
            poly([(x,y),(x+9,y+3),(x+19,y),(x+17,y+12),(x+10,y+20),(x+3,y+14)],col,bronze)
            line([(x+3,y+6),(x+7,y+8)],ink,2);line([(x+12,y+8),(x+16,y+6)],ink,2)
            arc(x+10,y+10,4,20,160,ink,2)
        gem(33,31,4,c)
    elif i==8:
        poly([(51,2),(43,9),(41,17),(45,24),(54,26),(62,22),(55,31),(44,34),(33,29),(28,18),(31,9),(40,3)],c)
        arc(45,18,15,91,269,silver,3);star(53,13,9,'#ffbaff');star(26,6,4,white);gem(37,26,4,'#733bf9')
    elif i==9:
        poly([(32,26),(29,14),(36,19),(38,9),(49,1),(47,12),(55,7),(54,17),(61,13),(57,26),(49,33),(40,33)],'#ac153e')
        poly([(33,23),(33,19),(39,23),(44,7),(47,19),(54,14),(52,22),(57,20),(50,31),(39,31)],c,None)
        poly([(38,28),(45,15),(46,25),(51,22),(48,30),(42,32)],'#ffdf49',None);star(44,27,4,white)
        arc(43,21,14,32,151,gold,3)
    elif i==10:
        poly([(23,14),(37,1),(62,26),(49,39)],steel)
        poly([(27,14),(37,5),(58,26),(48,35)],'#3d294e')
        for x,y in [(24,15),(43,34)]:
            line([(x,y),(x+13,y-13)],black,8);line([(x,y),(x+13,y-13)],gold,5);line([(x-1,y-1),(x+12,y-14)],white)
        gem(43,20,7,c);star(43,20,4,white)
    elif i==11:
        poly([(31,30),(24,9),(31,14),(30,3),(42,14),(43,26),(56,22),(62,21),(57,27),(61,29),(45,36)],steel)
        for a,b in [((27,10),(34,27)),((32,5),(40,24)),((59,23),(40,31)),((57,30),(43,34))]:line([a,b],white,4)
        gem(39,25,7,'#499eff');star(51,10,8,c);star(60,5,3,white)
    elif i==12:
        for t,r in [(32,6),(37,8),(43,10),(50,12)]:
            line([(t-r,63-t-r),(t+r,63-t+r)],black,9);line([(t-r,63-t-r),(t+r,63-t+r)],steel,6)
            line([(t-r,62-t-r),(t+r,62-t+r)],silver,2)
        disc(50,14,13,black);ring(50,14,12,gold,2);gem(50,14,10,c);disc(51,14,5,'#12395b');star(48,11,4,white);star(29,10,4,c)
    else:
        for x,y in [(30,22),(40,34)]:
            poly([(x+3,y+6),(x-7,y-4),(x+4,y-3),(x+7,y+5)],'#28995a')
            line([(x-4,y-2),(x+4,y+4)],c,2)
        for k in range(5):
            a=k*2*pi/5-pi/2;x=round(45+cos(a)*10);y=round(17+sin(a)*10)
            disc(x,y,7,black);disc(x,y,6,'#ffbacc');disc(x-1,y-1,4,white)
        gem(45,17,9,'#2baf66');line([(45,12),(45,22)],white,3);line([(40,17),(50,17)],white,3)
    return im
if __name__=='__main__':
    sheet=Image.new('RGB',(1040,370),'#151326')
    labels=ImageDraw.Draw(sheet)
    font=ImageFont.truetype('msyhbd.ttc',18)
    for i,title in enumerate(titles,1):
        icon=sprite(i)
        icon.save(f'item_art/spell{i}.png')
        x=76+(i-1)%7*148+(74 if i>7 else 0);y=8 if i<=7 else 190
        labels.rounded_rectangle((x-68,y,x+68,y+168),12,fill='#27243d',outline='#47405d')
        big=icon.resize((128,128),Image.Resampling.NEAREST)
        sheet.paste(big,(x-64,y+2),big)
        labels.text((x,y+144),title,font=font,anchor='mm',fill='#f7ebd5')
    sheet.save('魔法手杖一览.png')
