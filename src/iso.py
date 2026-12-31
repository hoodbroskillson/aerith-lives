import struct,sys
class Disc:
    def __init__(s,p): s.f=open(p,'rb')
    def sec(s,l):
        s.f.seek(l*2352+24); return s.f.read(2048)
    def read(s,l,n): return b''.join(s.sec(l+i) for i in range((n+2047)//2048))[:n]
    def walk(s,l=None,n=None,pre=''):
        if l is None:
            r=s.sec(16)[156:190]; l,=struct.unpack_from('<I',r,2); n,=struct.unpack_from('<I',r,10)
        d=s.read(l,n); o=0
        while o<n:
            k=d[o]
            if k==0: o=(o//2048+1)*2048; continue
            a,=struct.unpack_from('<I',d,o+2); z,=struct.unpack_from('<I',d,o+10)
            nm=d[o+33:o+33+d[o+32]]
            if nm not in(b'\0',b'\1'):
                p=pre+'/'+nm.decode('latin1')
                if d[o+25]&2: yield from s.walk(a,z,p)
                else: yield p,a,z
            o+=k
if __name__=='__main__':
    d=Disc(sys.argv[1]); fs=list(d.walk())
    open(sys.argv[2],'w').write('\n'.join(f'{a}\t{z}\t{p}' for p,a,z in fs))
    print(len(fs),'files')
    for p,a,z in fs:
        if p.count('/')==1: print(a,z,p)
        if 'SYSTEM.CNF' in p: print(d.read(a,z).decode('latin1'))
