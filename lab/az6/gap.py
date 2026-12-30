# python gap.py 판수: 크기별 완전 탐색 최적값과 기존 빔 서치의 차이
import sys,ctypes as ct,numpy as np,time,subprocess,os
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)));n=int(sys.argv[1]);u8=ct.POINTER(ct.c_uint8)
for S in sys.argv[2:]:
    R,C=map(int,S.split('x'));N=R*C;so=f'./x_{S}.so'
    subprocess.run(['c++','-std=c++17','-O3','-mcpu=native','-ffast-math',f'-DROWS={R}',f'-DCOLS={C}','-shared','-fPIC','exact.cpp','-o',so],check=True)
    L=ct.CDLL(so);L.exact.argtypes=[u8,ct.c_longlong,ct.POINTER(ct.c_longlong)];L.seed.argtypes=[ct.c_uint64]
    r=np.random.default_rng(9001);B=[]
    while len(B)<n:
        b=r.integers(1,10,N).astype(np.uint8)
        if b.sum()%10==0:B.append(b)
    p=lambda a:a.ctypes.data_as(u8)
    def ex(b):q=ct.c_longlong();return L.exact(p(b),20_000_000,ct.byref(q)),q.value
    t=time.time()
    with ThreadPoolExecutor(6) as e:X=np.array(list(e.map(ex,B)))
    ok=X[:,0]>=0;o=X[ok,0];print(S,'판',n,'최적 확정',ok.sum(),'평균 최적 %.2f'%o.mean(),'상태수 중앙/90%%/최대 %d %d %d'%(*np.percentile(X[:,1],[50,90]),X[:,1].max()),'%.1fs'%(time.time()-t),flush=True)
    for K in(1,3,10,30,100,300,1000):
        L.threads(1);t=time.time();s=[]
        for i,b in enumerate(B):L.seed(i+1);s.append(L.solve(p(b),K,5,3))
        dt=(time.time()-t)/n*1000;g=o-np.array(s)[ok];assert g.min()>=0
        print('  빔 K=%-5d 최적과 차이 %.3f  최적 달성 %.1f%%  %.3fms/판'%(K,g.mean(),100*(g==0).mean(),dt),flush=True)
