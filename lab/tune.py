from m5 import *
L.tune.argtypes=[ct.c_float,ct.c_float,ct.c_int];w=np.load('es1.npy');V=boards(400,3001);T=V[:16]
def many2(B,K,mult,tn):
    def one(i):L.threads(1);L.tune(*tn);L.set5(f(w));L.seed(i+1);return L.solve(p(B[i]),K,5,mult)
    with ThreadPoolExecutor(10) as e:return np.array(list(e.map(one,range(len(B)))),float)
C=[(0,1,0)]+[(s,1,0) for s in(-2,-1,1,2,3,4)]+[(0,a,0) for a in(.01,.3,3,6)]+[(0,1,c) for c in(1,2,4,8)]
R={c:np.r_[many2(V,100,3,c)] for c in C};tm={c:[] for c in C}
L.threads(1);L.set5(f(w))
for _ in range(5):
    for c in C:L.tune(*c);tm[c].append(bench(T,100,5)[1]*1000)
b=R[C[0]];t0=np.median(tm[C[0]]);print('기준 %.2f %.1fms'%(b.mean(),t0))
for c in C[1:]:t=np.median(tm[c]);print('기울기 %g 흔들기 %g 자식제한 %d'%c,'점수',ci(R[c]-b),'시간 x%.2f'%(t/t0),flush=True)
