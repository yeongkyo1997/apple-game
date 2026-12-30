from lib import *
L.alpha.argtypes=[ct.c_float];L.params(1,.3,1);L.alpha(2);L.load(f(np.fromfile('w3.bin',np.float32)))
B=boards(400,777);R={}
for n,K,m in(('greedy',1,0),('hand50',50,1),('hand75',75,1),('mix50',50,4)):
    R[n],t=bench(B,K,m);print(n,R[n].mean().round(2),'%.3fs'%t,flush=True)
for a in('hand50','hand75'):
    d=R['mix50']-R[a];print('mix50 -',a,d.mean().round(2),'±',(1.96*d.std()/20).round(2))
B=boards(40,778)
for n,K,m in(('hand',750,1),('mix',500,4),('hand',3000,1),('mix',2000,4)):
    s,t=bench(B,K,m);print(n,K,s.mean().round(2),'min',s.min(),'max',s.max(),'%.2fs'%t,flush=True)
