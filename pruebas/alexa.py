# Avisos por Alexa: enlaces válidos, café, temporizador, velas y atardecer una sola vez, y que los enlaces no salgan en la copia.
import subprocess,time
from playwright.sync_api import sync_playwright
s=subprocess.Popen(['python3','-m','http.server','8390','-d','web'],stdout=-3,stderr=-3);time.sleep(1)
M=open('pruebas/tableta.py').read().split("MOCK='''")[1].split("'''")[0]+"""window.AVI=[];const FF=window.fetch;window.fetch=async(u,o)=>{u=String(u);if(/virtualsmarthome|voicemonkey/.test(u)){AVI.push(new URL(u).searchParams.get('t'));return new Response('')}return FF(u,o)};
if(window.name!='x'){window.name='x'}const D0=Date;window.SAL=+(sessionStorage.SAL||0);window.Date=class extends D0{constructor(...a){a.length?super(...a):super(D0.now()+SAL)}static now(){return D0.now()+SAL}};"""
def ok(n,c): print(('bien ' if c else 'MAL  ')+n,flush=True); assert c,n
try:
  with sync_playwright() as p:
    g=p.chromium.launch().new_context(viewport={'width':1138,'height':712},timezone_id='America/Costa_Rica').new_page(); g.set_default_timeout(6000); E=[]; g.on('pageerror',lambda e:E.append(str(e))); g.add_init_script(M); g.goto('http://localhost:8390/'); w=g.wait_for_timeout; ev=g.evaluate; w(2500)
    U='https://www.virtualsmarthome.xyz/url_routine_trigger/activate.php?t='
    ev("document.getElementById('n-set').click()"); g.click('#s-al'); g.fill('#al-cafe','https://malo.com/x'); g.click('#si'); w(200); ok('rechaza enlaces de otro lado','no sirve' in g.inner_text('#toast') and not ev('localStorage.casa1al'))
    for k in('cafe','tem','velas','sol'): g.fill('#al-'+k,U+k)
    g.screenshot(path='/tmp/al.png'); g.click('[data-al=cafe]'); w(400); ok('probar',ev('AVI')==['cafe']); g.click('#si'); w(300)
    ok('no van con lo demás ni en la copia','virtualsmart' not in ev('localStorage.casa1') and 'virtualsmart' in ev('localStorage.casa1al'))
    ev("()=>{const c=JSON.parse(localStorage.casa1);c.brew={t:Date.now()-300000,k:'4classic',oz:18,g:34,name:'x',bag:c.bags[0].id};c.timers=[{id:'t1',n:'Pasta',fin:Date.now()+3000}];localStorage.casa1=JSON.stringify(c)}"); g.reload(); w(5500); ok('temporizador %s'%ev('AVI'),ev('AVI').count('tem')==1); g.evaluate("document.getElementById('t0').click()"); w(400)
    ev("document.getElementById('b-fin').click()"); w(800); ok('café listo %s'%ev('AVI'),ev('AVI').count('cafe')==1)
    # viernes 1 de enero de 2027, San José: el sol se pone cerca de las 5:26 p. m.
    def ir(h): ev("h=>{sessionStorage.SAL=+new D0(h)-D0.now()}".replace('D0','(Object.getPrototypeOf(Date))'),h); g.reload(); w(23000); return ev('AVI')
    a=ir('2027-01-01T16:50:00-06:00'); print('  ',a,ev('String(new Date())'),ev('JSON.parse(localStorage.casa1).timers')); ok('antes de la hora, nada',a==[]); ok('velas',ir('2027-01-01T17:12:00-06:00')==['velas']); ok('solo una vez',ir('2027-01-01T17:14:00-06:00')==[]); ok('atardecer',ir('2027-01-01T17:30:00-06:00')==['sol']); ok('tarde no avisa; sábado sin velas',ir('2027-01-02T17:12:00-06:00')==[]); ok('sin errores '+str(E),not E)
finally: s.kill()
