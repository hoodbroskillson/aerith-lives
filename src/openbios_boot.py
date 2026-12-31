# Replace OpenBIOS's startup menu with a short wait for the CD drive to spin up, then boot the disc.
import struct,sys
b=bytearray(open(sys.argv[1],'rb').read()); at=0xB63C; secs=float(sys.argv[3])
n=int(secs*33868800/2)>>16
code=struct.pack('<6I',0x3c020000|n,0x1440ffff,0x2442ffff,0x03e00008,0,0)  # lui v0,n; loop: bne v0,0,loop; addiu v0,-1; jr ra
b[at:at+len(code)]=code; open(sys.argv[2],'wb').write(b)
