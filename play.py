"""Run a real-time keyboard demo against the local game and verify the spectator screen."""
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parent
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/'
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome')
    size=dict(width=1280,height=720)
    context=browser.new_context(viewport=size,record_video_dir=str(root/'takes'),record_video_size=size)
    errors=[]
    board=context.new_page()
    board.goto(url+'?board=1')
    p=context.new_page()
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.goto(url)
    p.wait_for_timeout(3200)
    p.click('#duel')
    missed=False
    for i in range(12):
        p.wait_for_function("i=>round===i && state==='cue'",arg=i,timeout=6000)
        go=p.locator('#signal').get_attribute('class')=='green'
        if go:
            p.wait_for_timeout(225+30*(i%5))
            p.keyboard.press('f' if i%3 else 'j')
            p.wait_for_timeout(95)
            p.keyboard.press('j' if i%3 else 'f')
            if not (root/'race.png').exists():p.screenshot(path=root/'race.png')
        elif not missed:
            p.wait_for_timeout(320)
            p.keyboard.press('j')
            missed=True
    p.wait_for_selector('#again')
    print(p.inner_text('#out') if p.locator('#out').count() else p.inner_text('.pads'),flush=True)
    assert p.evaluate("players.every(x=>x.times.length===9)&&players[0].holds===3&&players[1].faults===1")
    p.screenshot(path=root/'finish.png')
    board.wait_for_selector('.rank')
    assert board.locator('.rank').count()==2
    board.screenshot(path=root/'standings.png')
    p.wait_for_selector('#duel',timeout=16000)
    assert p.evaluate("players.every(x=>x.score===0)")
    p.wait_for_timeout(1800)
    p.click('#solo')
    p.wait_for_function("state==='wait'")
    p.click('#p0')
    p.keyboard.press('f')
    assert p.evaluate("players[0].score===-250&&players[0].faults===1")
    p.keyboard.press('Escape')
    assert not errors,errors
    print('arena',p.video.path(),'board',board.video.path(),flush=True)
    context.close()
    mobile=browser.new_page(viewport={'width':360,'height':740},has_touch=True)
    mobile.goto(url)
    assert mobile.evaluate('document.documentElement.scrollWidth<=innerWidth')
    mobile.tap('#duel')
    mobile.wait_for_function("state==='wait'")
    mobile.tap('#p1')
    assert mobile.evaluate('players[1].score===-250')
    browser.close()
    print('desktop, wall and touch passed')
server.shutdown()
