// 사과게임 솔버: 지운 개수별로 층을 나눈 빔 서치. 판 크기는 빌드할 때 -DROWS, -DCOLS로 정한다(기본 10행 17열).
#include <cstdint>
#include <cstring>
#include <vector>
#include <algorithm>
#include <memory>
#ifndef __wasm__
#include <thread>
#include <atomic>
#include <mutex>
#include <condition_variable>
#include <functional>
#endif
using namespace std;
typedef uint8_t u8; typedef uint64_t u64;
#ifndef ROWS
#define ROWS 10
#define COLS 17
#endif
enum{R=ROWS,C=COLS,N=R*C,MV=R*(R+1)/2*C}; // MV: (위,아래,왼쪽)마다 가능한 수는 하나뿐
#define API extern "C" __attribute__((visibility("default"),used))
struct Move{u8 t,l,b,r,n;};
static u64 xs(u64&s){s^=s<<13;s^=s>>7;s^=s<<17;return s;}
static const struct Zob{u64 z[N][10];Zob(){u64 s=88172645463325252ull;for(auto&a:z)for(auto&x:a)x=xs(s);}}ZB;
static const auto&Z=ZB.z;
static u64 mix(u64 x){x=(x^x>>30)*0xBF58476D1CE4E5B9ull;x=(x^x>>27)*0x94D049BB133111EBull;return x^x>>31;}
static int gen(const u8*b,Move*o){
  int k=0;
  for(int t=0;t<R;t++){
    int s[C]={0},c[C]={0};
    for(int e=t;e<R;e++){
      const u8*row=b+e*C;bool any=false;
      for(int i=0;i<C;i++){s[i]+=row[i];c[i]+=row[i]>0;any|=row[i]>0;}
      if(!any)continue;
      for(int l=0;l<C;l++){ if(!s[l]||s[l]>10)continue;
        int q=0,n=0;
        for(int r=l;r<C;r++){q+=s[r];n+=c[r];if(q<10)continue;
          if(q==10){bool a=false,z=false;for(int i=l;i<=r;i++){a|=b[t*C+i]>0;z|=row[i]>0;}
            if(a&&z)o[k++]={(u8)t,(u8)l,(u8)e,(u8)r,(u8)n};}
          break;}}
    }}
  return k;
}
static float A=1,B=.6f,D=1.5f;
static float AL=0,LW[40];static bool lin=false;API void alpha(float a){AL=a;}
API void linear(const float*w){lin=w;if(w)memcpy(LW,w,160);}
API void params(float a,float b,float d){A=a;B=b;D=d;}
static void cover(const Move*m,int k,int*cv){
  int d[(R+1)*(C+1)]={0};const int W=C+1;
  for(int i=0;i<k;i++){d[m[i].t*W+m[i].l]++;d[m[i].t*W+m[i].r+1]--;d[(m[i].b+1)*W+m[i].l]--;d[(m[i].b+1)*W+m[i].r+1]++;}
  for(int y=0;y<R;y++)for(int x=0;x<C;x++){int v=d[y*W+x];if(y)v+=d[(y-1)*W+x];if(x)v+=d[y*W+x-1];if(x&&y)v-=d[(y-1)*W+x-1];d[y*W+x]=v;cv[y*C+x]=v;}
}
// ---- 신경망: 특징 40개 -> 32 -> 16 -> 1 (MLP)
enum{F1=40,EX=117,IN=F1+EX,H1=64,H2=32};
static float w1[H1][IN],b1[H1],w2[H2][H1],b2[H2],w3[H2],b3[1];
API int nweights(){return H1*IN+H1+H2*H1+H2+H2+1;}
API void load(const float*p){auto g=[&](void*d,int n){memcpy(d,p,n*4);p+=n;};
  g(w1,H1*IN);g(b1,H1);g(w2,H2*H1);g(b2,H2);g(w3,H2);g(b3,1);}
