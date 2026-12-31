# build.py DISC1.bin BIOS_IN.bin BIOS_OUT.bin   puts the rescue and the new story into a BIOS image
import sys,struct,pickle,os

import config
if len(sys.argv)==4: config.DISC=sys.argv[1]
from mkbios import Asm,BASE,SAVE
from fields import F
import rescue as R, alive, mkbios
def ids():
    from iso import Disc; import zlib
    p=os.path.join(config.CACHE,'ids.pkl')
    if os.path.exists(p): return pickle.load(open(p,'rb'))
    D=Disc(config.DISC); fl={k:(a,z) for k,a,z in D.walk()}
    b=zlib.decompressobj(31).decompress(D.read(*fl['/FIELD/FIELD.BIN;1'][:2])[8:])
    o=b.find(struct.pack('<II',*fl['/FIELD/ANCNT1.DAT;1'][:2])); base=o-646*24; r={}
    lba={v[0]:k.split('/')[-1][:-6] for k,v in fl.items() if k.startswith('/FIELD/') and '.DAT' in k}
    for i in range(800):
        if base+24*i+8>len(b): break
        a,=struct.unpack_from('<I',b,base+24*i)
        if a in lba: r.setdefault(lba[a],i)
    pickle.dump(r,open(p,'wb')); return r
ID=0x8009a05c
def handler(movie,index,tab,mul,sh,bits,flush=False):
    # movie table word checked every time; then the scene number picks at most one row
    a=Asm(0); regs=['at','v0','v1','a0','a1']; ga,gw,ad,old,new=movie
    s=lambda f: a.w.append(f); N=R_
    for n,r in enumerate(regs): a.sw(r,SAVE+4*n,'zero')
    if flush:
        # The game swaps code in and out without clearing the instruction cache. Sony's kernel happens to push the old
        # lines out; the open one does not, and FF7 dies after the first final battle. So clear it at every screen refresh.
        a.lui('k0',0x1f80); a.lw('v0',0x1070,'k0'); a.nop(); a.i(12,'v0','v0',1); a.beq('v0','zero','fresh'); a.nop()
        s(0x40036000); a.lui('at',0xfffe); a.li('a0',0x1e90c); a.sw('a0',0x130,'at'); a.lui('v0',1); s(0x40826000); a.addiu('v0','zero',0); a.nop()
        a.L('line')
        for q in range(0,0x80,16): a.sw('zero',q,'v0')
        a.addiu('v0','v0',0x80); a.addiu('a1','v0',-0x1000); a.bne('a1','zero','line'); a.nop()
        s(0x40806000); a.nop(); a.addiu('a0','a0',0x7c); a.sw('a0',0x130,'at'); s(0x40836000); a.nop(); a.nop()
        a.L('fresh')
    a.lui('k0',0x800a)
    a.lw('v0',ga-0x800a0000,'k0'); a.li('v1',gw); a.bne('v0','v1','scene'); a.lw('v0',ad-0x800a0000,'k0')
    a.addiu('v1','zero',old); a.bne('v0','v1','scene'); a.addiu('v1','zero',new); a.sw('v1',ad-0x800a0000,'k0')
    a.L('scene')
    a.i(37,'k0','v0',ID-0x800a0000); a.li('v1',index)
    # small hash of the scene number: ((n>>mul)+(n>>sh))&mask ; every row is verified, so other scenes are harmless
    s(2<<16|4<<11|mul<<6|2)                                                            # srl a0,v0,mul  (no multiply: HI/LO are not saved yet)
    s(2<<16|2<<11|sh<<6|2); s(2<<21|4<<16|2<<11|33); a.i(12,'v0','v0',(1<<bits)-1); s(2<<21|3<<16|3<<11|33)     # srl ; andi ; addu v1
    a.lbu('a0',0,'v1'); a.li('k0',tab); s(26<<21|4<<16|26<<11|33)                      # row = tab + 4*n, n stored in words
    s(4<<21|26<<16|26<<11|33); s(4<<21|26<<16|26<<11|33); s(4<<21|26<<16|26<<11|33)
    a.lw('v0',0,'k0'); a.lw('v1',4,'k0'); a.lw('a0',0,'v0'); a.lw('a1',8,'k0')
    a.bne('a0','v1','done'); a.lw('v1',12,'k0'); a.lw('a0',0,'a1'); a.nop()
    a.bne('a0','v1','done'); a.nop(); a.lw('v1',16,'k0'); a.nop()
    # list: length (0 = end), address low, address high, bytes
    a.L('item')
    a.lbu('a0',0,'v1'); a.lbu('v0',1,'v1'); a.beq('a0','zero','done'); a.lbu('a1',2,'v1'); a.addiu('v1','v1',3)
    s(5<<16|5<<11|8<<6); s(5<<21|2<<16|2<<11|33); a.lui('a1',(BASE+0x8000)>>16); s(5<<21|2<<16|2<<11|33); a.addiu('v0','v0',((BASE&0xffff)^0x8000)-0x8000)
    a.L('copy')
    a.lbu('a1',0,'v1'); a.addiu('v1','v1',1)
    a.sb('a1',0,'v0'); a.addiu('a0','a0',-1)
    a.bne('a0','zero','copy'); a.addiu('v0','v0',1)
    a.beq('zero','zero','item'); a.nop()
    a.L('done')
    for n,r in enumerate(regs): a.lw(r,SAVE+4*n,'zero')
    a.lui('k0',0); a.addiu('k0','k0',0xC80); a.jr('k0'); a.nop()
    return a.out()
