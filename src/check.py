"""What of the game's own data is left in our patch data? Lists every stretch that also occurs in that scene's original file."""
import sys;
import rescue as R, alive, fields as A
P=[p for p in R.rescue() if p[0]!='LOSIN2']+alive.story(); runs=[]; tot=0
for f in dict.fromkeys(p[0] for p in P):
    o=A.F[f]; img=bytearray(o)
    for g,a,b in P:
        if g==f: img[a:a+len(b)]=b
    r=[]
    for q in range(len(o)):
        if img[q]!=o[q]:
            if r and q-r[-1][1]<=3: r[-1][1]=q+1
            else: r.append([q,q+1])
    for x,y in r:
        b=bytes(img[x:y]); tot+=len(b); i=0
        while i<len(b):
            n=0
            while i+n<len(b) and o.find(b[i:i+n+1])>=0: n+=1
            if n>=10 and len(set(b[i:i+n]))>3: runs.append((n,f,A.text(b[i:i+n]+b'\xff',0)))
            i+=max(n,1)
runs.sort(reverse=True); print('stored',tot,'shared stretches',len(runs),'bytes',sum(r[0] for r in runs)); [print(r) for r in runs]
