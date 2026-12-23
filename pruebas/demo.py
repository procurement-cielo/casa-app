import subprocess,time
from playwright.sync_api import sync_playwright
s=subprocess.Popen(['python3','-m','http.server','8123','-d','web'],stderr=subprocess.DEVNULL)
time.sleep(1)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(viewport={'width':1280,'height':860}); g.on('pageerror',lambda e:print('ERR',e)); g.on('console',lambda m:m.type=='error' and print(m.text))
    g.goto('http://localhost:8123/')
    for i in range(20):
      g.locator('#esc button').nth(i).click(); g.wait_for_timeout(4200 if i in(6,13,14) else 500); g.screenshot(path=f'/tmp/s{i}.png',clip={'x':0,'y':60,'width':1280,'height':800})
    g.locator('#esc button').nth(7).click(); g.wait_for_timeout(900); d=g.locator('#d-size').bounding_box(); cx=d['x']+d['width']/2;cy=d['y']+d['height']/2
    g.mouse.move(cx,cy-100);g.mouse.down();g.mouse.move(cx+70,cy-70,steps=5);g.mouse.up(); print(g.inner_text('#gr'),g.inner_text('#sub'),g.inner_text('#aviso'))
    g.click('#n-cafe'); g.click('#empezar'); g.click('#ma'); g.click('#si'); g.screenshot(path='/tmp/h.png'); g.click('#si'); print(g.inner_text('#cafi')); g.click('#b-fin'); g.click('#li-c'); g.click('#gu-m'); g.click('[data-e=amargo][data-v="1"]'); g.click('#si'); print(g.inner_text('#toast'))
    g.click('#n-set'); g.click('#no'); g.click('#n-cafe'); g.click('#bolsa'); g.click('#fo'); g.wait_for_timeout(300); print(g.inner_text('#cm')); g.click('#no')
    m=b.new_page(viewport={'width':390,'height':760}); m.goto('http://localhost:8123/')
    for i in (4,15,16): m.locator('#esc button').nth(i).click(); m.wait_for_timeout(400); m.screenshot(path=f'/tmp/m{i}.png')
finally: s.kill()
