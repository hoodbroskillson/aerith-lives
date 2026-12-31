import sys,os

from mkbios import *
from script import scripts
def ptr(fld,ent,scr,to):          # point an entity's script at new code
    _,_,o=load(fld); s=o[28:]; ne=s[2]; na=struct.unpack_from('<H',s,6)[0]
    return 32+8*ne+4*na+64*ent+2*scr, struct.pack('<H',to)
w=lambda v:struct.pack('<h',v).hex()
def say(win,x,y,cx,cy,slot): return f'50{win:02x}{w(x)}{w(y)}{w(cx)}{w(cy)}40{win:02x}{slot:02x}'
CLOUD,AERITH='\x01','\x02'        # name codes, see enc2
def txt(fld,slot,t):
    t=t.replace('…','...'); b=enc(t.replace(CLOUD,'').replace(AERITH,'')); b=(b'\xea' if CLOUD in t else b'\xed' if AERITH in t else b'')+b+b'\xff'
    _,_,o=load(fld); at=table(o)[slot]; assert len(b)<=size(o,at)+1,(slot,len(b),size(o,at)+1)
    return fld,at,b
CX,CY,AX,AY=[int(v) for v in os.environ.get('POS','-230,-1800,-130,-1730').split(',')]
MOVIE=[(0x8009a5dc,268502,0x8009a5ec,1041,int(os.environ.get('CUT','305')))]
def region(fld,lo,hi,ents):       # ents: list of (entity, script or None, code); packed one after another
    s=scripts(load(fld)[2])[0]; body=b''; ptrs=[]
    for e,k,c in ents:
        if k is not None: ptrs.append((e,k,lo+len(body)))
        body+=bytes.fromhex(c.replace(' ',''))
    assert len(body)<=hi-lo,(fld,hex(lo),len(body),hi-lo)
    body+=b'\x00'*(hi-lo-len(body))
    out=[(fld,28+lo,body)]
    for e,k,a in ptrs:
        off,b=ptr(fld,e,k,a); out.append((fld,28+off,b))
    return out
def rescue(battle=True):
    P=[]
    # ANCNT3
    F='ANCNT3'
    P+=region(F,0x22f,0x276,[(0,None,
        '3301 4a01 0301c3 0303c3 0302c3 0301c4 0302c4 0303c5 0304c3 242300'
        +('70009f02' if battle else '243c00')+'0301c5 0302c5 81200 0a202 6078028c006f00110000 1000'.replace(' ',''))])
    P+=region(F,0x27e,0x361,[
        (1,3,'c701 a50000'+w(CX)+w(CY)+'5f010b00 b300c0 f100710140 6b0000fafafa800600 240400 6b0000fafafa1005ff 243c00'+say(0,150,10,130,41,0x63)+'00'),
        (1,4,'b40000400f01 ac'+say(0,140,10,150,57,0x64)+'00'),
        (1,5,'b40000400f01 ac'+say(0,140,10,160,57,0x7a)+'242000'+'00')])
    P+=region(F,0x377,0x3b6,[
        (2,None,'b30038 1000'),
        (2,3,say(2,150,150,110,41,0x67)+'00'),
        (2,4,say(2,140,150,150,57,0x68)+'00'),
        (2,5,say(2,140,150,150,57,0x78)+'cd0103 cf03 c803'+'00')])
    P+=[code(F,0x3e2,'5f5f5f'),code(F,0x365,'a50000'+w(AX)+w(AY)+'5f011100'),code(F,0x500,'a400'+'5f'*19)]
    T={0x60:'Sephiroth\n“You broke my hold on you.”',0x61:'Sephiroth\n“She would have died\n by your silence.”',
       0x63:CLOUD+'\n“Not this time.”',0x64:CLOUD+'\n“I stood by once.\n Never again.”',
       0x67:AERITH+'\n“...You came.”',0x68:AERITH+'\n“My prayer is done.\n The Planet heard it.”',
       0x6a:'Sephiroth\n“Then live, and watch\n the sky fall.”',0x6b:'“This changes nothing.”',
       0x78:AERITH+'\n“Then I will keep up.\n Lead the way.”',0x7a:CLOUD+'\n“We are leaving.\n All of us.”'}
    P+=[txt(F,k,v) for k,v in T.items()]
    # the next scene no longer says she died
    P+=[txt('LOSIN2',k,v) for k,v in {
        105:CLOUD+'\n“Something moved my hands.\n I nearly hurt Aerith.”',
        107:CLOUD+'\n“Sephiroth burned my town.\n Today he came for Aerith.\n He will not get another try.”',
        119:CLOUD+'\n“Aerith sent her prayer.\n Our part is to make sure\n it has time to work.”'}.items()]
    return P
