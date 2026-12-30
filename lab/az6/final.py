# SIZE=6x6 python final.py 가중치.pt 판수 : 학습에 안 쓴 판(seed 9101)에서 최적과의 차이, 상태 평가 수, 시간 비교
import sys;from az import *
net=Net();net.load_state_dict(torch.load(sys.argv[1],map_location='cpu'));net=net.to(DEV).eval();n=int(sys.argv[2]);B=boards(n,9101)
L.threads(1);t=time.time();O=[]
for b in B:x=ct.c_longlong();O.append(L.exact(q(b),100_000_000,ct.addressof(x)))
O=np.array(O);assert O.min()>=0;print(SIZE,n,'판, 평균 최적 %.2f, 완전 탐색 %.2fms/판(1스레드)'%(O.mean(),(time.time()-t)/n*1e3),flush=True)
ci=lambda d:'%+.3f ± %.3f'%(d.mean(),1.96*d.std(ddof=1)/len(d)**.5)
KS=[1,2,3,5,8,12,20,30,50,80,120,200,300,500,800,1200,2000];L.params.argtypes=[ct.c_float]*3;L.params(1,.3,1);cf=[(m,k) for m in(1,5) for k in KS];Z={};T={c:[] for c in cf}
for rep in range(5):
    for m,k in cf:
        L.nev();s=[];t=time.perf_counter()
        for i,b in enumerate(B):L.seed(i+1);s.append(L.solve(q(b),k,m,3))
        T[m,k].append((time.perf_counter()-t)/n*1e3);Z[m,k]=(np.array(s),L.nev()/n)
for c in cf:s,e=Z[c];assert (s<=O).all();print('빔 mode%d K=%-5d 차이 %.3f 최적 %.1f%% 평가 %.0f  %.3fms (%.3f~%.3f)'%(*c,(O-s).mean(),100*(s==O).mean(),e,np.median(T[c]),min(T[c]),max(T[c])),flush=True)
L.threads(6);play(net,B,2) # 예열
for S in(1,2,4,8,16,32,64,128,256):
    t=[]
    for _ in range(3 if S<64 else 1):a=time.perf_counter();s,e,sv=play(net,B,S);t.append((time.perf_counter()-a)/n*1e3)
    assert (s<=O).all() and (s[sv>0]==O[sv>0]).all();e=e.mean();ms=np.median(t);print('AZ 수당 %-4d 차이 %.3f 최적 %.1f%% 평가 %.0f  %.3fms(GPU로 %d판 동시, 판당 환산)'%(S,(O-s).mean(),100*(s==O).mean(),e,ms,n))
    for m in(1,5):
        w=[k for k in KS if Z[m,k][1]<=e];v=[k for k in KS if np.median(T[m,k])<=ms]
        if w:print('    AZ - 빔 mode%d: 같은 평가 수(K=%d, %.0f회) %s'%(m,w[-1],Z[m,w[-1]][1],ci(s-Z[m,w[-1]][0])),end='')
        if v:print(' | 같은 시간(K=%d) %s'%(v[-1],ci(s-Z[m,v[-1]][0])),end='')
        print(flush=True)
L.threads(1);torch.set_num_threads(1);c=net.to('cpu')
for S in(1,8,32):
    a=time.perf_counter()
    for b in B[:30]:play(c,b[None],S,'cpu')
    print('AZ 한 판씩 CPU 1스레드, 수당 %d: %.1fms/판'%(S,(time.perf_counter()-a)/30*1e3),flush=True)
