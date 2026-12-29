# La casa: centro de configuración, atajos a las apps, guía y enlaces.
import subprocess,time
from playwright.sync_api import sync_playwright
s=subprocess.Popen(['python3','-m','http.server','8397','-d','web'],stdout=-3,stderr=-3);time.sleep(1)
M=open('pruebas/tableta.py').read().split("MOCK='''")[1].split("'''")[0]
X="""window.CASA={nombres:'Rita y Saúl'};window.AB=[];Object.assign(Nat,{oye(){return true},puertaEs(){return 'listo'},puertaLee(){return '[]'},puertaPide(){},puertaApp(){AB.push('viejo');return true},appAbre(k){AB.push(k);return k!='wiim'}});if(location.search=='?v9')delete Nat.appAbre;
localStorage.casa1=JSON.stringify({ip:'192.168.0.7',alm:{v:1,t:Date.now()-6e5,L:['Ventana cocina']}});localStorage.casa1p=JSON.stringify([{t:Date.now(),x:'Ventana cocina abierta',k:'abierto',a:1,q:''},{t:Date.now()-9e5,x:'Rita unlocked',k:'abre',q:'Rita'}]);localStorage.casa1al=JSON.stringify({cafe:'https://www.virtualsmarthome.xyz/x?t=1'});"""
def ok(n,c): print(('bien ' if c else 'MAL  ')+n,flush=True); assert c,n
try:
  with sync_playwright() as p:
    g=p.chromium.launch().new_page(viewport={'width':1138,'height':712}); g.set_default_timeout(6000); E=[]; g.on('pageerror',lambda e:E.append(str(e))); g.add_init_script(M+X); g.goto('http://localhost:8397/'); w=g.wait_for_timeout; ev=g.evaluate; w(3000); T=lambda k:g.inner_text(f'[data-h={k}]')
    g.click('#n-casa'); w(1000); ok('abre en notitas',g.locator('#c-esc').is_visible() and not g.locator('#chub').is_visible()); g.click('#c-th'); w(300); g.screenshot(path='/tmp/ce1.png'); ok('estados','Rita' in T('llavin') and 'Puesta' in T('alarma') and '1 de 10' in T('alexa')); ok('sin desbordar',ev("(()=>{const h=document.getElementById('chub');return h.scrollWidth<=h.clientWidth})()"))
    g.click('[data-h=abrir]'); ok('abrir la puerta lleva a EZVIZ',ev('AB')==['ezviz']); g.click('[data-h=appwiim]'); w(200); ok('avisa si no está','no está instalada' in g.inner_text('#toast'))
    g.click('[data-h=alarma]'); t=g.inner_text('#hoja'); ok('alarma','Ventana cocina' in t and 'Rita' not in t); g.screenshot(path='/tmp/ce2.png'); g.click('#si'); ok('abre Tapo',ev('AB')[-1]=='tapo'); g.click('#no')
    g.click('[data-h=guia]'); t=g.inner_text('#hoja'); ok('guía','Casa abre R' in t and 'Hola, Saúl' in t and t.count('Falta el enlace')==9); g.screenshot(path='/tmp/ce3.png'); g.click('#no')
    ev("celHace({q:'enlace',k:'p-S',u:'https://www.virtualsmarthome.xyz/x?t=s'});celHace({q:'enlace',k:'tem',u:'https://malo.com/x'});celHace({q:'enlace',k:'__proto__',u:'https://www.virtualsmarthome.xyz/z'});0"); ok('enlaces desde el celular',ev('JSON.parse(localStorage.casa1al)')=={'cafe':'https://www.virtualsmarthome.xyz/x?t=1','p-1':'https://www.virtualsmarthome.xyz/x?t=s'} and '2 de 10' in T('alexa'))
    for k in ['llavin','alexa','modos','volumen','despiertos','celular','clima','revisa','ajustes']:
      g.click(f'[data-h={k}]'); w(300); assert g.locator('#hoja h2').first.is_visible(),k; ev("document.getElementById('ov').classList.remove('on')"); w(100)
    ok('todo abre',True); g.click('[data-h=velas]'); ok('velas','Apagadas' in T('velas')); g.click('[data-h=velas]')
    g.goto('http://localhost:8397/?v9'); w(2500); g.click('#n-casa'); w(900); g.click('#c-th'); g.click('[data-h=abrir]'); ok('con la 9 también abre EZVIZ',ev('AB')==['viejo']); g.click('[data-h=appalexa]'); w(200); ok('Alexa pide la 10','versión 10' in g.inner_text('#toast')); ok('sin errores '+str(E),not E)
finally: s.kill()
