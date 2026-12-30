// 작은 판의 진짜 최적 점수. 도달 가능한 모든 상태(남은 칸 비트마스크)를 지운 개수별로 넓혀 간다. solver.cpp의 gen을 그대로 쓴다.
#include "../../solver.cpp"
#include <unordered_set>
static_assert(N<=64);
struct Set{ // 열린 주소법 해시 집합. 0은 빈 칸(남은 사과가 없는 상태는 따로 처리)
  vector<u64> t;size_t n=0;Set():t(64,0){}
  bool add(u64 k){if((n+1)*2>t.size()){vector<u64> o(t.size()*2,0);o.swap(t);n=0;for(u64 x:o)if(x)put(x);}return put(k);}
  bool put(u64 k){size_t p=mix(k)&(t.size()-1);while(t[p]&&t[p]!=k)p=(p+1)&(t.size()-1);if(t[p])return false;t[p]=k;n++;return true;}
};
// 반환: 최적 점수. 상태 수가 limit을 넘으면 -1. states에 도달 가능한 상태 수
API int exact(const u8*b0,long long limit,long long*states){
  vector<unique_ptr<Set>> L(N+11);u64 full=0;for(int i=0;i<N;i++)if(b0[i])full|=1ull<<i;
  int st=N-__builtin_popcountll(full),best=st;long long tot=1;L[st]=make_unique<Set>();L[st]->add(full);
  for(int c=st;c<N;c++){if(!L[c])continue;best=c;
    for(u64 s:L[c]->t){if(!s)continue;u8 b[N];for(int i=0;i<N;i++)b[i]=s>>i&1?b0[i]:0;
      Move m[MV];int k=gen(b,m);
      for(int j=0;j<k;j++){u64 q=s;for(int y=m[j].t;y<=m[j].b;y++)for(int x=m[j].l;x<=m[j].r;x++)q&=~(1ull<<(y*C+x));
        if(!q){*states=tot;return N;}
        auto&d=L[c+m[j].n];if(!d)d=make_unique<Set>();if(d->add(q)&&++tot>limit){*states=tot;return -1;}}}
    L[c].reset();}
  *states=tot;return best;}
