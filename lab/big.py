# 10x17에서 학습한 계수가 15x25에서도 통하는지: SIZE=15x25 python big.py 판seed 판수
import sys;from m5 import *
L.tune.argtypes=[ct.c_float,ct.c_float,ct.c_int];w=np.load('es1.npy')
HAND=(1,(0,1,0));TUNE=(1,(1,1,2));FULL=(5,(1,1,2))
def sol(b,K,c,s):L.threads(1);L.tune(*c[1]);L.set5(f(w));L.seed(s);return L.solve(p(b),K,c[0],3)
def sco(B,K,c):
    with ThreadPoolExecutor(10) as e:return np.array(list(e.map(lambda i:sol(B[i],K,c,i+1),range(len(B)))),float)
K=100;BT=boards(5,8000);cfg=[(K,HAND),(K*13//10,HAND),(K,TUNE),(K,FULL)];T={c:[] for c in cfg}
for r in range(7):
    for c in cfg[r%4:]+cfg[:r%4]:
        t=time.thread_time()
        for b in BT:sol(b,*c,1)
        T[c].append((time.thread_time()-t)/len(BT)*1000)
t={c:float(np.median(v)) for c,v in T.items()};h0,h1=t[cfg[0]],t[cfg[1]]
B=boards(int(sys.argv[2]),int(sys.argv[1]));S0=sco(B,K,HAND);print('손평가 K=100 %.2f %.0fms'%(S0.mean(),h0),flush=True)
for nm,c in(('탐색 조정만',TUNE),('학습+탐색 조정',FULL)):
    M=max(1,round(K*(1+.3*(t[K,c]-h0)/(h1-h0))));x=sco(B,K,c);y=sco(B,M,HAND)
    print(nm,'%.2f %.0fms'%(x.mean(),t[K,c]),'같은 K',ci(x-S0),'| 시간 맞춘 손평가 K=%d'%M,ci(x-y),flush=True)
