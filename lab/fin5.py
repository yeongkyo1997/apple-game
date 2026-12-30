from m5 import *
L.tune.argtypes=[ct.c_float,ct.c_float,ct.c_int];w=np.load('es1.npy');HAND=(1,(0,1,0));A=(5,(0,1,0));Bc=(5,(1,1,2))
def sol(b,K,c,s):L.threads(1);L.tune(*c[1]);L.set5(f(w));L.seed(s);return L.solve(p(b),K,c[0],3)
def sco(B,K,c):
    with ThreadPoolExecutor(10) as e:return np.array(list(e.map(lambda i:sol(B[i],K,c,i+1),range(len(B)))),float)
def cst(cfg,B,reps):
    T={c:[] for c in cfg}
    for r in range(reps):
        for c in cfg[r%len(cfg):]+cfg[:r%len(cfg)]:
            t=time.thread_time()
            for b in B:sol(b,c[0],c[1],1)
            T[c].append((time.thread_time()-t)/len(B)*1000)
    return {c:float(np.median(v)) for c,v in T.items()}
for K,n,nt,rp in((100,1000,16,7),(400,1000,8,7),(3000,160,2,5)):
    BT=boards(16,7002)[:nt];t=cst([(K,HAND),(K*13//10,HAND),(K,A),(K,Bc)],BT,rp);B=boards(n,7001)
    h0,h1=t[K,HAND],t[K*13//10,HAND];S0=sco(B,K,HAND);print('K',K,n,'판 손평가 %.2f %.1fms'%(S0.mean(),h0),flush=True)
    for nm,c in(('학습 계수',A),('학습+탐색 조정',Bc)):
        M=max(1,round(K*(1+.3*(t[K,c]-h0)/(h1-h0))));x=sco(B,K,c);y=sco(B,M,HAND)
        print(' ',nm,'%.2f %.1fms'%(x.mean(),t[K,c]),'같은 K',ci(x-S0),'| 시간 맞춘 손평가 K=%d %.2f 차이'%(M,y.mean()),ci(x-y),flush=True)
