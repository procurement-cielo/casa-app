# Transiciones: barrido al pausar/sonar y esfera que viaja entre pantallas. Guarda cuadros en /tmp/vj-*.png
import subprocess,time
from playwright.sync_api import sync_playwright
s=subprocess.Popen(['python3','-m','http.server','8220','-d','web'],stdout=-3,stderr=-3);time.sleep(1)
M=open('pruebas/tableta.py').read().split("MOCK='''")[1].split("'''")[0]+"""localStorage.setItem('casa1',JSON.stringify({ip:'192.168.0.7'}));window.CON=true;const W0=Nat.wiim;Nat.wiim=(id,ip,c)=>{if(c=='setPlayerCmd:onepause')st.status=st.status=='play'?'pause':'play';W0(id,ip,c)};"""
def ok(n,c): print(('bien ' if c else 'MAL  ')+n); assert c,n
try:
  with sync_playwright() as p:
    b=p.chromium.launch()
    for viejo in (False,True):
      g=b.new_page(viewport={'width':1280,'height':800}); E=[]; g.on('pageerror',lambda e:E.append(str(e))); g.on('console',lambda m:m.type=='error' and 'ERR_' not in m.text and '404' not in m.text and E.append(m.text)); g.add_init_script(M+('document.startViewTransition=undefined;' if viejo else '')); g.goto('http://localhost:8220/'); w=g.wait_for_timeout; ev=g.evaluate; w(2500)
      cl=lambda:ev("document.body.className"); foto=lambda n:None if viejo else g.screenshot(path=f'/tmp/vj-{n}.png')
      ok('suena',"suena" in cl()); g.click('#p-play'); g.wait_for_function("document.body.classList.contains('giro')",timeout=4000); w(450); foto('pausa1'); w(150); foto('pausa2'); w(1700); ok('queda el reloj, sin restos',[x for x in cl().split() if x not in('encu','haym','barv')]==['reposo'] and not g.locator('#cov1').is_visible() and ev("document.getElementById('mus').style.cssText")==''); foto('pausa3')
      ev("st.status='play'"); g.wait_for_function("document.body.classList.contains('giro')",timeout=8000); w(600); foto('suena1'); w(1900); ok('vuelve la música',[x for x in cl().split() if x not in('encu','haym','barv')]==['suena'] and g.locator('#cov1').is_visible())
      for a in ('musica','cuadro','cafe','musica','vinos','cuadro','cocina','cafe','cuadro'):
        g.click('#n-'+a); w(230); foto('a-'+a); w(900); ok('llega a '+a,g.locator('#'+a).is_visible() and g.locator('.scr.on').count()==1)
      for a in ('cafe','cuadro','vinos','musica','cocina','cuadro'): g.click('#n-'+a); w(40)
      w(1500); ok('toques rápidos: queda en la última',g.locator('#cuadro').is_visible() and g.locator('.scr.on').count()==1 and ev("document.querySelectorAll('[data-vt]').length")==0); ok('sin errores '+str(E),not E); g.close()
finally: s.kill()
