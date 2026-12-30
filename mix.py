from lib import *
import sys
L.alpha.argtypes=[ct.c_float];L.params(1,.3,1);L.load(f(np.fromfile('w3.bin',np.float32)));B=boards(100,9)
print('hand',bench(B,50,1),flush=True) if 0 else print('hand',bench(B,50,1)[0].mean(),flush=True)
for a in(1,3,8,20):L.alpha(a);s,t=bench(B,50,4);print(a,s.mean(),round(t,3),flush=True)
