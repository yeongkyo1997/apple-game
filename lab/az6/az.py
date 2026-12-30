# 공통: 크기별 라이브러리, 신경망, 묶음 MCTS 실행. 크기는 환경 변수 SIZE(기본 6x6)
import os,subprocess,time,ctypes as ct,numpy as np,torch,torch.nn as nn,torch.nn.functional as F
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__));SIZE=os.environ.get('SIZE','6x6');R,C=map(int,SIZE.split('x'));N=R*C;MM=64;DEV='mps'
so=f'{H}/az_{SIZE}.so';src=[f'{H}/az.cpp',f'{H}/exact.cpp',f'{H}/../../solver.cpp']
if not os.path.exists(so) or os.path.getmtime(so)<max(map(os.path.getmtime,src)):
    # 빔 서치가 평가한 상태 수를 세는 줄만 끼워 넣은 사본으로 빌드한다
    s=open(src[2]).read();k='Move mv[MV];int k=gen(s.b,mv);\n  if(mode==0)';assert s.count(k)==1
    open(f'{H}/_solver.cpp','w').write(s.replace(k,'NEV++;'+k).replace('static float evalState','static thread_local long long NEV=0;API long long nev(){auto x=NEV;NEV=0;return x;}\nstatic float evalState'))
    open(f'{H}/_exact.cpp','w').write(open(src[1]).read().replace('../../solver.cpp','_solver.cpp'));open(f'{H}/_az.cpp','w').write(open(src[0]).read().replace('"exact.cpp"','"_exact.cpp"'))
    subprocess.run(['c++','-std=c++17','-O3','-mcpu=native','-ffast-math',f'-DROWS={R}',f'-DCOLS={C}','-shared','-fPIC',f'{H}/_az.cpp','-o',so],check=True)
L=ct.CDLL(so);P=ct.c_void_p;L.nev.restype=ct.c_longlong;L.seed.argtypes=[ct.c_uint64];L.exact.argtypes=[P,ct.c_longlong,P];L.solve.argtypes=[P,ct.c_int,ct.c_int,ct.c_int]
L.az_init.argtypes=[ct.c_int,P,ct.c_int,ct.c_int,ct.c_uint64];L.az_select.argtypes=[P]*4;L.az_update.argtypes=[ct.c_int]+[P]*3;L.az_drain.argtypes=[P]*4+[ct.c_int,P,P];L.az_result.argtypes=[P]*3
q=lambda a:a.ctypes.data
def boards(n,seed):
    r=np.random.default_rng(seed);B=[]
    while len(B)<n:
        b=r.integers(1,10,N).astype(np.uint8)
        if b.sum()%10==0:B.append(b)
    return np.array(B)
def optimum(B):
    def f(b):x=ct.c_longlong();return L.exact(q(b),100_000_000,ct.addressof(x))
    with ThreadPoolExecutor(4) as e:return np.array(list(e.map(f,B)))
class Net(nn.Module):
    def __init__(s,ch=64,bl=5,d=32):
        super().__init__();s.i=nn.Sequential(nn.Conv2d(13,ch,3,padding=1,bias=False),nn.BatchNorm2d(ch),nn.ReLU())
        s.b=nn.ModuleList(nn.Sequential(nn.Conv2d(ch,ch,3,padding=1,bias=False),nn.BatchNorm2d(ch),nn.ReLU(),nn.Conv2d(ch,ch,3,padding=1,bias=False),nn.BatchNorm2d(ch)) for _ in range(bl))
        s.p=nn.Conv2d(ch,2*d,1);s.v=nn.Sequential(nn.Conv2d(ch,8,1),nn.ReLU(),nn.Flatten(),nn.Linear(8*N,64),nn.ReLU(),nn.Linear(64,1));s.d=d
    # 수(사각형)의 로짓 = 왼쪽 위 칸 벡터 · 오른쪽 아래 칸 벡터
    def forward(s,b,cv,a):
        b=b.long();x=F.one_hot(b,10).float();cv=cv.float();x=torch.cat([x,((cv==0)&(b>0)).float()[...,None],cv.clamp(max=8)[...,None]/8,(b.float()/9)[...,None]],-1).transpose(1,2).reshape(-1,13,R,C)
        x=s.i(x)
        for m in s.b:x=F.relu(x+m(x))
        h=s.p(x).flatten(2).transpose(1,2);a=a.long();g=lambda t,i:t.gather(1,i[...,None].expand(-1,-1,s.d))
        return (g(h[...,:s.d],a//N)*g(h[...,s.d:],a%N)).sum(-1),s.v(x)[:,0]
class Runner:
    def __init__(s,G):s.b=np.zeros((G,N),np.uint8);s.c=np.zeros((G,N),np.uint8);s.a=np.zeros((G,MM),np.int16);s.s=np.zeros(G,np.int32)
    def step(s,net,dev):
        n=L.az_select(q(s.b),q(s.c),q(s.a),q(s.s))
        if n:
            with torch.inference_mode():
                l,v=net(*(torch.from_numpy(x[:n]).to(dev) for x in(s.b,s.c,s.a)));o=torch.cat([l,torch.sigmoid(v)[:,None]],1).float().cpu().numpy()
            l=np.ascontiguousarray(o[:,:MM]);v=np.ascontiguousarray(o[:,MM]);assert np.isfinite(o).all();L.az_update(n,q(s.s),q(l),q(v))
        return n
def play(net,B,sims,dev=DEV):
    # 판마다 한 수에 신경망 평가 sims번. 반환: 찾은 최고 점수, 평가 수, 완전히 풀었는지
    net.eval();r=Runner(len(B));L.az_init(len(B),q(B),sims,0,1)
    while r.step(net,dev):pass
    o=[np.zeros(len(B),np.int32) for _ in range(3)];L.az_result(*map(q,o));return o
