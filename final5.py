# 게임 솔버(mode 5)와, 같은 시간을 쓰는 손평가(mode 1). 정밀 풀이는 게임의 이전 빔 폭과 비교. python final5.py seed 판수 정밀판수
import sys;from match import *
sd,n,m=map(int,sys.argv[1:]);K,D=(400,3000) if SIZE=='10x17' else (100,750)
t=cost([(K,5),(K,1),(K*3//2,1)],boards(6,sd+1));a,h,g=(t[c][0] for c in((K,5),(K,1),(K*3//2,1)))
M=max(1,round(K*(1+.5*(a-h)/(g-h))));B=boards(n,sd);x,y,z=scores(B,K,5),scores(B,M,1),scores(B,K,1)
print(SIZE,'K=%d %.2f %.0fms | 시간 맞춘 손평가 K=%d %.2f 차이 %s | 이전 게임 K=%d %.0fms 차이 %s'%(K,x.mean(),a,M,y.mean(),ci(x-y),K,h,ci(x-z)),flush=True)
d=scores(B[:m],D,5);print(SIZE,'정밀 K=%d %.2f | 이전 게임과 차이 %s | 빠른 풀이와 차이 %s | 더 낮은 판 %d/%d'%(D,d.mean(),ci(d-z[:m]),ci(d-x[:m]),(d<x[:m]).sum(),m),flush=True)
