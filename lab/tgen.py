# python tgen.py seed 초 출력 K [가중치 alpha]
import sys;from match import *
a=sys.argv;sd,secs,out,K=int(a[1]),float(a[2]),a[3],int(a[4]);mode=1
if len(a)>5:setup(a[5],float(a[6]));mode=4
G=32;t0=time.time();ip=ct.POINTER(ct.c_int)
def work(i):
    if time.time()-t0>secs:return None
    b=board(np.random.default_rng([sd,i]));L.seed(sd*10**6+i+1)
    o=np.zeros((171,G,170),np.uint8);q=np.zeros(171,np.int32);bs=ct.c_int()
    n=L.trace(p(b),K,mode,3,G,p(o),q.ctypes.data_as(ip),ct.byref(bs));k=np.random.default_rng(i).permutation(n)[:60]
    return o[k],q[k],np.full(len(k),i+sd*10**7),bs.value
D=[];i=0
with ThreadPoolExecutor(10) as e:
    while time.time()-t0<secs:D+=[x for x in e.map(work,range(i,i+40)) if x];i+=40
np.savez(out,X=np.concatenate([d[0] for d in D]),Q=np.concatenate([d[1] for d in D]),B=np.concatenate([d[2] for d in D]))
print(out,len(D),'판 평균 %.2f'%np.mean([d[3] for d in D]),sum(len(d[0]) for d in D),'그룹 %.0f초'%(time.time()-t0),flush=True)
