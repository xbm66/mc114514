
import mapcheck as mc,zlib,struct
from pathlib import Path
mc.r=Path('dev/魔女岛 · 任务大厅 0.16.0-alpha5')
def tile(x,z):
 h=mc.chunk(x//16,z//16).get('Heightmaps',{}).get('WORLD_SURFACE')
 if h is None:return 0x183047
 i=z%16*16+x%16
 y=((int(h[i//7])>>(9*(i%7)))&511)-65
 name=mc.block(x,y,z)
 if y<120 or name in ['water','ice','air']:return 0x183047
 if 'leaves' in name:return 0x41665c
 if 'grass' in name or 'moss' in name or 'flower' in name:return 0x75a37a
 if 'wood' in name or 'planks' in name or 'log' in name:return 0xc3946e
 return 0x786c80 if y>135 else 0xb0a495
def chunk(tag,body):
 return struct.pack('>I',len(body))+tag+body+struct.pack('>I',zlib.crc32(tag+body))
pixels=b''.join(bytes(1)+b''.join(tile(x,z).to_bytes(3,'big') for x in range(-96,160)) for z in range(-170,150))
Path('fabric/atlas.png').write_bytes(bytes.fromhex('89504e470d0a1a0a')+chunk(b'IHDR',struct.pack('>IIBBBBB',256,320,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(pixels,9))+chunk(b'IEND',b''))
