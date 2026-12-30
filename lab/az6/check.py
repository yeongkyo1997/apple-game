# 엔진 검사: 대칭 변환, 덮임 계산, 완전 탐색과의 일치. python check.py [가중치.pt]
import sys;sys.argv=[sys.argv[0],'0','/dev/null']+sys.argv[1:];src=open('train.py').read().split("t0=time.time()")[0];ck=sys.argv[3] if len(sys.argv)>3 else None;sys.argv=sys.argv[:3];exec(src)
if ck:net.load_state_dict(torch.load(ck))
L.az_init(1024,None,16,1,5);r=Runner(1024);net.eval()
for _ in range(400):r.step(net,DEV)
z=[np.zeros((20000,)+x.shape[1:],x.dtype) for x in buf];g,sm=ct.c_longlong(),ct.c_longlong();n=L.az_drain(*map(q,z),20000,ct.addressof(g),ct.addressof(sm));b,a,pi,y=(torch.from_numpy(x[:n]).to(DEV) for x in z)
def sums(b,a):t,l,d,rr=(a//N)//C,(a//N)%C,(a%N)//C,(a%N)%C;yy=torch.arange(N,device=DEV)//C;x=torch.arange(N,device=DEV)%C;m=(t[...,None]<=yy)&(yy<=d[...,None])&(l[...,None]<=x)&(x<=rr[...,None]);return (m*b[:,None]).sum(-1)
a=a.long();ok=pi>=0
for s in range(len(PM)):
    B=b[:,PM[s]];A=AM[s][a];assert (sums(B,A)[ok]==10).all();assert (cover(B,A,pi)==cover(b,a,pi)[:,PM[s]]).all()
print('대칭 검사 통과',n,'위치. 정책 목표 합',pi.clamp(min=0).sum(1).min().item())
with torch.inference_mode():l,v=net(b[:4096],cover(b,a,pi)[:4096],a[:4096])
k=ok[:4096];ll=l.masked_fill(~k,-1e9);P=pi[:4096].clamp(min=0);cnt=k.sum(1).float()
print('로짓 표준편차 %.2f, 수 개수 평균 %.1f, 균등 CE %.3f, 신경망 CE %.3f, 목표 엔트로피 %.3f, 최선 수 일치 %.2f (균등이면 %.2f)'%(l[k].std().item(),cnt.mean().item(),cnt.log().mean().item(),-(P*torch.log_softmax(ll,1).masked_fill(~k,0)).sum(1).mean().item(),-(P*(P+1e-9).log()).sum(1).mean().item(),(ll.argmax(1)==P.argmax(1)).float().mean().item(),(1/cnt).mean().item()))
for S in(1,8,64,400):top,ev,sv=play(net,V,S);print('수당',S,'차이 %.3f 최적 %.0f%% 평가 %.0f'%((O-top).mean(),100*(top==O).mean(),ev.mean()))
top,ev,sv=play(net,V,2000);assert (top<=O).all() and (top[sv>0]==O[sv>0]).all();print('수당 2000회: 완전히 푼 판 %d/300, 모두 완전 탐색과 일치. 전체 최적 %d/300'%((sv>0).sum(),(top==O).sum()))
