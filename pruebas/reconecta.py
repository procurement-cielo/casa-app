# El WiiM cambia de dirección: Casa lo encuentra sola.
import subprocess
import time
from playwright.sync_api import sync_playwright
s=subprocess.Popen(['python3','-m','http.server','8210','-d','web'],stdout=-3,stderr=-3);time.sleep(1)
M=open('pruebas/tableta.py').read().split("MOCK='''")[1].split("'''")[0]+"""localStorage.setItem('casa1',JSON.stringify({ip:'192.168.0.7'}));window.VA='192.168.0.7';window.SC=0;const W0=Nat.wiim;Nat.wiim=(id,ip,c)=>ip==VA?W0(id,ip,c):setTimeout(()=>natCb(id,false,'Se tardó'),20);Nat.scan=id=>{SC++;setTimeout(()=>VA?natCb(id,true,VA):natCb(id,false,'nada'),50)};"""
def ok(n,c): print(('bien ' if c else 'MAL  ')+n); assert c,n
try:
  with sync_playwright() as p:
    g=p.chromium.launch().new_page(viewport={'width':1280,'height':800}); E=[]; g.on('pageerror',lambda e:E.append(str(e))); g.add_init_script(M); g.goto('http://localhost:8210/'); w=g.wait_for_timeout; ev=g.evaluate; w(500); g.click('#n-musica'); w(2500); ok('conectado',g.locator('#mavi').is_hidden() and ev('SC')==0)
    ev("VA='192.168.0.55'"); w(11000); ok('lo encuentra en la nueva dirección',ev("JSON.parse(localStorage.casa1).ip")=='192.168.0.55' and g.locator('#mavi').is_hidden()); ok('una sola búsqueda',ev('SC')==1)
    ev("VA=''"); w(26000); ok('apagado: avisa y espacia la búsqueda %d'%ev('SC'),not ev("document.getElementById('mavi').hidden") and ev('SC')<=2); g.screenshot(path='/tmp/rec.png'); ok('sin errores '+str(E),not E)
finally: s.kill()