// 숫자별 남은 개수 / 어떤 수에도 안 걸리는 개수 / 1~2가지에만 걸리는 개수 / 크기별 수의 개수 / 전체 요약
static void feats(const u8*b,const Move*m,int k,const int*cv,float*f){
  memset(f,0,F1*4);int left=0,sum=0,un=0,adj=0;
  for(int i=0;i<N;i++){int v=b[i];if(!v)continue;left++;sum+=v;f[v-1]+=.1f;
    if(!cv[i]){f[8+v]+=.1f;un++;}else if(cv[i]<3)f[17+v]+=.1f;
    if(i%C<C-1&&b[i+1]==v)adj++;if(i<N-C&&b[i+C]==v)adj++;}
  for(int i=0;i<k;i++)f[27+min(m[i].n-2,4)]+=.1f;
  int dis=0;u8 us[N]={0}; // 서로 겹치지 않게 고를 수 있는 수의 개수(작은 것부터)
  for(int n=2;n<=10;n++)for(int i=0;i<k;i++)if(m[i].n==n){bool ok=true;
    for(int y=m[i].t;y<=m[i].b&&ok;y++)for(int x=m[i].l;x<=m[i].r;x++)if(us[y*C+x]){ok=false;break;}
    if(ok){dis++;for(int y=m[i].t;y<=m[i].b;y++)memset(us+y*C+m[i].l,1,m[i].r-m[i].l+1);}}
  int free_=0;for(int i=0;i<N;i++)free_+=us[i]&&b[i];
  f[32]=left*.02f;f[33]=sum*.005f;f[34]=un*.05f;f[35]=k*.03f;f[36]=dis*.1f;f[37]=free_*.03f;f[38]=adj*.05f;f[39]=left?sum/(float)left*.3f:0;
}
static void feats2(const u8*b,const int*cv,float*f){
  memset(f,0,EX*4);int down[C]={0};
  auto pair=[&](int a,int c){if(a>c)swap(a,c);f[72+c*(c-1)/2+a-1]+=.1f;};
  for(int y=0;y<R;y++){int left=0;for(int x=0;x<C;x++){int i=y*C+x,v=b[i];if(!v)continue;
    f[(v-1)*8+min(cv[i],7)]+=.1f;if(left)pair(left,v);if(down[x])pair(down[x],v);left=down[x]=v;}}
}
static float net(const u8*b,const Move*m,int k,const int*cv){
  float x[IN],y[H1],z[H2];feats(b,m,k,cv,x);feats2(b,cv,x+F1);
  for(int i=0;i<H1;i++){float a=0;for(int j=0;j<IN;j++)a+=w1[i][j]*x[j];a+=b1[i];y[i]=a>0?a:0;}
  for(int i=0;i<H2;i++){float a=0;for(int j=0;j<H1;j++)a+=w2[i][j]*y[j];a+=b2[i];z[i]=a>0?a:0;}
  float o=b3[0];for(int i=0;i<H2;i++)o+=w3[i]*z[i];return o;
}
// ---- 스레드 풀. 표(ticket)에 세대·다음 번호·개수를 함께 넣어, 늦게 깬 스레드가 지난 작업을 집지 못하게 한다.
#ifndef __wasm__
struct Pool{
  vector<thread> th;atomic<u64> ticket{0};atomic<int> done{0};atomic<bool> quit{false};
  const function<void(int)>*job=nullptr;mutex m;condition_variable cv;u64 gen_=0;
  explicit Pool(int n){for(int i=0;i<n;i++)th.emplace_back([this]{loop();});}
  ~Pool(){{lock_guard<mutex> g(m);quit=true;}cv.notify_all();for(auto&t:th)t.join();}
  static bool open(u64 t){return (t>>20&0xFFFFF)<(t&0xFFFFF);}
  bool step(){
    u64 t=ticket.load(memory_order_acquire);
    while(open(t))if(ticket.compare_exchange_weak(t,t+(1ull<<20),memory_order_acq_rel)){
      (*job)(t>>20&0xFFFFF);done.fetch_add(1,memory_order_release);return true;}
    return false;
  }
  void loop(){
    for(int idle=0;!quit;){
      if(step()){idle=0;continue;}
      if(++idle<2000){this_thread::yield();continue;}
      unique_lock<mutex> g(m);cv.wait(g,[&]{return quit||open(ticket.load());});idle=0;
    }
  }
  void run(int n,const function<void(int)>&f){
    if(!n)return;
    {lock_guard<mutex> g(m);job=&f;done=0;ticket.store(++gen_<<40|(u64)n,memory_order_release);}
    cv.notify_all();while(step());
    while(done.load(memory_order_acquire)<n)this_thread::yield();
  }
};
#endif
// ---- 빔 서치
struct Node{int par;Move m;};
struct St{u8 b[N];u64 h;int node;float ev;int sum;};
struct Cand{float s;int par;Move m;u64 h;};
// 호출한 스레드마다 하나씩 갖는 상태. 가중치와 params는 전역이며 푸는 동안 바꾸지 않는다.
struct Ctx{
  u64 rs=88172645463325252ull;int T=1;vector<Node> nodes;Move P[N/2+1];int PL=0;
#ifndef __wasm__
  unique_ptr<Pool> pool;
#endif
  // [0,n)을 grain개씩 나눠 f(조각 번호, 시작, 끝)을 실행. 나누는 방식이 스레드 수와 무관해 결과도 같다.
  template<class F>void each(int n,int grain,F f){
    int k=(n+grain-1)/grain;auto g=[&](int i){f(i,i*grain,min(n,(i+1)*grain));};
#ifndef __wasm__
    if(T>1&&k>1){if(!pool||(int)pool->th.size()!=T-1)pool.reset(new Pool(T-1));pool->run(k,g);return;}
#endif
    for(int i=0;i<k;i++)g(i);
  }
};
#ifdef __wasm__
static Ctx me; // WASI에는 thread_local 소멸자 등록 함수가 없고 스레드도 하나뿐이다
#else
static thread_local Ctx me;
#endif
static thread_local float SL=0,AMP=1;static thread_local int CPP=0;API void tune(float sl,float amp,int cpp){SL=sl;AMP=amp;CPP=cpp;}
// mode 5: 점수를 직접 목표로 학습하는 계수. [숫자 9][안 덮임 9][1~2번 덮임 9][수 크기 5] x (기본, 국면 기울기)
static thread_local float W5[64];API void set5(const float*w){memcpy(W5,w,sizeof W5);}
static float eval5(const u8*b,const Move*mv,int k,const int*cv){
  int left=0;for(int i=0;i<N;i++)left+=b[i]>0;float ph=left/(float)N-.5f,w[32],t[3][10]={{0}};
  for(int i=0;i<32;i++)w[i]=W5[i]+ph*W5[32+i];
  for(int v=1;v<10;v++){t[2][v]=w[v-1];t[0][v]=w[v-1]+w[8+v];t[1][v]=w[v-1]+w[17+v];}
  float e=0;for(int i=0;i<N;i++)e+=t[cv[i]==0?0:cv[i]<3?1:2][b[i]];
  for(int i=0;i<k;i++)e+=w[27+min(mv[i].n-2,4)];
  return e;
}
static float evalState(const St&s,int mode){
  Move mv[MV];int k=gen(s.b,mv);
  if(mode==0)return A*s.sum;
  int cv[N];cover(mv,k,cv);
  if(mode==5)return eval5(s.b,mv,k,cv);
  if(mode==2)return net(s.b,mv,k,cv);
  if(mode==3){float x[IN];feats(s.b,mv,k,cv,x);float o=0;for(int i=0;i<IN;i++)o+=x[i]*LW[i];return o;}
  int un=0;for(int i=0;i<N;i++)un+=s.b[i]&&!cv[i];
  float e=A*s.sum-B*k+D*un;return mode==4?e+AL*net(s.b,mv,k,cv):e;
}
static void apply(St&s,const Cand&q){
  for(int y=q.m.t;y<=q.m.b;y++)memset(s.b+y*C+q.m.l,0,q.m.r-q.m.l+1);
  s.sum-=10;s.h=q.h;
}
// 점수가 좋은 순으로 서로 다른 판을 cap개까지 v 앞쪽에 모은다. 필요한 만큼만 부분 선택하므로 전체 정렬이 없다.
static int pickUnique(vector<Cand>&v,int cap,vector<u64>&tab){
  size_t sz=64;while(sz<(size_t)cap*2)sz*=2;
  tab.assign(sz,0);int out=0;size_t i=0;
  while(out<cap&&i<v.size()){
    size_t e=min(v.size(),i+(cap-out));
    if(e<v.size())nth_element(v.begin()+i,v.begin()+e,v.end(),[](const Cand&a,const Cand&b){return a.s<b.s;});
    for(;i<e;i++){u64 key=v[i].h|1;size_t p=(v[i].h>>20)&(sz-1);
      while(tab[p]&&tab[p]!=key)p=(p+1)&(sz-1);
      if(!tab[p]){tab[p]=key;v[out++]=v[i];}}
  }
  return out;
}
// dump: 특정 층의 상태를 뽑을 때 사용
static int run(Ctx&X,const u8*b0,int K0,int mode,int mult,Move*path,int*plen,int dl=-1,vector<St>*dump=nullptr){
  const float amp=AMP;const int cpp=CPP;vector<int> KK(N+11);for(int c=0;c<N+11;c++)KK[c]=max(1,(int)(K0*exp2f(SL*(c/(float)N-.5f))+.5f));const int mu=mode?mult:1;vector<int> used;const float shift=mode==2?0:A*10;const u64 salt=xs(X.rs);
  auto&nodes=X.nodes;nodes.clear();nodes.push_back({-1,{}});
  vector<vector<St>> L(N+1);vector<vector<Cand>> cd(N+11);vector<float> cut(N+11,1e30f);
  vector<vector<Cand>> loc;vector<u64> tab;vector<float> ev;vector<int> id;
  St s0;memcpy(s0.b,b0,N);s0.h=0;s0.node=0;s0.sum=0;int start=0;
  for(int i=0;i<N;i++){s0.h^=Z[i][b0[i]];s0.sum+=b0[i];start+=!b0[i];}
  s0.ev=evalState(s0,mode);
  int best=start,bn=0;
  for(int c=start;c<=N;c++){
    const int K=KK[c],cap=K*mu;auto&v=cd[c];int n=0;const int base=nodes.size();
    auto build=[&](St&s,const Cand&q){s=L[c-q.m.n][q.par];apply(s,q);}; // 부모는 최대 10층 앞에 있음
    if(c==start){L[c].push_back(s0);if(c==dl&&dump){*dump=L[c];return best;}}
    else{
      if(v.empty())continue;
      n=pickUnique(v,cap,tab);ev.resize(n);id.resize(n);
      X.each(n,32,[&](int,int a,int z){St s;for(int i=a;i<z;i++){build(s,v[i]);ev[i]=evalState(s,mode);id[i]=i;}});
      if(c==dl&&dump){dump->resize(n);for(int i=0;i<n;i++)build((*dump)[i],v[i]);return c;}
      if(n>K&&cpp){ // 한 부모에서 최대 cpp개. 모자라면 남은 것 중 좋은 순으로 채운다
        sort(id.begin(),id.end(),[&](int a,int b){return ev[a]<ev[b];});int mk=0;for(int q:KK)mk=max(mk,q);used.assign(11*(mk+1),0);vector<int> a,z;
        for(int i:id){int&u=used[v[i].m.n*mk+v[i].par];if(u<cpp&&(int)a.size()<K){u++;a.push_back(i);}else z.push_back(i);}
        a.insert(a.end(),z.begin(),z.end());id.swap(a);n=K;}
      else if(n>K){nth_element(id.begin(),id.begin()+K,id.end(),[&](int a,int b){return ev[a]<ev[b];});n=K;}
      L[c].resize(n);nodes.resize(base+n);best=c;bn=base;
    }
    // 살아남은 상태를 만들고 다음 수를 펼친다. 후보는 조각별로 모았다가 층별로 합친다.
    const int m=L[c].size(),chunks=(m+31)/32;
    if((int)loc.size()<chunks*9)loc.resize(chunks*9);
    X.each(m,32,[&](int ch,int a,int z){
      Move mv[MV];vector<Cand>*o=&loc[ch*9];for(int j=0;j<9;j++)o[j].clear();
      for(int i=a;i<z;i++){St&s=L[c][i];
        if(c!=start){const Cand&q=v[id[i]];build(s,q);s.ev=ev[id[i]];nodes[base+i]={s.node,q.m};s.node=base+i;}
        int k=gen(s.b,mv);
        for(int j=0;j<k;j++){const Move&w=mv[j];u64 h=s.h;
          for(int y=w.t;y<=w.b;y++)for(int x=w.l;x<=w.r;x++){int p=y*C+x;h^=Z[p][s.b[p]]^Z[p][0];}
          float rm=shift;if(mode==5){rm=0;for(int y=w.t;y<=w.b;y++)for(int x=w.l;x<=w.r;x++)if(int d=s.b[y*C+x])rm+=W5[d-1];}
          float sc=s.ev-rm+(mix(h^salt^(u64)i<<40)&1023)*(amp/1024);
          if(sc<=cut[c+w.n])o[w.n-2].push_back({sc,i,w,h});}}});
    X.each(9,1,[&](int j,int,int){auto&t=cd[c+j+2];
      for(int ch=0;ch<chunks;ch++){auto&o=loc[ch*9+j];t.insert(t.end(),o.begin(),o.end());}
      const size_t keep=(size_t)KK[c+j+2]*mu*3;if(t.size()>keep*2+64){nth_element(t.begin(),t.begin()+keep-1,t.end(),[](const Cand&a,const Cand&b){return a.s<b.s;});
        cut[c+j+2]=t[keep-1].s;t.resize(keep);}});
    vector<Cand>().swap(v);
    if(c-10>=start)vector<St>().swap(L[c-10]);
  }
  if(plen){int n=0;for(int x=bn;x>0;x=nodes[x].par)path[n++]=nodes[x].m;reverse(path,path+n);*plen=n;}
  return best;
}
static u8 inb[N];
API u8*inbuf(){return inb;} API Move*pathbuf(){return me.P;} API int pathlen(){return me.PL;}
API int solve(const u8*b,int K,int mode,int mult){return run(me,b,K,mode,mult,me.P,&me.PL);}
API void seed(u64 s){me.rs=s*0x9E3779B97F4A7C15ull|1;}
API void threads(int n){me.T=max(1,min(n,64));} // 이 스레드에서 부르는 solve가 쓸 스레드 수. WASM은 항상 1개
#ifndef __wasm__
// 학습용: 한 판에서 같은 층의 상태 G개와, 각각을 빔 폭 rollK로 reps번 끝까지 풀었을 때 남은 사과 수(lab[G][reps])
API int sample(const u8*b,int level,int K,int mode,int mult,int rollK,int reps,int G,u8*outb,float*lab){
  vector<St> d;run(me,b,K,mode,mult,nullptr,nullptr,level,&d);
  if((int)d.size()<G)return 0;
  for(size_t i=d.size()-1;i>0;i--)swap(d[i],d[xs(me.rs)%(i+1)]);
  for(int i=0;i<G;i++){memcpy(outb+i*N,d[i].b,N);
    for(int j=0;j<reps;j++)lab[i*reps+j]=N-run(me,d[i].b,rollK,1,3,nullptr,nullptr);}
  return G;
}
// 넓은 빔을 한 번 풀고, 층마다 상태 GG개를 뽑는다. dep = 그 상태의 자손이 도달한 가장 깊은 층.
// 앞쪽 최대 4개는 최고 점수에 도달한 조상, 나머지는 도달하지 못한 상태. 반환값은 층(그룹) 수.
API int trace(const u8*b,int K,int mode,int mult,int GG,u8*outb,int*npos,int*best){
  *best=run(me,b,K,mode,mult,nullptr,nullptr);auto&nd=me.nodes;int n=nd.size();
  vector<int> cnt(n),dep(n);vector<vector<int>> at(N+1);
  for(int i=0;i<N;i++)cnt[0]+=!b[i];
  for(int i=1;i<n;i++)cnt[i]=cnt[nd[i].par]+nd[i].m.n;
  for(int i=n-1;i>=0;i--){dep[i]=max(dep[i],cnt[i]);if(i)dep[nd[i].par]=max(dep[nd[i].par],dep[i]);at[cnt[i]].push_back(i);}
  int g=0;
  for(int c=0;c<=N;c++){vector<int> P,Q;for(int i:at[c])(dep[i]==*best?P:Q).push_back(i);
    for(auto*v:{&P,&Q})for(size_t i=v->size();i>1;i--)swap((*v)[i-1],(*v)[xs(me.rs)%i]);
    int np=min<int>(4,P.size());if(!np||(int)Q.size()<GG-np)continue;
    for(int j=0;j<GG;j++){u8*o=outb+((size_t)g*GG+j)*N;memcpy(o,b,N);
      for(int x=j<np?P[j]:Q[j-np];x>0;x=nd[x].par){const Move&m=nd[x].m;for(int y=m.t;y<=m.b;y++)memset(o+y*C+m.l,0,m.r-m.l+1);}}
    npos[g++]=np;}
  return g;
}
API void featall(const u8*b,int n,float*o){Move mv[MV];for(int i=0;i<n;i++){int cv[N],k=gen(b+i*N,mv);cover(mv,k,cv);feats(b+i*N,mv,k,cv,o+i*IN);feats2(b+i*N,cv,o+i*IN+F1);}}
API float neteval(const u8*b){Move mv[MV];int cv[N],k=gen(b,mv);cover(mv,k,cv);return net(b,mv,k,cv);}
API void featb(const u8*b,int n,float*o){Move mv[MV];for(int i=0;i<n;i++){int cv[N],k=gen(b+i*N,mv);cover(mv,k,cv);feats(b+i*N,mv,k,cv,o+i*IN);}}
#endif
