from match import *
L.set5.argtypes=[fp]
I=np.zeros(64,np.float32);I[:9]=np.arange(1,10);I[9:18]=1;I[27:32]=-.3 # 손평가와 같은 시작점
SG=np.r_[np.full(9,.3),np.full(9,.4),np.full(9,.2),np.full(5,.1)];SG=np.r_[SG,SG].astype(np.float32)
def many(jobs):
    # jobs: (계수, 판, K, seed)
    def one(j):w,b,K,s=j;L.threads(1);L.set5(f(w));L.seed(s);return L.solve(p(b),K,5,3)
    with ThreadPoolExecutor(10) as e:return np.array(list(e.map(one,jobs)),float)
def score5(w,B,K):w=np.ascontiguousarray(w,np.float32);return many([(w,b,K,i+1) for i,b in enumerate(B)])
