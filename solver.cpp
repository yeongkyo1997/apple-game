// 사과게임 솔버: 지운 개수별로 층을 나눈 빔 서치. 판은 항상 10행 17열.
#include <cstdint>
#include <cstring>
#include <vector>
#include <algorithm>
#include <unordered_set>
using namespace std;
typedef uint8_t u8; typedef uint64_t u64;
enum{R=10,C=17,N=170};
#define API extern "C" __attribute__((visibility("default"),used))
struct Move{u8 t,l,b,r,n;};
static u64 Z[N][10],rs=88172645463325252ull;
static u64 rnd(){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return rs;}
static void init(){static bool d=false;if(d)return;d=true;for(auto&a:Z)for(auto&x:a)x=rnd();}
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
enum{IN=40,H1=32,H2=16};
static float w1[H1][IN],b1[H1],w2[H2][H1],b2[H2],w3[H2],b3[1];
API int nweights(){return H1*IN+H1+H2*H1+H2+H2+1;}
API void load(const float*p){auto g=[&](void*d,int n){memcpy(d,p,n*4);p+=n;};
  g(w1,H1*IN);g(b1,H1);g(w2,H2*H1);g(b2,H2);g(w3,H2);g(b3,1);}
// 숫자별 남은 개수 / 어떤 수에도 안 걸리는 개수 / 1~2가지에만 걸리는 개수 / 크기별 수의 개수 / 전체 요약
static void feats(const u8*b,const Move*m,int k,const int*cv,float*f){
  memset(f,0,IN*4);int left=0,sum=0,un=0,adj=0;
  for(int i=0;i<N;i++){int v=b[i];if(!v)continue;left++;sum+=v;f[v-1]+=.1f;
    if(!cv[i]){f[8+v]+=.1f;un++;}else if(cv[i]<3)f[17+v]+=.1f;
    if(i%C<C-1&&b[i+1]==v)adj++;if(i<N-C&&b[i+C]==v)adj++;}
  for(int i=0;i<k;i++)f[27+min(m[i].n-2,4)]+=.1f;
  int dis=0;static u8 us[N];memset(us,0,N); // 서로 겹치지 않게 고를 수 있는 수의 개수(작은 것부터)
  for(int n=2;n<=10;n++)for(int i=0;i<k;i++)if(m[i].n==n){bool ok=true;
    for(int y=m[i].t;y<=m[i].b&&ok;y++)for(int x=m[i].l;x<=m[i].r;x++)if(us[y*C+x]){ok=false;break;}
    if(ok){dis++;for(int y=m[i].t;y<=m[i].b;y++)memset(us+y*C+m[i].l,1,m[i].r-m[i].l+1);}}
  int free_=0;for(int i=0;i<N;i++)free_+=us[i]&&b[i];
  f[32]=left*.02f;f[33]=sum*.005f;f[34]=un*.05f;f[35]=k*.03f;f[36]=dis*.1f;f[37]=free_*.03f;f[38]=adj*.05f;f[39]=left?sum/(float)left*.3f:0;
}
static float net(const u8*b,const Move*m,int k,const int*cv){
  float x[IN],y[H1],z[H2];feats(b,m,k,cv,x);
  for(int i=0;i<H1;i++){float a=0;for(int j=0;j<IN;j++)a+=w1[i][j]*x[j];a+=b1[i];y[i]=a>0?a:0;}
  for(int i=0;i<H2;i++){float a=0;for(int j=0;j<H1;j++)a+=w2[i][j]*y[j];a+=b2[i];z[i]=a>0?a:0;}
  float o=b3[0];for(int i=0;i<H2;i++)o+=w3[i]*z[i];return o;
}
// ---- 빔 서치
struct Node{int par;Move m;};
struct St{u8 b[N];u64 h;int node;float ev;int sum;};
struct Cand{float s;int par;Move m;u64 h;};
static vector<Node> nodes;
static float evalState(St&s,int mode,Move*mv,int&k){
  k=gen(s.b,mv);
  if(mode==0)return A*s.sum;
  int cv[N];cover(mv,k,cv);
  if(mode==2)return net(s.b,mv,k,cv);
  if(mode==3){float x[IN];feats(s.b,mv,k,cv,x);float o=0;for(int i=0;i<IN;i++)o+=x[i]*LW[i];return o;}
  int un=0;for(int i=0;i<N;i++)un+=s.b[i]&&!cv[i];
  float e=A*s.sum-B*k+D*un;return mode==4?e+AL*net(s.b,mv,k,cv):e;
  return A*s.sum-B*k+D*un;
}
// dump: 특정 층의 상태를 뽑을 때 사용
static int run(const u8*b0,int K,int mode,int mult,Move*path,int*plen,int dl=-1,vector<St>*dump=nullptr){
  init();nodes.clear();nodes.push_back({-1,{}});
  vector<vector<St>> lv(N+1);vector<vector<Cand>> cd(N+1);
  vector<vector<St>> &L=lv;
  St s0;memcpy(s0.b,b0,N);s0.h=0;s0.node=0;s0.sum=0;int start=0;
  for(int i=0;i<N;i++){s0.h^=Z[i][b0[i]];s0.sum+=b0[i];start+=!b0[i];}
  static Move mv[4000];int k,best=start,bn=0;
  const size_t cap=(size_t)K*(mode?mult:1);
  auto cmp=[](const Cand&a,const Cand&b){return a.s<b.s;};
  auto trim=[&](vector<Cand>&v,size_t c){if(v.size()>c){nth_element(v.begin(),v.begin()+c,v.end(),cmp);v.resize(c);}};
  int lo=start;
  for(int c=start;c<=N;c++){
    vector<St> cur;
    if(c==start)cur.push_back(s0);
    else{ auto&v=cd[c];if(v.empty())continue;
      sort(v.begin(),v.end(),cmp);unordered_set<u64> seen;
      for(auto&q:v){if(cur.size()>=cap)break;if(!seen.insert(q.h).second)continue;
        // 부모는 최대 10층 앞에 있음
        int pl=c-q.m.n;St s=L[pl][q.par];
        for(int y=q.m.t;y<=q.m.b;y++)memset(s.b+y*C+q.m.l,0,q.m.r-q.m.l+1);
        s.sum-=10;s.h=q.h;nodes.push_back({s.node,q.m});s.node=nodes.size()-1;cur.push_back(s);}
      vector<Cand>().swap(v);
    }
    for(auto&s:cur)s.ev=evalState(s,mode,mv,k);
    if(c>best){best=c;bn=cur[0].node;}
    if(c==dl&&dump){*dump=cur;return best;}
    if((int)cur.size()>K){nth_element(cur.begin(),cur.begin()+K,cur.end(),[](const St&a,const St&b){return a.ev<b.ev;});cur.resize(K);}
    L[c].swap(cur);
    for(int i=0;i<(int)L[c].size();i++){St&s=L[c][i];k=gen(s.b,mv);
      for(int j=0;j<k;j++){Move&m=mv[j];u64 h=s.h;
        for(int y=m.t;y<=m.b;y++)for(int x=m.l;x<=m.r;x++){int p=y*C+x;h^=Z[p][s.b[p]]^Z[p][0];}
        auto&v=cd[c+m.n];v.push_back({s.ev-(mode==2?0:A*10)+(rnd()&1023)*(1.f/1024),i,m,h});
        if(v.size()>cap*6+64)trim(v,cap*3);}}
    if(c-10>=lo)vector<St>().swap(L[c-10]);
  }
  if(plen){int n=0;for(int x=bn;x>0;x=nodes[x].par)path[n++]=nodes[x].m;reverse(path,path+n);*plen=n;}
  return best;
}
static Move P[100];static int PL;static u8 inb[N];static float wb[20000];
API u8*inbuf(){return inb;} API float*wbuf(){return wb;} API Move*pathbuf(){return P;} API int pathlen(){return PL;}
API int solve(const u8*b,int K,int mode,int mult){return run(b,K,mode,mult,P,&PL);}
API void seed(u64 s){init();rs=s*0x9E3779B97F4A7C15ull|1;}
#ifndef __wasm__
// 학습용: 한 판에서 같은 층의 상태 G개와 각각의 최종 점수
API int sample(const u8*b,int level,int K,int mode,int mult,int rollK,int G,u8*outb,u8*outcov,float*lab){
  vector<St> d;run(b,K,mode,mult,nullptr,nullptr,level,&d);
  if(d.empty())return 0;
  for(size_t i=d.size()-1;i>0;i--)swap(d[i],d[rnd()%(i+1)]);
  int g=min<int>(G,d.size());static Move mv[4000];
  for(int i=0;i<g;i++){memcpy(outb+i*N,d[i].b,N);int cv[N];cover(mv,gen(d[i].b,mv),cv);
    for(int j=0;j<N;j++)outcov[i*N+j]=min(cv[j],255);
    lab[i]=N-run(d[i].b,rollK,mode,mult,nullptr,nullptr);}
  return g;
}
API float neteval(const u8*b){static Move mv[4000];int cv[N],k=gen(b,mv);cover(mv,k,cv);return net(b,mv,k,cv);}
API void featb(const u8*b,int n,float*o){static Move mv[4000];for(int i=0;i<n;i++){int cv[N],k=gen(b+i*N,mv);cover(mv,k,cv);feats(b+i*N,mv,k,cv,o+i*IN);}}
#endif
