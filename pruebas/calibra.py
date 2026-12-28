# Calibrar los parlantes: el asistente pone la música, mueve el WiiM, cuenta los toques de los Kanto y guarda el volumen de siempre.
import subprocess,time
from playwright.sync_api import sync_playwright
s=subprocess.Popen(['python3','-m','http.server','8360','-d','web'],stdout=-3,stderr=-3);time.sleep(1)
M=open('pruebas/tableta.py').read().split("MOCK='''")[1].split("'''")[0]+"""localStorage.getItem('casa1')||localStorage.setItem('casa1',JSON.stringify({ip:'192.168.0.7'}));st.vol='44';const W9=Nat.wiim;Nat.wiim=(id,ip,c)=>{let m;if(c.startsWith('setPlayerCmd:play:http')){st.mode='10';st.status='play'}if(c=='setPlayerCmd:stop')st.status='stop';if(c=='setPlayerCmd:pause')st.status='pause';if(m=c.match(/^setPlayerCmd:vol:(\\d+)$/))st.vol=m[1];W9(id,ip,c)};"""
def ok(n,c): print(('bien ' if c else 'MAL  ')+n,flush=True); assert c,n
try:
  with sync_playwright() as p:
    g=p.chromium.launch().new_page(viewport={'width':1138,'height':712}); g.set_default_timeout(6000); E=[]; g.on('pageerror',lambda e:E.append(str(e))); g.add_init_script(M); g.goto('http://localhost:8360/'); w=g.wait_for_timeout; ev=g.evaluate; w(3500)
    T=lambda:g.inner_text('#hoja'); V=lambda:int(ev('+st.vol')); K=lambda:ev('JSON.parse(localStorage.casa1).kan'); foto=lambda n:g.screenshot(path=f'/tmp/k{n}.png')
    g.click('#n-set'); g.click('#s-vo'); ok('dice en cuánto está el WiiM','Ahora en 44' in T() and 'sin fijar' in T()); foto(0)
    g.click('#vk-c'); w(1800); ok('pausa la música y suena bajito',V()==10 and ev("LOG.some(x=>x.endsWith('calibra.wav'))") and ev("LOG.includes('setPlayerCmd:pause')") and 'máximo' in T()); ok('sin la barra encima',g.locator('#rep').is_hidden()); ok('la pantalla no cree que hay música',not ev("document.body.classList.contains('suena')")); foto(1)
    g.click('#no'); w(1200); ok('si sale a medias, para y deja el WiiM bajo',V()==20 and ev('st.status')=='stop' and K() is None)
    g.click('#n-set'); g.click('#s-vo'); g.click('#vk-c'); w(1500); g.click('#si'); ok('bajar 15','15' in T()); foto(2); g.click('#si'); w(4000); a=V(); ok('sube poco a poco: %d'%a,22<=a<=34); g.click('#mf'); w(500); ok('muy fuerte: baja ya y pide 5 toques',V()==30 and 'Bajá los Kanto 5' in T()); g.click('#si')
    w(25000); ok('llega a 80 y pregunta',V()==80 and g.inner_text('#kn-v')=='80' and 'lo más fuerte' in T()); foto(3); g.click('#lf'); w(300); ok('le falta: subir 2',V()==30 and 'Subí los Kanto 2' in T()); g.click('#si'); w(25000); ok('sigue sonando pasado medio minuto',ev("LOG.filter(x=>x.endsWith('calibra.wav')).length")>=3 and ev('st.status')=='play')
    g.click('#si'); w(400); ok('volumen de siempre',V()==50); [g.click('#ma') for _ in range(4)]; w(300); foto(4); ok('suena el que elige',V()==58 and g.inner_text('#kn-v')=='58'); g.click('#si'); w(1200); k=K(); ok('guardado %s'%k,k['n']==18 and k['v']==58 and V()==58 and ev('st.status')=='stop'); foto(5); g.click('#no'); w(600); ok('vuelve la barra de música o el cuadro',V()==58)
    ev("st.vol='30'"); w(4000); g.click('#n-set'); g.click('#s-vo'); ok('recuerda','menos 18' in T() and '58' in T()); foto(6); g.click('#vk-v'); w(300); ok('volver al mío',V()==58); g.click('#vk-m'); w(1500); g.click('#si'); ok('alguien los movió: mismos toques','18' in T() and 'Paso 2 de 2' in T()); g.click('#si'); w(1000); ok('restablecido',K()['n']==18 and V()==58 and ev('st.status')=='stop'); g.click('#no')
    ev("st.mode='40';st.status='play'"); g.click('#n-set'); g.click('#s-vo'); g.click('#vk-c'); w(900); ok('en vinilo no',V()==58 and 'vinilo' in g.inner_text('#toast')); ok('sin errores '+str(E),not E)
finally: s.kill()
