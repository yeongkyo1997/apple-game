import sys;from lib import *
sd=int(sys.argv[1]);secs=float(sys.argv[2]);A,Bb,D,mode,out=float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]),int(sys.argv[6]),sys.argv[7]
L.params(A,Bb,D);L.seed(sd)
if mode==2:w=np.fromfile('w.bin',np.float32);L.load(f(w))
r=np.random.default_rng(sd+10**6);G=12;X=[];V=[];Y=[];t=time.time()
while time.time()-t<secs:
    b=r.integers(1,10,170).astype(np.uint8)
    if b.sum()%10:continue
    for lv in r.integers(4,135,3):
        o=np.zeros((G,170),np.uint8);c=o.copy();y=np.zeros(G,np.float32)
        n=L.sample(p(b),int(lv),int(r.choice([8,30])),mode,3,8 if mode==2 else 10,G,p(o),p(c),f(y))
        if n==G:X.append(o);V.append(c);Y.append(y)
np.savez(out,X=np.array(X),V=np.array(V),Y=np.array(Y));print(out,len(X),np.std(Y,axis=1).mean())
