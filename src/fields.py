"""Every field file, unpacked once and cached. F[name]=bytes"""
import pickle,os,sys,struct

import config
C=os.path.join(config.CACHE,'fields.pkl')
def build():
    from iso import Disc; from field import lzs
    d=Disc(config.DISC); r={}
    for p,a,z in d.walk():
        if p.startswith('/FIELD/') and p.endswith('.DAT;1'):
            try: r[p[7:-6]]=lzs(d.read(a,z))
            except Exception: pass      # a few unused files do not unpack; none is touched here
    pickle.dump(r,open(C,'wb')); return r
F=pickle.load(open(C,'rb')) if os.path.exists(C) else build()
N={0xEA:'{Cloud}',0xEB:'{Barret}',0xEC:'{Tifa}',0xED:'{Aerith}',0xEE:'{Red}',0xEF:'{Yuffie}',0xF0:'{Cait}',0xF1:'{Vincent}',0xF2:'{Cid}',0xF3:'{P1}',0xF4:'{P2}',0xF5:'{P3}',0xE7:'/',0xE8:'//',0xE0:'  ',0xE1:'\t',0xE2:', ',0xE3:'."',0xE4:'..."',0xB2:'"',0xB3:'"',0xA9:'...',0xB5:"'",0xD4:"'",0xD5:"'"}
def text(o,a):
    r='';
    while o[a]!=0xff:
        c=o[a]
        if c in(0xFE,):
            r+='<%02x>'%o[a+1]; a+=2
            if o[a-1]==0xDD: a+=2
            elif o[a-1]==0xE2: a+=4
            continue
        r+=N.get(c,chr(c+32) if c<0x5f else '~%02x'%c); a+=1
    return r
def lines(nm):
    from text import table
    try: return [(i,a,text(F[nm],a)) for i,a in enumerate(table(F[nm]))]
    except Exception: return []
def used(nm):
    """dialogue slots a script really shows -> [(entity name, script no, opcode offset)]"""
    from script import scripts,dec
    o=F[nm]; s,names,ent,st,txt=scripts(o); r={}
    for i,e in enumerate(ent):
        for k,a in enumerate(e):
            if k and a in e[:k]: continue
            for x,n,b in dec(s,a,min(q for q in st if q>a) if any(q>a for q in st) else len(s))[0]:
                if n=='MESSAGE': r.setdefault(b[1],[]).append((names[i],k,x))
                elif n=='ASK': r.setdefault(b[2],[]).append((names[i],k,x))
                elif n=='MPNAM': r.setdefault(b[0],[]).append(('mapname',k,x))
    return r
