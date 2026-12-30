# 최종 비교: 신경망 혼합(mode 4)과, 같은 시간을 쓰는 손평가(mode 1). python final.py 가중치.bin alpha seed 판수
import sys;from match import *
W,a,sd,n=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);setup(W,a);B=boards(n,sd)
for K in(100,400):
    t=cost([(K,4),(K,1),(K*3//2,1),(K*2,1)],B[:12 if K<400 else 6]);ms=[t[c][0] for c in((K,1),(K*3//2,1),(K*2,1))]
    M=round(float(np.interp(t[K,4][0],ms,(K,K*1.5,K*2))));ck=cost([(K,4),(M,1)],B[:12 if K<400 else 6])
    print('시간 ms/판',{k:'%.1f (%.1f-%.1f)'%v for k,v in (t|{('맞춤',)+k:v for k,v in ck.items()}).items()},flush=True)
    x,h,g=scores(B,K,4),scores(B,M,1),scores(B,K,1)
    print('혼합 K=%d %.2f | 손평가 K=%d %.2f | 시간 맞춘 차이 %s | 같은 K 차이 %s'%(K,x.mean(),M,h.mean(),ci(x-h),ci(x-g)),flush=True)
