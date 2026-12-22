"""Prepare the seven starting entrances in a clean copy of the island region."""
import io, zlib
import nbtlib as n

def open_cells(src,dst):
    assert src.resolve()!=dst.resolve()
    region='region/r.-1.-1.mca'
    raw=bytearray((src/region).read_bytes())
    bars={'minecraft:waxed_'+s+'copper_bars' for s in ('','exposed_','weathered_','oxidized_')}
    def read(buf,cz):
        index=4*((-2)%32+32*(cz%32))
        offset=int.from_bytes(buf[index:index+3],'big')*4096
        size=int.from_bytes(buf[offset:offset+4],'big')
        assert offset and buf[offset+4]==2
        chunk=n.File.parse(io.BytesIO(zlib.decompress(buf[offset+5:offset+4+size])))
        return index,offset,chunk
    def process(chunk,cz,verify):
        changed=0
        for section in chunk['sections']:
            sy=int(section['Y'])
            if sy not in (6,7):continue
            state=section['block_states']
            if not verify:state['data']=state['data'].copy()
            names=[str(p['Name']) for p in state['palette']]
            bits=max(4,(len(names)-1).bit_length())
            per=64//bits
            for seat in range(1,8):
                for z in range(-8*seat-4,-8*seat-1):
                    if z//16!=cz:continue
                    for y in range(108,113):
                        if y//16!=sy:continue
                        for x in (-32,-31):
                            j,k=divmod((y%16)*256+(z%16)*16+x%16,per)
                            shift=k*bits
                            word=int(state['data'][j])
                            mask=(1<<bits)-1
                            name=names[(word>>shift)&mask]
                            if verify:
                                assert name not in bars,(x,y,z,name)
                                if y<=110:assert name=='minecraft:air',(x,y,z,name)
                            elif name in bars:
                                state['data'][j]=(word&~(mask<<shift))|(names.index('minecraft:air')<<shift)
                                changed+=1
        return changed
    total=0
    for cz in range(-4,0):
        i,off,c=read(raw,cz)
        total+=process(c,cz,False)
        stream=io.BytesIO()
        c.write(stream)
        payload=b'\x02'+zlib.compress(stream.getvalue(),9)
        data=len(payload).to_bytes(4,'big')+payload
        sectors=raw[i+3]
        if len(data)>4096*sectors:
            off=len(raw)
            assert not off%4096
            sectors=(len(data)+4095)//4096
            raw[i:i+4]=(off//4096).to_bytes(3,'big')+bytes([sectors])
        raw[off:off+4096*sectors]=data.ljust(4096*sectors,b'\0')
    assert total==91,total
    (dst/region).write_bytes(raw)
    check=(dst/region).read_bytes()
    for cz in range(-4,0):process(read(check,cz)[2],cz,True)
    print('Verified 7 entrances, removed',total,'copper bars')
