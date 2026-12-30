# python es.py seed 초 K 출력.npy [시작.npy]
import sys;from m5 import *
sd,secs,K,out=int(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
r=np.random.default_rng(sd);x=np.zeros(64) if len(sys.argv)<6 else (np.load(sys.argv[5])-I)/SG
V=boards(400,3001);h={k:scores(V,k,1) for k in(30,100)};print('시작점이 손평가와 같은 수준인지',ci(score5(I,V,100)-h[100]),flush=True)
m=v=0;t0=time.time();it=0;P,NB=64,32;avg=x.copy()
while time.time()-t0<secs:
    it+=1;E=r.standard_normal((P,64));J=[]
    for q in range(P):
        bs=[board(r) for _ in range(NB)]
        for s in(1,-1):w=(I+SG*(x+s*E[q])).astype(np.float32);J+=[(w,b,K,it*10**6+q*100+i+1) for i,b in enumerate(bs)]
    F=many(J).reshape(P,2,NB).mean(2);d=F[:,0]-F[:,1];g=(d[:,None]*E).mean(0)/2
    m=.9*m+.1*g;v=.95*v+.05*g*g;lr=.25*max(.2,1-(time.time()-t0)/secs)
    x=x+lr*(m/(1-.9**it))/(np.sqrt(v/(1-.95**it))+1e-8);avg=.9*avg+.1*x
    if it%8==0:
        w=I+SG*avg;np.save(out,w.astype(np.float32));a,b=score5(w,V,30)-h[30],score5(w,V,100)-h[100]
        print(it,'%.0fs'%(time.time()-t0),'학습판 평균 %.2f'%F.mean(),'검증 K=30',ci(a),'K=100',ci(b),flush=True)
w=I+SG*avg;np.save(out,w.astype(np.float32));print(np.round(w,2).tolist())
