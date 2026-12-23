# Spotify <-> vinilo sin cortar la música.
import subprocess,time
from playwright.sync_api import sync_playwright
s=subprocess.Popen(['python3','-m','http.server','8190','-d','web'],stdout=-3,stderr=-3);time.sleep(1)
M=open('pruebas/tableta.py').read().split("MOCK='''")[1].split("'''")[0]+"""localStorage.setItem('casa1',JSON.stringify({ip:'192.168.0.7'}));window.SMART=false;const W0=Nat.wiim;Nat.wiim=(id,ip,c)=>{
 if(c.includes('switchmode:wifi')){st.mode='0';st.status='stop'} if(c.includes('line-in')){st.status='play'} if(c=='setPlayerCmd:pause')st.status='pause'; if(c=='setPlayerCmd:onepause'&&st.mode=='31')st.status=st.status=='play'?'pause':'play'; if(c=='setPlayerCmd:play'&&SMART){st.mode='31';st.status='play'} if(c.startsWith('MCU')){st.mode='31';st.status='play'} W0(id,ip,c)};"""
def ok(n,c): print(('bien ' if c else 'MAL  ')+n); assert c,n
try:
  with sync_playwright() as p:
    g=p.chromium.launch().new_page(viewport={'width':1280,'height':800}); g.set_default_timeout(7000); E=[]; g.on('pageerror',lambda e:E.append(str(e))); g.add_init_script(M); g.goto('http://localhost:8190/'); w=g.wait_for_timeout; L=lambda:g.evaluate('LOG.filter(x=>/^set|^MCU/.test(x))'); w(500); g.click('#n-musica'); w(500)
    g.click('[data-m=wifi]'); w(600); ok('Spotify sonando no se toca',L()==[] and g.evaluate("st.status")=='play')
    g.click('#play'); w(700); g.click('#play'); w(1300); ok('pausa y sigue',g.evaluate("st.status")=='play' and L()==['setPlayerCmd:onepause']*2)
    g.click('[data-m=line-in]'); w(1500); g.evaluate('SMART=true;LOG.length=0'); g.click('[data-m=wifi]'); w(10500); ok('de vinilo a Spotify, retoma solo',g.evaluate("st.status+st.mode")=='play31')
    g.click('[data-m=line-in]'); w(1500); g.evaluate('SMART=false'); g.click('[data-m=wifi]'); w(13000); ok('si no puede, ofrece favoritos','Radio Café' in g.inner_text('#hoja')); g.screenshot(path='/tmp/sp.png'); g.click('#hoja [data-p]'); w(400); ok('favorito suena',g.evaluate("st.status+st.mode")=='play31'); ok('sin errores '+str(E),not E)
finally: s.kill()
