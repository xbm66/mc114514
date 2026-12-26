
# Public floor plans from block geometry only
import mapcheck as mc,struct,zlib,sys
from pathlib import Path
mc.r=Path(sys.argv[1] if len(sys.argv)>1 else 'dev/魔女岛 · 任务大厅 0.16.0-alpha5')
def chunk(tag,body):
    return struct.pack('>I',len(body))+tag+body+struct.pack('>I',zlib.crc32(tag+body))
def tile(x,z,y):
    blank=0x152639
    if y==108 and not (-43<=x<=14 and -94<=z<=-4 ):return blank
    if y==108 and x>-22 and z>-65:return blank
    if y==125 and -24<=x<=-12 and 4<=z<=10:return blank
    floor=mc.block(x,y-1,z)
    if floor in ('air','water','cave_air','dirt','grass_block','stone','bedrock'):return blank
    foot=mc.block(x,y,z)
    if foot.endswith('_door'):return 0xffce83
    if foot=='ladder':return 0x71dac3
    if foot not in ('air','cave_air','light') and not foot.endswith('_carpet'):
        return 0x29374b if mc.block(x,y+1,z)!='air' else 0x556077
    if 'wool' in floor or 'carpet' in foot:return 0xc68c75
    if 'wood' in floor or 'planks' in floor:return 0xb79d81
    return 0x73939b
for k,(x0,z0,w,y) in enumerate([(-58,-144,116,108),(-55,-115,100,125),(-46,-82,80,137)],1):
    h=w*5//4
    pixels=b''.join(bytes(1)+b''.join(tile(x,z,y).to_bytes(3,'big') for x in range(x0,x0+w)) for z in range(z0,z0+h))
    Path(f'fabric/floor{k}.png').write_bytes(bytes.fromhex('89504e470d0a1a0a')+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(pixels,9))+chunk(b'IEND',b''))
