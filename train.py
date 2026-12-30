# 손평가의 잔차를 학습: 예측 = S*손평가 + 신경망. 솔버에서는 mode 4, alpha=1/S로 쓴다.
# python train.py 출력.bin 데이터.npz ... (작은 모델이라 MPS보다 CPU가 약 9배 빠르다)
import sys;from lib import *;import torch,torch.nn as nn
S=.12;D=[np.load(x) for x in sys.argv[2:]];X,Y,B=(np.concatenate([d[k] for d in D]) for k in 'XYB')
n,G=Y.shape;x=X.reshape(-1,170).copy();Fe=np.zeros((n*G,40),np.float32);L.featb(p(x),n*G,f(Fe))
Fe=torch.from_numpy(Fe).view(n,G,40);Y=torch.from_numpy(Y);hand=Fe[...,33]*200-10*Fe[...,35]+20*Fe[...,34]
# 같은 판이 학습·검증·시험에 함께 들어가지 않게 판 단위로 나눈다
u=np.random.default_rng(1).permutation(np.unique(B));k=len(u)//10
va,te,tr=(torch.from_numpy(np.flatnonzero(np.isin(B,q))) for q in(u[:k],u[k:2*k],u[2*k:]))
assert not set(B[tr])&(set(B[va])|set(B[te]))
c=lambda a:a-a.mean(1,keepdim=True)
def cor(o,i):a,b=c(o),c(Y[i]);return ((a*b).sum()/(a.norm()*b.norm())).item()
print(n,'그룹',len(u),'판 | 손평가 층내상관 검증 %.3f 시험 %.3f'%(cor(hand[va],va),cor(hand[te],te)))
z=Fe[tr].reshape(-1,40);mu,sd=z.mean(0),z.std(0)+1e-3;Z=(Fe-mu)/sd
def fit(seed):
    torch.manual_seed(seed);m=nn.Sequential(nn.Linear(40,32),nn.ReLU(),nn.Linear(32,16),nn.ReLU(),nn.Linear(16,1))
    nn.init.constant_(m[4].bias,(Y[tr]-S*hand[tr]).mean().item());E=80;o=torch.optim.AdamW(m.parameters(),1e-3,weight_decay=.05)
    sch=torch.optim.lr_scheduler.CosineAnnealingLR(o,E);best=(-1,)
    for ep in range(E):
        for j in tr[torch.randperm(len(tr))].split(64):
            q=m(Z[j])[...,0]+S*hand[j];l=((c(q)-c(Y[j]))**2).mean()+.1*((q-Y[j])**2).mean();o.zero_grad();l.backward();o.step()
        sch.step()
        with torch.no_grad():g=lambda i:m(Z[i])[...,0]+S*hand[i];v=cor(g(va),va)
        if v>best[0]:
            with torch.no_grad():best=(v,cor(g(te),te),(g(te)-Y[te]).abs().mean().item(),ep,[q.detach().clone() for q in m.parameters()])
    return best
R=max((fit(s) for s in range(4)),key=lambda r:r[0]);print('신경망 검증 %.3f 시험 %.3f MAE %.2f (epoch %d)'%R[:4])
P=R[4];P[1]=P[1]-P[0]@(mu/sd);P[0]=P[0]/sd # 정규화를 첫 층에 합친다
w=torch.cat([q.flatten() for q in P]).numpy().astype(np.float32);assert L.nweights()==len(w);w.tofile(sys.argv[1]);L.load(f(w))
i=te[0];h=Fe[i,0]@P[0].T+P[1];h=h.relu()@P[2].T+P[3];print('C++/torch',L.neteval(p(X[i][0].copy())),(h.relu()@P[4].T+P[5]).item())
