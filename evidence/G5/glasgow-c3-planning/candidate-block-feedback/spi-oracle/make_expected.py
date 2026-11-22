"""Build host and pin expectations without reading any candidate simulation outputs."""
from pathlib import Path
from binascii import crc_hqx
import json
base=json.loads(Path('frozen/host-transcript.json').read_text()); wf=json.loads(Path('frozen/windows.json').read_text()); m=json.loads(Path('source-identities.json').read_text()); vf=json.loads(Path('frozen/input/vector.json').read_text()); tx=bytes.fromhex(vf['arm_tx_bytes_hex'])
def reply(op,body,rc=0):
    h=bytes([op|0x80,len(body),rc])+body
    return (h+crc_hqx(h,0xffff).to_bytes(2,'little')).hex()
def status(cap,sticky=0):
    valid=int(cap==16);fault=1-valid
    return dict(state=6 if valid else 8,image_valid=valid,armed=0,sticky=int(sticky!=0),partial_rx=fault,reason=1 if valid else 0x17,sticky_reason=sticky,declared_len=256 if valid else 0,accepted_len=256,armed_tx=16,consumed_tx=16,armed_rx=cap,initialized_rx=cap,run_ticks=5049 if valid else 4992)
layout=list(zip('state image_valid armed sticky partial_rx reason sticky_reason declared_len accepted_len armed_tx consumed_tx armed_rx initialized_rx run_ticks'.split(), (0,4,5,6,7,12,20,28,44,60,65,70,75,80),(4,1,1,1,1,8,8,16,16,5,5,5,5,21)))
def pack(d):return sum(d[k]<<bit for k,bit,w in layout).to_bytes(16,'little')
origin=wf[0]['cs_fall_ps']; d={
 'schema':'tt-spi-digital-oracle-1', 'commit':Path('commit.txt').read_text().strip(), 'rtl_sha256':{Path(p).name:v['sha256'] for p,v in m.items() if p.startswith('rtl/')},'top':'tt_um_g3_c128_256','image_sha256':m['frozen/input/img.bin']['sha256'],
 'model':{'board_run':False,'ena':1,'clk_hz':20000000,'wire':'P1 MOSI <-> P2 MISO, ideal zero-delay tran, tri1 pullups; P0 SCK, P3 CS_n','sck_within_byte_hz':1000000,'active_oe_mask':11,'sample':'positive SCK transition with CS_n low; MSB first. No P2 output enable after reset.'},
 'host':{'request':'OP LEN PAYLOAD... CRC_LO CRC_HI','reply':'OP|0x80 LEN STATUS RESULT... CRC_LO CRC_HI','crc':'CRC-16/CCITT-FALSE, init FFFF poly 1021 no final xor. CRC covers all preceding bytes of each frame. LEN excludes status and CRC.','handshake':'rst_n low for 8 falling edges, then high; wait 4 falling edges. For each byte send/receive low nibble then high, transfer on rising clk; req UI[4] valid, UO[4] ready, UI[3:0] data; reply UI[5] ready UO[5] valid UO[3:0] data. After START reply wait for UO[6] high then low and two falling clock edges before next frame.'},
 'pins':{'cs_windows':16,'rising_samples':128,'rising_samples_per_window':[8]*16,'mosi_hex':tx.hex(),'miso_hex':tx.hex(),'sck_at_cs_assertion':[w['sck_at_assertion'] for w in wf], 'time_origin':'ps relative to first falling CS edge, for this exact simulated clock/fixture only','windows':[{'index':w['index'],'cs_fall_ps':w['cs_fall_ps']-origin,'cs_rise_ps':w['cs_rise_ps']-origin,'rising_ps':[x-origin for x in w['sample_edges_ps']],'sample_bits_msb_first':w['mosi']} for w in wf]}, 'cases':{}}
for cap in (16,15):
    frames=Path(f'cap{cap}/requests.hex').read_text().splitlines(); seq=[]
    if cap==16: assert frames==[r['request_hex'] for r in base]
    for i,s in enumerate(frames):
        f=bytes.fromhex(s); op=f[0]; st=0; result=None
        if op==1:
            sticky=5 if i==25 else 0; result=pack(status(cap,sticky)); rr=reply(op,result)
        elif op==0x22:
            off,n=f[2:4]; st=5 if off+n>cap else 0; result=b'' if st else tx[off:off+n]; rr=reply(op,result,st)
        else: rr=base[i]['reply_hex']
        if cap==16: assert rr==base[i]['reply_hex']
        row={'frame':i,'request_hex':s,'expected_reply_hex':rr}
        if op==0x21: row['wait_after_reply']='run_high_then_low'
        if op==1: row['expected_status_fields']=status(cap,sticky)
        if op==0x22: row.update(offset=off,count=n,expected_read_status=st,expected_read_hex=result.hex(),expected_RAM_reads=0 if st else n)
        seq.append(row)
    d['cases'][str(cap)]={'capacity':cap,'frames':seq,'expected_terminal':{'done':int(cap==16),'fault':int(cap!=16),'ticks':status(cap)['run_ticks'],'reason':status(cap)['reason'],'completed_rx_bytes':cap,'consumed_tx_bytes':16},'expected_rx_commit_edges':cap,'expected_rx_overflow_edges':16-cap,'expected_shifted_bytes':16,'expected_readable_prefix_hex':tx[:cap].hex()}
Path('expected-vector.json').write_text(json.dumps(d,indent=2)+'\n')
