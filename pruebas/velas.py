# Velas de Shabat: hora de entrada y salida, encendido de una hora, fin, café encima y apagarlas en Ajustes.
import subprocess,time
from playwright.sync_api import sync_playwright
s=subprocess.Popen(['python3','-m','http.server','8301','-d','web'],stdout=-3,stderr=-3);time.sleep(1)
M=open('pruebas/tableta.py').read().split("MOCK='''")[1].split("'''")[0]
def ok(n,c): print(('bien ' if c else 'MAL  ')+n,flush=True); assert c,n
RJ="const R0=Date,B0=R0.now();window.PON=t=>{window.OF=+new R0(t)-R0.now()};PON('%s');Date=class extends R0{constructor(...a){a.length?super(...a):super(R0.now()+OF)}static now(){return R0.now()+OF}};"
try:
  with sync_playwright() as p:
    b=p.chromium.launch(); E=[]; g=b.new_context(viewport={'width':1138,'height':712},timezone_id='America/Costa_Rica').new_page(); g.set_default_timeout(6000); g.on('pageerror',lambda e:E.append(str(e)))
    g.add_init_script(RJ%'2026-12-25T17:03:50'+M+"localStorage.getItem('casa1')||localStorage.setItem('casa1',JSON.stringify({ip:'192.168.0.7',oreja:false,ritmo:false}));st.status='pause';"); g.goto('http://localhost:8301/'); w=g.wait_for_timeout; ev=g.evaluate; w(1500)
    on=lambda:ev("document.body.classList.contains('shb')"); br=lambda:ev("(()=>{const c=document.getElementById('shc'),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let i=0;i<d.length;i+=16)if(d[i]>200&&d[i+1]>120)n++;return n})()")
    F=lambda:g.inner_text('#shf').split('\n') if g.locator('#shf').is_visible() else None
    ev("PON('2026-12-24T12:00:00')"); w(1500); ok('jueves, sin cuenta',F() is None); ev("PON('2026-12-25T09:00:00')"); w(1500); ok('más de 8 horas antes, tampoco',F() is None); ev("PON('2026-12-25T09:10:00')"); w(1500); x=F(); ok('8 horas antes empieza %s'%x,x[1].startswith('7:5') and '17:04' in x[2]); g.screenshot(path='/tmp/f0.png'); w(1100); ok('va bajando',F()[1]<x[1])
    ev("PON('2026-12-25T16:40:00')"); ev("st.status='play'"); w(6500); ok('se ve con música',F()[1].startswith('0:2')); g.screenshot(path='/tmp/f1.png'); ev("st.status='pause'"); w(5500); ev("PON('2026-12-25T17:03:50')"); w(1300); print(F())
    ok('antes de la hora, nada',not on()); A=[]
    for _ in range(60):
      if on(): break
      w(1000)
    ok('llega a cero y prenden las velas',on() and F() is None)
    for i,t in enumerate(['17:06:30','17:15:00','17:34:00','17:50:00','18:06:00','21:30:00']): ev(f"PON('2026-12-25T{t}')"); w(2600); ok('encendidas a las '+t,on()); A.append(br()); g.screenshot(path=f'/tmp/q{i}.png')
    ok('van aumentando toda la hora %s'%A,all(y>x for x,y in zip(A[:3],A[1:4])) and abs(A[5]-A[4])<A[4]*.12); ms=ev("(()=>{let n=0;return new Promise(r=>{const a=performance.now();const f=()=>{n++;performance.now()-a<2000?requestAnimationFrame(f):r(2000/n)};f()})})()"); ok('no traba: %.0f ms por cuadro'%ms,ms<60)
    ev("st.status='play'"); w(5500); T=g.inner_text('#sh-m'); ok('la canción, chiquita: '+T,len(T)>4 and g.locator('#aro').is_hidden()); g.screenshot(path='/tmp/q6.png'); g.click('#sh-m'); w(1200); ok('lleva a Música',g.locator('#musica').is_visible()); g.click('#n-cuadro'); ev("st.status='pause'"); w(5000)
    ev("PON('2026-12-26T12:00:00')"); g.reload(); ev("PON('2026-12-26T16:10:00')"); w(2500); ok('sigue el sábado, aun si la app se reinicia',on() and br()>A[3]*.8); g.screenshot(path='/tmp/q7.png')
    ev("PON('2026-12-26T17:58:00')"); w(2500); ok('al terminar se despide',on() and 'Shavúa tov' in g.inner_text('#sht')); g.screenshot(path='/tmp/q8.png'); ev("PON('2026-12-26T18:00:30')"); w(2500); ok('y vuelve el reloj',not on() and g.locator('#aro').is_visible())
    ev("PON('2027-01-01T18:00:00')"); w(2500); ok('cada viernes',on()); g.mouse.click(600,30); g.click('#n-set'); g.click('#s-ve'); w(300); g.click('#no'); w(1300); ok('se pueden quitar',not on()); ev("PON('2027-01-06T10:00:00')"); w(1500); g.mouse.click(600,30); g.click('#n-set'); g.click('#s-vp'); w(3000); ok('se pueden ver cualquier día',on()); ev("OF+=61000"); w(2500); ok('y se quitan solas al minuto',not on()); ok('sin errores '+str(E),not E)
finally: s.kill()
