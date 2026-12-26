# Play, pausa y siguiente siempre a mano: suene o no, en cada pantalla, con hojas abiertas y con el café saliendo.
import subprocess,time
from playwright.sync_api import sync_playwright
s=subprocess.Popen(['python3','-m','http.server','8340','-d','web'],stdout=-3,stderr=-3);time.sleep(1)
def ok(n,c): print(('bien ' if c else 'MAL  ')+n,flush=True); assert c,n
try:
  with sync_playwright() as p:
    g=p.chromium.launch().new_page(viewport={'width':1138,'height':712}); g.set_default_timeout(5000); E=[]; g.on('pageerror',lambda e:E.append(str(e))); g.goto('http://localhost:8340/'); w=g.wait_for_timeout; w(1500)
    g.add_style_tag(content='#esc{display:none!important}.demo #app{padding-top:0!important}.demo #ov,.demo #visitas{top:0!important}')
    enc=lambda q:g.evaluate("q=>{const e=document.querySelector(q),r=e.getBoundingClientRect(),z=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return !!r.width&&(z===e||e.contains(z))}",q)
    son=lambda:'M6' in g.get_attribute('#rb-y .pp','d')
    g.evaluate("document.querySelectorAll('#esc button').forEach(b=>{if(b.textContent.trim()==='Café y Spotify')b.click()})"); w(1800)
    ok('cuadro con café y música',enc('#p-play') and son()); g.screenshot(path='/tmp/c0.png'); g.click('#p-play'); w(2200); ok('en pausa sigue el play',enc('#p-play') and enc('#p-next') and not son() and 'En pausa' in g.inner_text('#pa-q')); g.screenshot(path='/tmp/c1.png'); g.click('#p-play'); w(1500); ok('y vuelve a sonar',son())
    for x in('cafe','vinos','cocina','casa'):
      g.click('#n-'+x); w(1300); ok('barra en '+x,enc('#rb-y') and enc('#rb-n')); g.click('#rb-y'); w(250); a=son(); g.click('#rb-y'); w(250); ok('pausa y play en '+x,not a and son()); g.screenshot(path=f'/tmp/c-{x}.png')
      f=g.evaluate("()=>{const m=document.querySelector('.scr.on').getBoundingClientRect(),b=document.getElementById('rep').getBoundingClientRect();return m.bottom<=b.top+1}"); ok('no tapa nada',f)
    g.click('#n-musica'); w(1300); ok('en Música, sus propios controles',enc('#play') and g.locator('#rep').is_hidden())
    g.click('#n-set'); w(400); ok('con una hoja abierta',enc('#rb-y')); g.click('#rb-y'); w(200); ok('la hoja sigue abierta',g.locator('#ov').is_visible() and not son()); g.screenshot(path='/tmp/c2.png'); g.keyboard.press('Escape')
    g.evaluate("document.body.classList.add('shb')"); w(150); ok('con las velas, Música queda libre',g.locator('#rep').is_hidden() or g.locator('#ov').is_visible())
    ok('sin errores '+str(E),not E)
finally: s.kill()
