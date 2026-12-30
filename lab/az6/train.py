# SIZE=6x6 python train.py 분 출력.pt [한 수당 평가 수] [동시 판 수] : 무작위 가중치에서 자기 플레이로 학습
import sys;from az import *
mins,out=float(sys.argv[1]),sys.argv[2];S=int(sys.argv[3]) if len(sys.argv)>3 else 32;G=int(sys.argv[4]) if len(sys.argv)>4 else 1024
torch.manual_seed(0);L.threads(6);net=Net().to(DEV);opt=torch.optim.AdamW(net.parameters(),2e-3,weight_decay=1e-4)
V=boards(300,9001);O=optimum(V);assert O.min()>=0
# 대칭 8가지: 칸 순열과, 사각형 (왼쪽 위, 오른쪽 아래)의 변환
idx=np.arange(N).reshape(R,C);sy=[]
for t in range(2 if R==C else 1):
    for u in range(2):
        for v in range(2):
            m=idx.T if t else idx;m=m[::-1] if u else m;m=m[:,::-1] if v else m;sy.append(m.flatten())
PM=np.array(sy);AM=np.zeros((len(sy),N*N),np.int64) # PM[s][새 칸]=옛 칸
for s,m in enumerate(PM):
    inv=np.argsort(m);y,x=inv//C,inv%C;i,j=np.divmod(np.arange(N*N),N)
    AM[s]=(np.minimum(y[i],y[j])*C+np.minimum(x[i],x[j]))*N+np.maximum(y[i],y[j])*C+np.maximum(x[i],x[j])
PM=torch.from_numpy(PM).to(DEV);AM=torch.from_numpy(AM).to(DEV)
CAP=400_000;buf=[np.zeros((CAP,N),np.uint8),np.zeros((CAP,MM),np.int16),np.zeros((CAP,MM),np.float32),np.zeros(CAP,np.float32)];w=tot=0
def cover(b,a,pi):
    # 덮인 횟수를 수 목록에서 다시 계산
    t,l=(a//N)//C,(a//N)%C;d,r=(a%N)//C,(a%N)%C;y=torch.arange(N,device=DEV)//C;x=torch.arange(N,device=DEV)%C
    return ((t[...,None]<=y)&(y<=d[...,None])&(l[...,None]<=x)&(x<=r[...,None])&(pi[...,None]>=0)).sum(1)
def train(k,lr):
    net.train();a1=a2=0
    for g in opt.param_groups:g['lr']=lr
    n=min(tot,CAP)
    for _ in range(k):
        i=np.random.randint(0,n,1024);b,a,pi,y=(torch.from_numpy(z[i]).to(DEV) for z in buf);s=torch.randint(len(PM),(1024,),device=DEV)
        b=b.gather(1,PM[s]);a=AM[s[:,None],a.long()];l,v=net(b,cover(b,a,pi),a);ok=pi>=0
        lp=torch.log_softmax(l.masked_fill(~ok,-1e9),1);pl=-(pi.clamp(min=0)*lp.masked_fill(~ok,0)).sum(1).mean()
        vl=(F.binary_cross_entropy_with_logits(v,y,reduction='none')*(b>0).sum(1)/N).mean();opt.zero_grad();(pl+2*vl).backward();nn.utils.clip_grad_norm_(net.parameters(),2.);opt.step()
        a1+=pl.detach();a2+=vl.detach()
    return a1.item()/k,a2.item()/k
def val():
    r=[]
    for s in(1,8):x=play(net,V,s);assert (x[0]<=O).all() and (x[0]==O)[x[2]>0].all();r.append('수당 %d회: 차이 %.3f 최적 %.0f%% 평가 %.0f'%(s,(O-x[0]).mean(),100*(x[0]==O).mean(),x[1].mean()))
    return ' | '.join(r)
t0=time.time();print('시작',val(),flush=True);it=0;ev=0
while(el:=time.time()-t0)<mins*60:
    # 검증이 엔진 상태를 덮으므로 반복마다 자기 플레이를 새로 시작한다
    it+=1;net.eval();L.az_init(G,None,S,1,it);r=Runner(G);t=time.time();new=0;g,sm=ct.c_longlong(),ct.c_longlong();E=0
    while new<40_000:
        for _ in range(64):E+=r.step(net,DEV)
        z=[np.zeros((60000,)+x.shape[1:],x.dtype) for x in buf];n=L.az_drain(*map(q,z),60000,ct.addressof(g),ct.addressof(sm))
        j=(w+np.arange(n))%CAP
        for x,c in zip(buf,z):x[j]=c[:n]
        w=(w+n)%CAP;tot+=n;new+=n
    ts=time.time()-t;ev+=E;t=time.time();l=train(int(new/1024*4),2e-3*max(.05,1-el/(mins*60)));tt=time.time()-t
    torch.save(net.state_dict(),out);print(it,'%.0fs'%(time.time()-t0),'판 %d 평균 %.2f'%(g.value,sm.value/g.value),'평가 %.0fk/s'%(E/ts/1e3),'플레이 %.0fs 학습 %.0fs'%(ts,tt),'손실 %.3f %.4f'%l,val() if it%3==0 else '',flush=True)
print('끝',val(),'총 평가 %.1fM'%(ev/1e6))
