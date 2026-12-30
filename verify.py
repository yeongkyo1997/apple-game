# 솔버가 낸 경로를 처음부터 재생해 모든 수의 합이 10이고 점수가 일치하는지 검사
import sys
from lib import *
L.pathbuf.restype=u8;L.alpha.argtypes=[ct.c_float]
def replay(b,score):
    b=b.reshape(R,C).copy();n=L.pathlen();got=0
    for t,l,e,r,c in np.ctypeslib.as_array(L.pathbuf(),(n*5,)).reshape(n,5).copy() if n else ():
        q=b[t:e+1,l:r+1];assert q.sum()==10,'합이 10이 아님';assert (q>0).sum()==c,'개수 불일치'
        got+=int(c);q[:]=0
    assert got==score,(got,score)
if __name__=='__main__':
    L.params(1,.3,1);L.alpha(2);L.load(f(np.fromfile('w3.bin',np.float32)))
    n=int(sys.argv[1]) if len(sys.argv)>1 else 100
    for K,m in((1,0),(50,1),(400,1),(50,4),(100,5),(400,5)):
        L.seed(1);s=[]
        for b in boards(n,31):s.append(L.solve(p(b),K,m,3));replay(b,s[-1])
        print('mode',m,'K',K,'경로 재생 통과',n,'판, 평균',np.mean(s))