R_=None
def build(src,dst,patches,movie):
    b=bytearray(open(src,'rb').read()); op=b'OpenBIOS' in b; CODE,ROOM=(0x3B300,175000) if op else (0x61E20,8656)
    stub=struct.pack('<4I',0x3c1a0000,0x275a0c80,0x03400008,0); assert b.count(stub)==1; at=b.index(stub)
    I=ids(); flds=list(dict.fromkeys(p[0] for p in patches)); V=0xBFC00000
    bits,mul,sh=next((bt,m,q) for bt in (4,5,6,7,8) for m in range(1,11) for q in range(0,11) if len({((I[f]>>m)+(I[f]>>q))&((1<<bt)-1) for f in flds})==len(flds))
    M=(1<<bits); hl=len(handler(movie,V+4,V+4,mul,sh,bits,op)); index=CODE+hl; tab=index+M; lists=tab+20*(1+len(flds)); idx=bytearray(M); lst=b''
    rows=struct.pack('<5I',V,0xffffffff,V,0,V)                                         # row 0 never matches
    for j,f in enumerate(flds):
        o=F[f]; w=lambda q:struct.unpack_from('<I',o,q)[0]; mine=[p for p in patches if p[0]==f]; img=bytearray(o)
        for _,t,n in mine: img[t:t+len(n)]=n
        # store only what differs from the game: runs joined over gaps of 3 bytes or less, longest last (it holds the guard word)
        runs=[]
        for q in (q for q in range(len(o)) if img[q]!=o[q]):
            if runs and q-runs[-1][1]<=3 and q-runs[-1][0]<255: runs[-1][1]=q+1
            else: runs.append([q,q+1])
        cut=sorted(((p,bytes(img[p:q])) for p,q in runs),key=lambda c:len(c[1]))
        end=(len(o)-4)&~3
        while w(end)==0 or img[end:end+4]!=o[end:end+4]: end-=4
        t,n=cut[-1]; c=[q for q in range((t+3)&~3,t+len(n)-3,4) if img[q:q+4]!=o[q:q+4]] or [q for q in range(t&~3,t+len(n),4) if img[q:q+4]!=o[q:q+4]]
        rows+=struct.pack('<5I',BASE+end,w(end),BASE+c[-1],w(c[-1]),V+lists+len(lst)); idx[((I[f]>>mul)+(I[f]>>sh))&(M-1)]=5*(j+1)
        for t,n in cut: lst+=struct.pack('<BH',len(n),t)+n
        lst+=b'\0'
    body=handler(movie,V+index,V+tab,mul,sh,bits,op)+bytes(idx)+rows+lst
    print('scenes',len(flds),'handler',hl,'hash',(mul,sh,M),'total',len(body),'of',ROOM); assert not any(b[CODE:CODE+len(body)]) and len(body)<=ROOM
    b[CODE:CODE+len(body)]=body; v=V+CODE; b[at:at+16]=struct.pack('<4I',0x3c1a0000|v>>16,0x375a0000|v&0xffff,0x03400008,0); open(dst,'wb').write(b)
if __name__=='__main__':
    src=sys.argv[2]; build(src,sys.argv[3],[p for p in R.rescue() if p[0]!='LOSIN2']+alive.story(),R.MOVIE[0])
