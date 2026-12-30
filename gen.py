# 학습 데이터 생성: python gen.py seed 초 출력.npz [스레드=코어 수] [rollK=100] [reps=1] [가중치.bin alpha]
# 가중치를 주면 신경망을 섞은 빔(mode 4)이 고른 상태를 뽑는다. 라벨은 항상 손평가 빔으로 만든다.
# 판 하나가 작업 하나이고 판마다 난수가 독립이라, 스레드 수와 무관하게 i번째 판의 내용이 같다.
import sys;from lib import *
from concurrent.futures import ThreadPoolExecutor
a=sys.argv;sd,secs,out=int(a[1]),float(a[2]),a[3]
T,RK,REPS=[int(a[i]) if len(a)>i else d for i,d in((4,os.cpu_count()),(5,100),(6,1))]
G,LV=12,4;L.params(1,.3,1);MODE=1
if len(a)>8:L.alpha.argtypes=[ct.c_float];L.load(f(np.fromfile(a[7],np.float32)));L.alpha(float(a[8]));MODE=4
t0=time.time()
def work(i):
    if time.time()-t0>secs:return None
    r=np.random.default_rng([sd,i]);b=board(r);L.seed(int(r.integers(1,2**62)));R=[]
    for lv in r.integers(4,135,LV):
        o=np.zeros((G,170),np.uint8);y=np.zeros((G,REPS),np.float32)
        if L.sample(p(b),int(lv),int(r.choice([30,100])),MODE,3,RK,REPS,G,p(o),f(y))==G:R.append((o,y.mean(1),i,lv))
    return R
if __name__=='__main__':
    D=[];i=0
    with ThreadPoolExecutor(T) as e:
        while time.time()-t0<secs:
            D+=[g for R in e.map(work,range(i,i+T*8)) if R for g in R];i+=T*8
    X,Y,B,V=map(np.array,zip(*D));np.savez_compressed(out,X=X,Y=Y,B=B+sd*10**7,V=V)
    print(out,len(X),'그룹',len(set(B)),'판, 층내 std %.2f'%Y.std(1).mean(),'%.0f초'%(time.time()-t0))
