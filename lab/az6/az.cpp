// 알파제로식 1인용 MCTS. 신경망 계산은 파이썬이 묶음으로 하고, 여기서는 트리와 자기 플레이 기록을 맡는다.
#include "exact.cpp"
#include <random>
#include <unordered_map>
typedef uint16_t u16;enum{MM=64};
// 같은 상태는 순서가 달라도 노드 하나로 합친다(DAG). Q는 노드에, 방문 수와 사전 확률은 간선에 둔다.
struct Nd{u64 m;int e0;short nc;u8 cl,top;bool ex,sv;int n;float w,v;}; // cl 지운 개수, top 아래에서 본 최고 최종 점수, sv 끝까지 다 봄
struct Ed{int c,n;float lg,pr;u16 a;};
struct Rec{u8 b[N];int k;u16 a[MM];float pi[MM];float y;};
struct Game{u8 b0[N];vector<Nd> t;vector<Ed> e;unordered_map<u64,int> id;int root,cnt,evals,best;bool done;vector<int> pn,pe;vector<float> nz;vector<pair<int,Rec>> rec;mt19937_64 r;float lo,hi;};
static vector<Game> GS;static int SIMS;static bool PLAY;static float BETA=3,CP=1.25f;
static mutex RM;static vector<Rec> OUT;static long long GAMES,SUMTOP;
static int node(Game&g,u64 m){auto[it,nw]=g.id.try_emplace(m,(int)g.t.size());if(nw)g.t.push_back({m,0,0,(u8)(N-__builtin_popcountll(m)),0,false,false,0,0,0});return it->second;}
static void setb(Game&g,const u8*b){memcpy(g.b0,b,N);u64 f=0;for(int i=0;i<N;i++)if(b[i])f|=1ull<<i;
  g.t.clear();g.e.clear();g.id.clear();g.root=node(g,f);g.cnt=g.evals=g.best=0;g.done=false;g.nz.clear();g.rec.clear();g.lo=N;g.hi=0;}
static void rnd(Game&g){u8 b[N];int s;do{s=0;for(auto&x:b)s+=x=1+g.r()%9;}while(s%10);setb(g,b);}
static void bd(const Game&g,u64 m,u8*b){for(int i=0;i<N;i++)b[i]=m>>i&1?g.b0[i]:0;}
static float qv(const Nd&c,float d){return c.sv?c.top:c.n?c.w/c.n:d;}
static void back(Game&g,float v){g.lo=min(g.lo,v);g.hi=max(g.hi,v);for(int x:g.pn){g.t[x].n++;g.t[x].w+=v;}for(int e:g.pe)g.e[e].n++;}
static bool settle(Game&g,int x){Nd&p=g.t[x];bool all=true;for(int j=0;j<p.nc;j++){Nd&c=g.t[g.e[p.e0+j].c];p.top=max(p.top,c.top);all&=c.sv;}return p.sv=all;}
static void up(Game&g){for(int i=(int)g.pn.size()-2;i>=0;i--)settle(g,g.pn[i]);}
// 개선된 정책: 신경망 로짓 + BETA*(예상 최종 점수). 안 가 본 수는 평균 평가로 채운다(Gumbel MuZero 방식)
static void improved(Game&g,float*pi){Nd&r=g.t[g.root];Ed*E=&g.e[r.e0];float sp=0,sq=0;int sn=0;
  for(int j=0;j<r.nc;j++){Nd&c=g.t[E[j].c];if(c.n||c.sv){sp+=E[j].pr;sq+=E[j].pr*qv(c,0);sn+=E[j].n;}}
  float vm=sp>0?(r.v+sn*(sq/sp))/(1+sn):r.v,mx=-1e30f,z=0;
  for(int j=0;j<r.nc;j++){pi[j]=E[j].lg+BETA*qv(g.t[E[j].c],vm);mx=max(mx,pi[j]);}
  for(int j=0;j<r.nc;j++)z+=pi[j]=exp(pi[j]-mx);for(int j=0;j<r.nc;j++)pi[j]/=z;}
static void advance(Game&g){Nd&r=g.t[g.root];float pi[MM];improved(g,pi);int j=0;
  if(PLAY){Rec q;bd(g,r.m,q.b);q.k=r.nc;for(int i=0;i<r.nc;i++){q.a[i]=g.e[r.e0+i].a;q.pi[i]=pi[i];}g.rec.push_back({g.root,q});
    float u=(g.r()>>40)/16777216.f;while(j<r.nc-1&&(u-=pi[j])>0)j++;}
  else for(int i=1;i<r.nc;i++)if(pi[i]>pi[j])j=i;
  g.root=g.e[r.e0+j].c;g.cnt=0;g.nz.clear();}
static void finish(Game&g){
  if(!PLAY){g.done=true;return;}
  vector<int> o(g.t.size());for(size_t i=0;i<o.size();i++)o[i]=i;sort(o.begin(),o.end(),[&](int a,int b){return g.t[a].cl>g.t[b].cl;});
  for(int x:o)if(g.t[x].ex)settle(g,x);
  {lock_guard<mutex> l(RM);GAMES++;SUMTOP+=g.best;for(auto&[x,q]:g.rec){int c=g.t[x].cl;q.y=(g.t[x].top-c)/(float)(N-c);OUT.push_back(q);}}
  rnd(g);}
