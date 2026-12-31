# Locations and sizes of dialogue entries in a field file; prints only a short preview.
import struct,sys

from field import load
def table(o):
    s=28+struct.unpack_from('<H',o,32)[0]; n=struct.unpack_from('<H',o,s)[0]
    first=struct.unpack_from('<H',o,s+2)[0]; n=(first-2)//2
    return [(s+struct.unpack_from('<H',o,s+2+2*i)[0]) for i in range(n)]
def size(o,a): return o.index(b'\xff',a)-a
def prev(o,a,k=18): return ''.join(chr(c+32) if c<0x5f else '~' for c in o[a:a+min(k,size(o,a))])
if __name__=='__main__':
    for nm in sys.argv[1:]:
        _,_,o=load(nm); print(nm)
        for i,a in enumerate(table(o)): print(f'  {i:2} ram {0x80114fe4-0+a:08x} len {size(o,a):3}  {prev(o,a)}')
