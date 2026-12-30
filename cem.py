from lib import *
from multiprocessing import Pool
import sys
T0=time.time();LIM=float(sys.argv[1])
def ev(a):
    w,sd,n,K=a;L.linear(f(w));return bench(boards(n,sd),K,3)[0].mean()
if __name__=='__main__':
    r=np.random.default_rng(5);h=np.zeros(40,np.float32);h[33]=200;h[35]=-10;h[34]=20
    m=h.copy();sg=np.full(40,3.);sg[33]=10;sg[34]=6;sg[35]=4;sg[39]=6;sg[32]=6;g=0
    # 전 특징의 전형적 크기로 정규화
    with Pool(2) as P:
        while time.time()-T0<LIM:
            W=[(m+sg*r.standard_normal(40)).astype(np.float32) for _ in range(40)]
            s=np.array(P.map(ev,[(w,1000+g,24,20) for w in W],chunksize=1));e=np.argsort(-s)[:10]
            E=np.array([W[i] for i in e]);m=(.3*m+.7*E.mean(0)).astype(np.float32);sg=.4*sg+.6*np.sqrt(E.var(0)+.02);g+=1
            np.save('cem.npy',m)
            if g%4==0:
                a,b=P.map(ev,[(m,99,150,20),(h,99,150,20)],chunksize=1);print(g,int(time.time()-T0),'evolved',a.round(2),'hand',b.round(2),'pop',s.mean().round(2),flush=True)
