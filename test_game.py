from playwright.sync_api import sync_playwright
import time
with sync_playwright() as p:
    b=p.chromium.launch()
    for w,h in((390,760),(1100,750)):
        pg=b.new_page(viewport={'width':w,'height':h});err=[];pg.on('pageerror',lambda e:err.append(str(e)))
        pg.goto(__import__('pathlib').Path('game.html').resolve().as_uri());pg.click('#go')
        pg.evaluate("()=>{window.bad=0;const oc=clear;clear=p=>{if(p.reduce((a,i)=>a+board[i],0)!==10)bad++;oc(p)}}")
        pg.click('#ai');t=time.time();pg.wait_for_function("ai==='play'",timeout=60000);print('풀이',round(time.time()-t,2),'초')
        pg.wait_for_timeout(4000);pg.screenshot(path=f'a{w}.png')
        pg.wait_for_selector('#over:not([hidden])',timeout=60000);print(pg.inner_text('#card'),'| 규칙위반',pg.evaluate('bad'),'남은사과',pg.evaluate('board.filter(v=>v).length'),err)
        pg.click('#go');print('재시작',pg.evaluate('playing'),pg.inner_text('#score'))
        pg.evaluate("end(false)");pg.screenshot(path=f'e{w}.png')
    b.close()
