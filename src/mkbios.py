# Shared pieces: a tiny MIPS assembler, the patch addresses, and helpers for replacing lines and script code.
import struct,sys

from field import load
from text import table,size
BASE=0x80114fe4            # where the game unpacks a field file
CODE,ROOM=0x61E20,8656     # blank area in Sony's ROM; OpenBIOS: 0x3B300, 175,000 bytes
SAVE=0x40                  # unused low RAM words for saved registers
R={n:i for i,n in enumerate('zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3'.split())}; R|={'k0':26,'k1':27}
class Asm:
    def __init__(s,org): s.org=org; s.w=[]; s.lab={}; s.fix=[]
    def L(s,n): s.lab[n]=len(s.w)
    def i(s,op,rs,rt,imm): s.w.append(op<<26|R[rs]<<21|R[rt]<<16|imm&0xffff)
    def lui(s,t,v): s.i(15,'zero',t,v)
    def li(s,t,v): s.lui(t,v>>16); s.i(13,t,t,v)
    def lw(s,t,o,b): s.i(35,b,t,o)
    def lbu(s,t,o,b): s.i(36,b,t,o)
    def sw(s,t,o,b): s.i(43,b,t,o)
    def sb(s,t,o,b): s.i(40,b,t,o)
    def addiu(s,t,b,v): s.i(9,b,t,v)
    def br(s,op,a,b,l): s.fix.append((len(s.w),l)); s.i(op,a,b,0)
    def beq(s,a,b,l): s.br(4,a,b,l)
    def bne(s,a,b,l): s.br(5,a,b,l)
    def jr(s,r): s.w.append(R[r]<<21|8)
    def nop(s): s.w.append(0)
    def out(s):
        for at,l in s.fix: s.w[at]|=(s.lab[l]-at-1)&0xffff
        return struct.pack(f'<{len(s.w)}I',*s.w)
def enc(t):
    m={'\n':0xE7,'“':0xB2,'”':0xB3}
    return bytes(m[c] if c in m else ord(c)-32 for c in t)
def line(fld,slot,t):                      # replace one dialogue entry
    _,_,o=load(fld); at=table(o)[slot]; new=enc(t)+b'\xff'
    assert len(new)<=size(o,at)+1,(fld,slot,len(new),size(o,at)+1)
    return fld,at,new
def code(fld,off,hx): return fld,28+off,bytes.fromhex(hx)   # script offsets as script.py prints them
