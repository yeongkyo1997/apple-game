import base64
s=open('game_base.html').read()
def r(a,b):
    global s
    assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
r('<button id="snd">','<button id="ai">AI 풀이</button><button id="snd">')
r('header small{font-size:13px;opacity:.7;margin-right:auto}','header small{font-size:13px;opacity:.7;margin-right:auto}\nheader button{white-space:nowrap}\n@media(max-width:480px){header{gap:6px}header button{font-size:14px;padding:8px 9px}}')
r('시작하기</button></div>','시작하기</button> <button id="go2" hidden>AI는 몇 점?</button></div>')
r('#card button{background:#c8281e;color:#fff;font-size:20px;padding:10px 26px}','#card button{background:#c8281e;color:#fff;font-size:20px;padding:10px 22px;margin:3px}\n#card #go2{background:#3c7a2a}\n#card [hidden]{display:none}')
r('이어서' if '이어서' in s else 'let bg;','let bg,first=null,ai=null,mine=null,run=0;')
r('  layout();\n}\n// 지울','  first=board.slice();layout();\n}\n// 지울')
r("  score=0;left=TIME;pops=[];drag=null;newBoard()","  run++;ai=null;mine=null;score=0;left=TIME;pops=[];drag=null;newBoard()")
r("  score=0;left=TIME;pops=[];drag=null;playing=false","  run++;ai=null;mine=null;first=null;$('go2').hidden=true;score=0;left=TIME;pops=[];drag=null;playing=false")
r("  $('go').textContent='다시 하기'","  mine=score;$('go2').hidden=!first;$('go').textContent='다시 하기'")
r("cv.onpointerup=e=>{\n  if(!drag)return;[drag.X,drag.Y]=pos(e);const p=picked();drag=null;\n  if(p.reduce((a,i)=>a+board[i],0)!==10)return;\n","""function clear(p){
""")
r("beep(p.length);\n  if(!hasMove())end(true);\n};","""beep(p.length);
}
cv.onpointerup=e=>{
  if(!drag)return;[drag.X,drag.Y]=pos(e);const p=picked();drag=null;
  if(p.reduce((a,i)=>a+board[i],0)!==10)return;
  clear(p);if(!hasMove())end(true);
};
// ---- AI 풀이: 빔 서치(C++ -> WASM)를 워커에서 실행
const BEAM={'10x17':400,'15x25':100}; // 크기가 달라도 풀이 시간이 비슷하게
let worker;
function solve(b){
  worker??=new Worker(URL.createObjectURL(new Blob([$('solver').textContent],{type:'text/javascript'})));
  return new Promise((ok,no)=>{worker.onmessage=e=>e.data.error?no(e.data.error):ok(e.data.moves);worker.onerror=no;
    worker.postMessage({size,wasm:$('wasm'+size).textContent.trim(),b,K:BEAM[size]})});
}
const wait=ms=>new Promise(r=>setTimeout(r,ms));
async function runAI(){
  if(!first)return;
  try{ac=ac||new AudioContext();ac.resume()}catch{}
  const id=++run;playing=false;drag=null;pops=[];ai='think';
  board=first.slice();score=0;$('score').textContent=0;$('over').hidden=true;
  // 솔버는 가로로 긴 판 기준이라 세로판은 행과 열을 바꿔서 넘김
  const tall=cols<rows,H=Math.min(cols,rows),W=Math.max(cols,rows),b=new Uint8Array(H*W),pace=170/(H*W);
  for(let y=0;y<H;y++)for(let x=0;x<W;x++)b[y*W+x]=tall?board[x*H+y]:board[y*W+x];
  let moves;
  try{moves=await solve(b)}catch(e){if(id!==run)return;ai=null;$('title').textContent='AI를 실행하지 못했어요';$('msg').textContent='이 브라우저에서 솔버가 열리지 않습니다.';$('go2').hidden=true;$('go').textContent='새로 하기';$('over').hidden=false;return}
  if(id!==run)return;
  ai='play';
  for(const[t,l,bt,r]of moves){
    const[x0,y0,x1,y1]=tall?[t,l,bt,r]:[l,t,r,bt],p=[];
    for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++)if(board[y*cols+x])p.push(y*cols+x);
    drag={x:14+x0*S,y:14+y0*S,X:10+(x1+1)*S,Y:10+(y1+1)*S};
    await wait(230*pace);if(id!==run)return;
    drag=null;clear(p);await wait(110*pace);if(id!==run)return;
  }
  ai=null;await wait(500);if(id!==run)return;
  $('title').textContent=`AI 점수 ${score}점`;
  $('msg').innerHTML=(mine===null?'':`같은 판에서 내 점수는 <strong>${mine}</strong>점<br>`)+'시간제한 없이 푼 결과예요.<br>최적이라는 보장은 없어요.';
  $('go').textContent='새로 하기';$('go2').hidden=true;$('over').hidden=false;
}""")
r("$('snd').onclick=","$('ai').onclick=$('go2').onclick=runAI;\n$('snd').onclick=")
r("$('sec').textContent=Math.ceil(left);","$('sec').textContent=ai?'AI':Math.ceil(left);")
r("  g.globalAlpha=1;\n","""  g.globalAlpha=1;
  if(ai==='think'){g.fillStyle='#000a';g.fillRect(0,0,cv.width,cv.height);g.fillStyle='#fff';g.font='44px Jua,system-ui';g.textAlign='center';g.textBaseline='middle';g.fillText('AI가 푸는 중'+'.'.repeat(1+(t/400|0)%3),cv.width/2,cv.height/2)}
""")
r("if(!playing&&!score)newBoard()","if(!playing&&!score&&!ai)newBoard()")
r("(()=>({cols,rows,board,score,left,playing,mute}))","(()=>({cols,rows,board,score,left,playing,mute,first,mine}))")
r("=d);setSize(","=d);first=d.first||null;mine=d.mine??null;setSize(")
sol='''<script type="text/plain" id="solver">
const made={};
onmessage=async e=>{try{
  let ex=made[e.data.size];
  if(!ex){
    const bin=Uint8Array.from(atob(e.data.wasm),c=>c.charCodeAt(0)),m=await WebAssembly.compile(bin),imp={};
    for(const i of WebAssembly.Module.imports(m))(imp[i.module]??={})[i.name]=()=>0;
    ex=(await WebAssembly.instantiate(m,imp)).exports;ex._initialize?.();ex.params(1,.3,1);made[e.data.size]=ex;
  }
  new Uint8Array(ex.memory.buffer).set(e.data.b,ex.inbuf());
  ex.solve(ex.inbuf(),e.data.K,1,3);
  const n=ex.pathlen(),q=new Uint8Array(ex.memory.buffer,ex.pathbuf(),n*5),moves=[];
  for(let i=0;i<n;i++)moves.push([...q.slice(i*5,i*5+4)]);
  postMessage({moves});
}catch(x){postMessage({error:String(x)})}};
</script>
'''+''.join('<script type="text/plain" id="wasm%s">%s</script>\n'%(z,base64.b64encode(open('s_%s.wasm'%z,'rb').read()).decode()) for z in('10x17','15x25'))
i=s.index('<script>\nconst $');s=s[:i]+sol+s[i:]
s=s.replace('마우스와 터치를 지원합니다.','마우스와 터치를 지원합니다. AI 풀이 버튼을 누르면 빔 서치가 같은 판을 푸는 과정을 보여줍니다.')
open('game.html','w').write(s)
