import sys,numpy as np,torch,torch.nn as nn,torch.nn.functional as F,time,os
torch.manual_seed(0)
files=sys.argv[2:];secs=float(sys.argv[1])
D=[np.load(x) for x in files];X=np.concatenate([d['X'] for d in D]);B=np.concatenate([d['B'] for d in D]);Y=np.concatenate([d['Y'] for d in D])
X,Y=map(torch.from_numpy,(X,Y));n=len(X)
# 같은 판이 학습과 검증에 함께 들어가지 않게 판 단위로 나눈다
u=np.random.default_rng(1).permutation(np.unique(B));isva=np.isin(B,u[:len(u)//12]);va,tr=(torch.from_numpy(np.flatnonzero(q)) for q in(isva,~isva));nv=len(va)
assert not set(B[isva])&set(B[~isva])
from lib import *
Xn=X.numpy().reshape(-1,170).copy();Fe=np.zeros((len(Xn),40),np.float32);L.featb(p(Xn),len(Xn),f(Fe));Fe=torch.from_numpy(Fe).view(n,-1,40)
hand=Fe[...,33]*200-.3*Fe[...,35]/.03+Fe[...,34]*20
class Net(nn.Sequential):
    def __init__(s):
        super().__init__(nn.Linear(40,32),nn.ReLU(),nn.Linear(32,16),nn.ReLU(),nn.Linear(16,1));nn.init.constant_(s[4].bias,30.)
    def forward(s,x):return super().forward(x)[...,0]
feat=lambda i,a:Fe[i]
a_=hand[va]-hand[va].mean(1,keepdim=True);y_=Y[va]-Y[va].mean(1,keepdim=True);print('손평가 층내상관 %.3f'%((a_*y_).sum()/(a_.norm()*y_.norm())))
net=Net()
if os.path.exists('net.pt'):net.load_state_dict(torch.load('net.pt'))
T=time.time();lr=2e-3;opt=torch.optim.Adam(net.parameters(),lr);bs=64
def loss(o,y):
    r=(o-o.mean(1,keepdim=True))-(y-y.mean(1,keepdim=True))
    return F.smooth_l1_loss(o,y)*.3+(r**2).mean()*.5
def val():
    with torch.no_grad():
        o=torch.cat([net(feat(va[i:i+64],0)) for i in range(0,nv,64)]);y=Y[va]
        a=o-o.mean(1,keepdim=True);b=y-y.mean(1,keepdim=True)
        return (o-y).abs().mean().item(),((a*b).sum()/(a.norm()*b.norm())).item()
print(n,'groups',val());ep=0
while time.time()-T<secs:
    q=tr[torch.randperm(len(tr))]
    for i in range(0,len(q)-bs,bs):
        for g in opt.param_groups:g['lr']=lr*max(.02,1-(time.time()-T)/secs)
        j=q[i:i+bs];l=loss(net(feat(j,1)),Y[j]);opt.zero_grad();l.backward();opt.step()
        if time.time()-T>secs:break
    ep+=1
    if ep%200==0:print(ep,'MAE %.2f 층내상관 %.3f'%val(),flush=True)
print('final MAE %.2f corr %.3f'%val());torch.save(net.state_dict(),'net.pt')
w=[q.detach().flatten() for q in net.parameters()]
w=torch.cat(w).numpy().astype(np.float32);w.tofile('w.bin')
assert L.nweights()==len(w);L.load(f(w));x=X[va[0]][0].numpy().copy()
print('C++/torch 일치',L.neteval(p(x)),net(feat(va[:1],0))[0,0].item())
