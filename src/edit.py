# Scene editor: rewrites lines of any length and inserts script code, using the space of lines the game never shows.
import sys,struct,pickle,os,re

from fields import F,lines,used,text
from text import table,size
from script import scripts,dec
NAMES={'Cloud':0xEA,'Barret':0xEB,'Tifa':0xEC,'Aerith':0xED,'Red':0xEE,'Yuffie':0xEF,'Cait':0xF0,'Vincent':0xF1,'Cid':0xF2}
FULL={'Red':'Red XIII','Cait':'Cait Sith'}
def enc(t):                       # {Name}, / new line, // new page, <dc> kept, curly quotes from "
    o=bytearray(); i=0; op=False
    while i<len(t):
        m=re.match(r'\{(\w+)\}',t[i:])
        if m: o.append(NAMES[m[1]]); i+=len(m[0]); continue
        c=t[i]
        if t.startswith('//',i): o.append(0xE8); i+=2; op=False; continue
        if c=='/': o.append(0xE7)
        elif c=='"': o.append(0xB3 if op else 0xB2); op=not op
        elif c=='\t': o.append(0xE1)
        else: assert 32<=ord(c)<127,c; o.append(ord(c)-32)
        i+=1
    return bytes(o)+b'\xff'
import config
def widths():                     # letter widths in pixels, read from your disc, to size the text boxes
    import zlib; from iso import Disc
    p=os.path.join(config.CACHE,'widths.pkl')
    if os.path.exists(p): return pickle.load(open(p,'rb'))
    D=Disc(config.DISC); at={k:(a,z) for k,a,z in D.walk()}['/INIT/WINDOW.BIN;1']
    s=zlib.decompressobj(31).decompress(D.read(*at)[13102:]); r={chr(c):float((s[c-32]&31)+(s[c-32]>>5)) for c in range(32,127)}
    pickle.dump(r,open(p,'wb')); return r
W=widths()
def px(line):
    line=re.sub(r'\{(\w+)\}',lambda m:FULL.get(m[1],m[1]),line)
    return sum(12 if c=='\t' else W.get(c,8) for c in line)
def box(t):
    pages=[p.split('/') for p in t.split('//')]
    return round(max(px(l) for p in pages for l in p))+20, 9+16*max(len(p) for p in pages)