// 신경망이 필요한 잎을 찾을 때까지 진행한다. 끝난 가지는 다시 가지 않는다.
static int pick(Game&g,Move*mv){auto&t=g.t;
  while(!g.done){Nd&r=t[g.root];
    if(!PLAY&&g.best==N){g.done=true;break;}
    if(r.sv&&!r.nc){finish(g);continue;}
    if(!PLAY&&t[0].sv){g.done=true;break;}
    if(r.ex&&(r.sv||g.cnt>=SIMS)){advance(g);continue;}
    int x=g.root;g.pn.assign(1,x);g.pe.clear();bool dead=false;
    while(t[x].ex){Nd&p=t[x];float fp=p.n?p.w/p.n:p.v,sc=max(1.f,g.hi-g.lo),bs=-1e30f,sn=sqrtf(p.n+1);int bj=-1;
      if(PLAY&&x==g.root&&g.nz.empty()){gamma_distribution<float> G(min(1.f,10.f/p.nc));float z=1e-9f;for(int j=0;j<p.nc;j++){g.nz.push_back(G(g.r));z+=g.nz.back();}for(auto&q:g.nz)q/=z;}
      for(int j=0;j<p.nc;j++){Ed&e=g.e[p.e0+j];Nd&c=t[e.c];if(c.sv)continue;float pr=e.pr;if(PLAY&&x==g.root)pr=.75f*pr+.25f*g.nz[j];
        float s=(qv(c,fp)-g.lo)/sc+CP*pr*sn/(1+e.n);if(s>bs){bs=s;bj=j;}}
      if(bj<0){settle(g,x);up(g);dead=true;break;}
      g.pe.push_back(p.e0+bj);x=g.e[p.e0+bj].c;g.pn.push_back(x);}
    if(dead)continue;
    u8 b[N];bd(g,t[x].m,b);int k=gen(b,mv);
    if(!k){t[x].sv=true;t[x].top=t[x].cl;g.best=max(g.best,(int)t[x].cl);up(g);back(g,t[x].cl);continue;}
    if(k>MM)abort();
    return k;}
  return 0;}
API void az_init(int G,const u8*b,int sims,int play,u64 seed){GS.assign(G,Game());SIMS=sims;PLAY=play;OUT.clear();GAMES=SUMTOP=0;
  for(int i=0;i<G;i++){GS[i].r.seed(seed*1000003+i);if(play)rnd(GS[i]);else setb(GS[i],b+i*N);}}
API void az_sims(int s){SIMS=s;}
// 묶음 하나: bd[G][N], cv[G][N], act[G][MM], slot[G]. 반환은 잎 개수
API int az_select(u8*ob,u8*oc,int16_t*oa,int*slot){int G=GS.size();vector<int> k(G);vector<u8> cc(G*N);vector<int16_t> aa(G*MM);
  me.each(G,8,[&](int,int a,int z){Move mv[MV];int cv[N];for(int i=a;i<z;i++){Game&g=GS[i];if(!(k[i]=pick(g,mv)))continue;
    const int x=g.pn.back();const u64 m0=g.t[x].m;u8 b[N];bd(g,m0,b);cover(mv,k[i],cv);for(int j=0;j<N;j++)cc[i*N+j]=min(cv[j],255);
    g.t[x].e0=g.e.size();g.t[x].nc=k[i];
    for(int j=0;j<k[i];j++){u64 m=m0;for(int y=mv[j].t;y<=mv[j].b;y++)for(int q=mv[j].l;q<=mv[j].r;q++)m&=~(1ull<<(y*C+q));
      u16 ac=(mv[j].t*C+mv[j].l)*N+mv[j].b*C+mv[j].r;aa[i*MM+j]=ac;int c=node(g,m);g.e.push_back({c,0,0,0,ac});}}});
  int n=0;for(int i=0;i<G;i++)if(k[i]){bd(GS[i],GS[i].t[GS[i].pn.back()].m,ob+n*N);memcpy(oc+n*N,&cc[i*N],N);memcpy(oa+n*MM,&aa[i*MM],MM*2);slot[n++]=i;}
  return n;}
API void az_update(int n,const int*slot,const float*lg,const float*v){
  me.each(n,16,[&](int,int a,int z){for(int i=a;i<z;i++){Game&g=GS[slot[i]];Nd&p=g.t[g.pn.back()];const float*l=lg+i*MM;float mx=-1e30f,s=0;
    for(int j=0;j<p.nc;j++)mx=max(mx,l[j]);for(int j=0;j<p.nc;j++)s+=exp(l[j]-mx);
    for(int j=0;j<p.nc;j++){Ed&c=g.e[p.e0+j];c.lg=l[j];c.pr=exp(l[j]-mx)/s;}
    p.ex=true;p.v=p.cl+v[i]*(N-p.cl);g.cnt++;g.evals++;back(g,p.v);}});}
API int az_drain(u8*b,int16_t*a,float*pi,float*y,int cap,long long*games,long long*sum){int n=min(cap,(int)OUT.size());
  for(int i=0;i<n;i++){Rec&q=OUT[OUT.size()-1-i];memcpy(b+i*N,q.b,N);for(int j=0;j<MM;j++){a[i*MM+j]=j<q.k?q.a[j]:0;pi[i*MM+j]=j<q.k?q.pi[j]:-1;}y[i]=q.y;}
  OUT.resize(OUT.size()-n);*games=GAMES;*sum=SUMTOP;return n;}
API void az_result(int*top,int*ev,int*sv){for(size_t i=0;i<GS.size();i++){top[i]=GS[i].best;ev[i]=GS[i].evals;sv[i]=GS[i].t[0].sv||GS[i].best==N;}}
