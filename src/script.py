# Field script decoder: opcodes and arguments per entity/script. Dialogue is shown by slot number only.
import struct,sys

from field import load
T='''RET1 REQ3 REQSW3 REQEW3 PREQ3 PRQSW3 PRQEW3 RETTO2 JOIN2 SPLIT15 SPTYE6 GTPYE6 x0C1 x0D1 DSKCG2 SPECIAL0
JMPF2 JMPFL3 JMPB2 JMPBL3 IFUB6 IFUBL7 IFSW8 IFSWL9 IFUW8 IFUWL9 x1A1 x1B1 x1C1 x1D1 x1E1 x1F1
MINIGAME11 TUTOR2 BTMD25 BTRLD3 WAIT3 NFADE9 BLINK2 BGMOVIE2 KAWAI0 KAWIW1 PMOVA2 SLIP2 BGPDH5 BGSCR7 WCLS2 WSIZW10
IFKEY4 IFKEYON4 IFKEYOFF4 UC2 PDIRA2 PTURA4 WSPCL5 WNUMB8 STTIM6 GOLDU6 GOLDD6 CHGLD4 HMPMAX1 HMPMAXb1 MHMMX1 HMPMAXc1
MESSAGE3 MPARA5 MPRA26 MPNAM2 x441 MPU5 x461 MPD5 ASK7 MENU4 MENU22 BTLTB2 x4C1 HPU5 x4E1 HPD5
WINDOW10 WMOVE6 WMODE4 WREST2 WCLSE2 WROW3 GWCOL7 SWCOL7 STITM5 DLITM5 CKITM5 SMTRA7 DMTRA8 CMTRA10 SHAKE8 NOP1
MAPJUMP10 SCRLO2 SCRLC5 SCRLA6 SCR2D6 SCRCC1 SCR2DC9 SCRLW1 SCR2DL9 MPDSP2 VWOFT7 FADE9 FADEW1 IDLCK4 LSTMP3 SCRLP6
BATTLE4 BTLON2 BTLMD3 PGTDR4 GETPC4 PXYZI8 PLUSs4 PLS2s5 MINUSs4 MNS2s5 INCs3 INC2s3 DECs3 DEC2s3 TLKON2 RDMSD3
SETBYTE4 SETWORD5 BITON4 BITOFF4 BITXOR4 PLUS4 PLUSw5 MINUS4 MINUSw5 MUL4 MULw5 DIV4 DIVw5 MOD4 MODw5 AND4
ANDw5 OR4 ORw5 XOR4 XORw5 INC3 INCw3 DEC3 DECw3 RANDOM3 LBYTE4 HBYTE5 TWOBYTE6 SETX7 GETX7 SEARCHX11
PC2 CHAR2 DFANM3 ANIMEa3 VISI2 XYZI11 XYI9 XYZ9 MOVE6 CMOVE6 MOVA2 TURA4 ANIMW1 FMOVE6 ANIMEb3 ANIMxa3
CANIMa5 CANMxa5 MSPED4 DIR3 TURNGEN6 TURN6 DIRA2 GETDIR4 GETAXY5 GETAI4 ANIMxb3 CANIMb5 CANMxb5 ASPED4 xBE1 CC2
JUMP11 AXYZI8 LADER15 OFST12 OFSTW1 TALKR3 SLIDR3 SOLID2 PRTYP2 PRTYM2 PRTYE4 IFPRTYQ3 IFMEMBQ3 MMBUD3 MMBLK2 MMBUK2
LINE13 LINON2 MPJPO2 SLINE16 SIN10 COS10 TLKRb4 SLDRb4 PMJMP3 PMJMPb1 AKAOb15 FCFIX2 CCANM4 ANIMB1 TURNW1 MPPAL11
BGON4 BGOFF4 BGROL3 BGROLb3 BGCLR3 STPAL5 LDPAL5 CPPAL5 RTPAL7 ADPAL10 MPPALb10 STPLS5 LDPLS5 CPPALb8 RTPALb8 ADPALb11
MUSIC2 SOUND5 AKAO14 MUSVT2 MUSVM2 MULCK2 BMUSC2 CHMPH4 PMVIE2 MOVIE1 MVIEF3 MVCAM2 FMUSC2 CMUSC8 CHMST3 GAMEOVER1'''.split()
import re
OP=[re.match(r'(.*?)(1[0-5]|\d)$',t).groups() for t in T]; assert len(OP)==256
SP={0xF5:2,0xF6:3,0xF7:2,0xF8:3,0xF9:1,0xFA:1,0xFB:2,0xFC:2,0xFD:3,0xFE:1,0xFF:1}
fix={'BTMD25':('BTMD2',5),'MPRA26':('MPRA2',6),'MENU22':('MENU2',2),'WSIZW10':('WSIZW',10),'PLS2s5':('PLS2s',5),'HMPMAX1':('HMPMAX',1),'x441':('x44',1),'x461':('x46',1)}
OP=[fix.get(t,(a,int(b))) for t,(a,b) in zip(T,OP)]
def scripts(o):
    s=o[28:]; ne,nm=s[2],s[3]; txt=struct.unpack_from('<H',s,4)[0]; na=struct.unpack_from('<H',s,6)[0]
    names=[s[32+8*i:40+8*i].split(b'\0')[0].decode('latin1') for i in range(ne)]
    p=32+8*ne+4*na
    ent=[struct.unpack_from('<32H',s,p+64*i) for i in range(ne)]
    starts=sorted({x for e in ent for x in e}|{txt})
    return s,names,ent,starts,txt
def dec(s,a,z):
    out=[]
    while a<z:
        c=s[a]; n,l=OP[c]
        if c==0x0F: l=1+SP.get(s[a+1],99)
        if c==0x28: l=s[a+1]
        if l==0 or a+l>z: return out,False
        out.append((a,n,s[a+1:a+l])); a+=l
    return out,True
if __name__=='__main__':
    show='-l' in sys.argv
    for nm in [x for x in sys.argv[1:] if x[0]!='-']:
        _,_,o=load(nm); s,names,ent,starts,txt=scripts(o); bad=tot=0
        if show: print('==',nm)
        for i,e in enumerate(ent):
            if show: print(f'-- {i} {names[i]!r}')
            for k,a in enumerate(e):
                if k and a in e[:k]: continue
                z=min(x for x in starts if x>a); r,ok=dec(s,a,z); tot+=1; bad+=not ok
                if show and not(len(r)==1 and r[0][1]=='RET'):
                    print(f'  s{k}'+('' if ok else ' !!')+': '+' | '.join(f'{x:x}:{n} {b.hex()}'.strip() for x,n,b in r))
        print(nm,'scripts',tot,'bad',bad)