NOSLIDE=True
class Scene:
    def __init__(s,nm):
        s.nm=nm; s.o=bytearray(F[nm]); s.org=bytes(F[nm]); s.s,s.names,s.ent,s.st,s.txt=scripts(s.org)
        s.tab=28+struct.unpack_from('<H',s.org,32)[0]; s.at=table(s.org); s.u=used(nm); s.free=[]
        for e in s.ent:
            for a in e: assert dec(s.s,a,min([q for q in s.st if q>a] or [len(s.s)]))[1],nm
        for i,a in enumerate(s.at):
            if i not in s.u and a not in {s.at[j] for j in s.u if j<len(s.at)}: s.release(a,size(s.org,a)+1)
        s.new={}; s.codes=[]
    def release(s,a,n):
        s.free.append([a,n]); s.free.sort(); r=[]
        for q in s.free:
            if r and r[-1][0]+r[-1][1]>=q[0]: r[-1][1]=max(r[-1][1],q[0]+q[1]-r[-1][0])
            else: r.append(q)
        s.free=r
    def moved_code(s,a,b): return any(a<=c<b for c in getattr(s,'cave',[]))
    def alloc(s,b,code=False):
        while not (c:=[q for q in s.free if q[1]>=len(b)]):     # slide the text between two gaps to join them
            assert not NOSLIDE,(s.nm,'no room',len(b),sorted(q[1] for q in s.free))      # sliding would store the game's own text
            g=[(s.free[i+1][0]-s.free[i][0]-s.free[i][1],i) for i in range(len(s.free)-1)]; assert g,(s.nm,'no room',len(b),s.free)
            big=[x for x in g if s.free[x[1]][1]+s.free[x[1]+1][1]>=len(b)]; m,i=min(big or g)
            (a,n),(a2,n2)=s.free[i],s.free[i+1]; assert all(s.tab<v for v in (a,a2))
            s.o[a:a+m]=s.o[a+n:a2]
            for k in range(len(s.at)):
                q=s.tab+2+2*k; v,=struct.unpack_from('<H',s.o,q)
                if a+n<=s.tab+v<a2: struct.pack_into('<H',s.o,q,v-n)
            assert not s.moved_code(a,a2); s.free[i:i+2]=[[a+m,n+n2]]
        q=min(c,key=lambda q:q[1]); a=q[0]; q[0]+=len(b); q[1]-=len(b); s.free=[q for q in s.free if q[1]]
        s.o[a:a+len(b)]=b
        if code: s.cave=getattr(s,'cave',[])+[a]
        return a
    def say(s,**k):
        for n,t in k.items(): s.new[int(n[1:])]=t
        return s
    def put(s,off,hx): b=bytes.fromhex(hx.replace(' ','')); s.o[28+off:28+off+len(b)]=b; return s
    def insert(s,off,n,hx,slots=()):       # replace n bytes at script offset with code of any length kept elsewhere
        s.codes.append((off,n,hx)); return s
    def slot(s,t):                         # a fresh dialogue slot number
        k=next(i for i in range(1,len(s.at)) if i not in s.u and i not in s.new); s.new[k]=t; return k
    def script(s,ent,k,hx):               # give an entity's empty script new code
        s.scr=getattr(s,'scr',[])+[(ent,k,hx)]; return s
    def talk(s,t,x=10,y=10,win=0):         # code for one spoken line in a new box
        w,h=box(t); k=s.slot(t); f=lambda v:struct.pack('<h',v).hex()
        return f'50{win:02x}{f(x)}{f(y)}{f(w)}{f(h)}40{win:02x}{k:02x}'
    def windows(s,k):                      # resize the boxes that show slot k
        w,h=box(s.new[k]); done=0; assert w<=308,(s.nm,k,w)
        for e in s.ent:
            for i,a in enumerate(e):
                if a in e[:i]: continue
                last={}
                for x,n,b in dec(s.s,a,min([q for q in s.st if q>a] or [len(s.s)]))[0]:
                    if n in('WINDOW','WSIZW'): last[b[0]]=x
                    if n=='MESSAGE' and b[1]==k and b[0] in last:
                        p=28+last[b[0]]+2; X,Y=struct.unpack_from('<hh',s.org,p)
                        X=max(6,min(X,314-w)); Y=max(6,min(Y,222-h)); s.o[p:p+8]=struct.pack('<4h',X,Y,w,h); done+=1
        return done
    def done(s):
        for k in s.new:
            if k in s.u: s.release(s.at[k],size(s.org,s.at[k])+1)
        for off,n,hx in sorted(s.codes,key=lambda c:-len(c[2])):
            b=bytes.fromhex(hx.replace(' ','')); a=s.alloc(b+b'\0\0\0',True)
            back=(a-28+len(b))-(off+n); s.o[a+len(b):a+len(b)+3]=b'\x13'+struct.pack('<H',back)
            assert n>=3; s.o[28+off:28+off+n]=b'\x11'+struct.pack('<H',a-28-off-1)+b'\x5f'*(n-3)
        for ent,k,hx in getattr(s,'scr',[]):
            a=s.alloc(bytes.fromhex(hx)+b'\0',True); ne=s.s[2]; na=struct.unpack_from('<H',s.s,6)[0]
            struct.pack_into('<H',s.o,28+32+8*ne+4*na+64*ent+2*k,a-28)
        for k,t in sorted(s.new.items(),key=lambda c:-len(enc(c[1]))):
            a=s.alloc(enc(t)); struct.pack_into('<H',s.o,s.tab+2+2*k,a-s.tab)
            if k in s.u: s.windows(k)
        assert len(s.o)==len(s.org)
        # changed runs, joined when close
        d=[i for i in range(len(s.o)) if s.o[i]!=s.org[i]]; r=[]
        for i in d:
            if r and i-r[-1][1]<=3: r[-1][1]=i+1
            else: r.append([i,i+1])
        return [(s.nm,a,bytes(s.o[a:b])) for a,b in r]
