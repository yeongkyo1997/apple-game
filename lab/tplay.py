import sys;from match import *
W=sys.argv[1];B=boards(400,3001);H={K:scores(B,K,1) for K in(100,200)};print('손평가',{K:round(v.mean(),2) for K,v in H.items()})
for a in map(float,sys.argv[2:]):setup(W,a);v=scores(B,100,4);print('alpha',a,'mix100 %.2f'%v.mean(),'같은 K',ci(v-H[100]),'2배 K',ci(v-H[200]),flush=True)
