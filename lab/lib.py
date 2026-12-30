import ctypes as ct,numpy as np,time,os
# 판 크기는 환경 변수 SIZE로 고른다: SIZE=15x25 python verify.py
SIZE=os.environ.get('SIZE','10x17');R,C=map(int,SIZE.split('x'));N=R*C
L=ct.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)),f's_{SIZE}.so'));u8=ct.POINTER(ct.c_uint8);fp=ct.POINTER(ct.c_float)
L.params.argtypes=[ct.c_float]*3;L.seed.argtypes=[ct.c_uint64];L.neteval.restype=ct.c_float
p=lambda a:a.ctypes.data_as(u8);f=lambda a:a.ctypes.data_as(fp)
def board(r):
    while True:
        b=r.integers(1,10,N).astype(np.uint8)
        if b.sum()%10==0:return b
def boards(n,seed):
    r=np.random.default_rng(seed);return [board(r) for _ in range(n)]
def bench(bs,K,mode,mult=3):
    L.seed(1);t=time.time();s=[L.solve(p(b),K,mode,mult) for b in bs];return np.array(s),(time.time()-t)/len(bs)
