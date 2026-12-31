# Unpack a field .DAT from the owner's disc and report its layout (no text dump).
import struct,sys

import config
from iso import Disc
def lzs(d):
    n,=struct.unpack_from('<I',d); i=4; o=bytearray(); end=min(4+n,len(d))
    while i<end:
        c=d[i]; i+=1
        for b in range(8):
            if i>=end: break
            if c>>b&1: o.append(d[i]); i+=1
            else:
                a=d[i]|(d[i+1]&0xF0)<<4; l=(d[i+1]&15)+3; i+=2
                p=len(o)-((len(o)-18-a)&0xFFF)
                for k in range(l): o.append(o[p+k] if p+k>=0 else 0)
    return bytes(o)
def load(name):
    d=Disc(config.DISC)
    for p,a,z in d.walk():
        if p==f'/FIELD/{name}.DAT;1': return a,z,lzs(d.read(a,z))
if __name__=='__main__':
    for name in sys.argv[1:]:
        a,z,o=load(name)
        ptr=struct.unpack_from('<7I',o); base=ptr[0]-28; s=o[28:]
        ne,nm=s[2],s[3]; txt,=struct.unpack_from('<H',s,4)
        names=[s[32+8*i:40+8*i].split(b'\0')[0].decode('latin1') for i in range(ne)]
        print(name,'lba',a,'packed',z,'unpacked',len(o),'base',hex(base),'entities',ne,'models',nm,'text at',hex(txt),names)
