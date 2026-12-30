# python ttrain.py 출력.bin 특징수(40|157) 데이터...
import sys;from lib import *;import torch,torch.nn as nn
out,NF=sys.argv[1],int(sys.argv[2]);D=[np.load(x) for x in sys.argv[3:]];X,Q,B=(np.concatenate([d[k] for d in D]) for k in 'XQB')
n,G=X.shape[:2];x=X.reshape(-1,170).copy();Fe=np.zeros((n*G,157),np.float32);L.featall(p(x),n*G,f(Fe))
Fe=torch.from_numpy(Fe).view(n,G,157);Q=torch.from_numpy(Q);hand=Fe[...,33]*200-10*Fe[...,35]+20*Fe[...,34]
if NF==40:Fe=Fe.clone();Fe[...,40:]=0
u=np.random.default_rng(1).permutation(np.unique(B));k=len(u)//10
va,te,tr=(torch.from_numpy(np.flatnonzero(np.isin(B,q))) for q in(u[:k],u[k:2*k],u[2*k:]))
pos=torch.arange(G)[None]<Q[:,None]
def rank(e,i): # 가장 좋은 조상보다 앞선 오답의 비율(0이 완벽)
    b=torch.where(pos[i],e,1e9).min(1,keepdim=True)[0];return (((e<b)&~pos[i]).float().sum(1)/(~pos[i]).sum(1)).mean().item()
def ce(e,i):s=-e;return (torch.logsumexp(s,1)-torch.logsumexp(torch.where(pos[i],s,-1e9),1)).mean()
z=Fe[tr[:20000]].reshape(-1,157);mu,sd=z.mean(0),z.std(0)+1e-3;Z=(Fe-mu)/sd
torch.manual_seed(0);m=nn.Sequential(nn.Linear(157,64),nn.ReLU(),nn.Linear(64,32),nn.ReLU(),nn.Linear(32,1));nn.init.zeros_(m[4].weight);nn.init.zeros_(m[4].bias)
S=.12;E=25;o=torch.optim.AdamW(m.parameters(),2e-3,weight_decay=.02);sch=torch.optim.lr_scheduler.CosineAnnealingLR(o,E);best=(9,)
print(n,'그룹',len(u),'판 | 손평가 오답 앞섬 비율 시험 %.4f CE %.3f'%(rank(hand[te],te),ce(S*hand[te],te)),flush=True)
for ep in range(E):
    for j in tr[torch.randperm(len(tr))].split(128):
        r=m(Z[j])[...,0];l=ce(S*hand[j]+r,j)+.01*(r.mean(1)**2).mean();o.zero_grad();l.backward();o.step()
    sch.step()
    with torch.no_grad():
        g=lambda i:torch.cat([m(Z[q])[...,0] for q in i.split(4096)])+S*hand[i];v=ce(g(va),va).item()
        if v<best[0]:best=(v,rank(g(te),te),ce(g(te),te).item(),ep,[q.clone() for q in m.parameters()])
print('특징',NF,'학습 후 오답 앞섬 %.4f CE %.3f ep %d'%best[1:4]);P=best[4];P[1]=P[1]-P[0]@(mu/sd);P[0]=P[0]/sd
if NF==40:P[0][:,40:]=0
w=torch.cat([q.flatten() for q in P]).numpy().astype(np.float32);assert L.nweights()==len(w);w.tofile(out);L.load(f(w))
i=te[0];h=(Fe[i,0]@P[0].T+P[1]).relu()@P[2].T+P[3];print('C++/torch',L.neteval(p(X[i][0].copy())),(h.relu()@P[4].T+P[5]).item(),flush=True)
