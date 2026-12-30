# 같은 판끼리 비교: 점수는 판마다 스레드 하나씩 병렬로, 시간은 조용할 때 단일 스레드로 따로 잰다
from lib import *;from concurrent.futures import ThreadPoolExecutor
L.alpha.argtypes=[ct.c_float];L.params(1,.3,1)
def setup(w,a):L.load(f(np.fromfile(w,np.float32)));L.alpha(a)
def scores(B,K,m):
    def one(i):L.threads(1);L.seed(i+1);return L.solve(p(B[i]),K,m,3)
    with ThreadPoolExecutor(os.cpu_count()) as e:return np.array(list(e.map(one,range(len(B)))),float)
def cost(cfg,B,reps=7):
    # 설정을 번갈아 재서 중앙값(ms/판)
    L.threads(1);T={c:[] for c in cfg}
    for _ in range(reps):
        for c in cfg:T[c].append(bench(B,*c)[1]*1000)
    return {c:(np.median(v),min(v),max(v)) for c,v in T.items()}
def ci(d):return '%+.2f ± %.2f'%(d.mean(),1.96*d.std(ddof=1)/len(d)**.5)
