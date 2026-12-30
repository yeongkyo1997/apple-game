from lib import *;import sys
L.params(1,.3,1);L.load(f(np.fromfile('w.bin',np.float32)));B=boards(60,int(sys.argv[1]) if len(sys.argv)>1 else 8)
for m,K in((1,50),(2,50),(1,200),(2,200)):
    s,t=bench(B,K,m);print('손평가' if m==1 else '신경망',K,s.mean().round(2),round(t,3),flush=True)
