src=open('fin5.py').read().split('for K,n,nt,rp')[0];exec(src)
B=boards(1000,7001)
for K in(100,400):
    h=sco(B,K,HAND);l=sco(B,K,Bc);w=I.copy();g=sco(B,K,Bc);w=np.load('es1.npy')
    print('K',K,'손평가+탐색 조정 - 손평가',ci(g-h),'| 학습+탐색 조정 - 손평가+탐색 조정',ci(l-g),flush=True)
