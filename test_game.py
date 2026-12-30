# python test_game.py [주소]  주소가 없으면 로컬 game.html
from playwright.sync_api import sync_playwright
import time,sys,pathlib
URL=sys.argv[1] if len(sys.argv)>1 else pathlib.Path('game.html').resolve().as_uri()
with sync_playwright() as p:
    b=p.chromium.launch()
    for w,h in((390,760),(1100,750)):
        pg=b.new_page(viewport={'width':w,'height':h});err=[];pg.on('pageerror',lambda e:err.append(str(e)))
        pg.goto(URL);pg.evaluate("()=>{window.bad=0;const oc=clear;clear=p=>{if(p.reduce((a,i)=>a+board[i],0)!==10)bad++;oc(p)}}")
        for size,n in(('10x17',170),('15x25',375)):
            pg.select_option('#size',size);assert pg.evaluate('board.length')==n and pg.is_visible('#over') and not pg.evaluate('playing')
            assert pg.evaluate('(cols<rows)===(innerHeight>innerWidth)') and pg.evaluate('document.documentElement.scrollWidth<=innerWidth')
            pg.click('#go')
            # 합이 10인 사각형 하나를 실제 드래그로 지운다
            m=pg.evaluate("""()=>{for(let i=0;i<board.length;i++)for(const s of[1,cols]){let t=0;for(let j=i,k=0;k<9&&j<board.length&&(s>1||(j/cols|0)===(i/cols|0));j+=s,k++){t+=board[j];if(t===10){
              const r=cv.getBoundingClientRect(),q=r.width/cv.width,f=(z)=>[r.left+(12+(z%cols+.5)*S)*q,r.top+(12+((z/cols|0)+.5)*S)*q];return[f(i),f(j),k+1]}}}}""")
            pg.mouse.move(*m[0]);pg.mouse.down();pg.mouse.move(*m[1],steps=4);pg.mouse.up()
            assert pg.evaluate('score')==m[2],('드래그 점수',pg.evaluate('score'),m)
            pg.wait_for_timeout(900);pg.screenshot(path=f'p{w}_{size}.png');pg.evaluate('end(false)')
            assert pg.evaluate("localStorage.getItem(bestKey())")==str(m[2]);pg.screenshot(path=f'e{w}_{size}.png')
            pg.click('#go2');t=time.time();pg.wait_for_function("ai==='play'",timeout=60000);t=time.time()-t
            pg.wait_for_selector('#over:not([hidden])',timeout=90000);s=pg.evaluate('score');assert s==n-pg.evaluate('board.filter(v=>v).length')
            print(w,size,'사과 폭 %.0fpx'%pg.evaluate('S*cv.getBoundingClientRect().width/cv.width'),'드래그',m[2],'풀이 %.2f초'%t,'AI',s,'/',n,'위반',pg.evaluate('bad'),err)
        # 풀이 도중 크기를 바꾸면 취소되고 시작 화면으로 돌아간다. 고른 크기와 최고 점수는 새로 열어도 남는다
        pg.click('#go');pg.click('#ai');pg.wait_for_function("ai==='play'");pg.select_option('#size','10x17');pg.wait_for_timeout(1500)
        assert pg.evaluate("ai===null&&board.length===170&&board.every(v=>v)&&score===0") and pg.inner_text('#title')=='사과게임' and not pg.is_visible('#go2')
        pg.select_option('#size','15x25');bst=pg.inner_text('#best');pg.reload();assert pg.input_value('#size')=='15x25' and pg.evaluate('board.length')==375 and pg.inner_text('#best')==bst!='0'
        assert not err;print(w,'취소·저장 확인')
    b.close()
