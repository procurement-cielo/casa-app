# Galería de notitas: se dibujan solas, rotan, ceden a la música; y dibujar en la tablet guarda los trazos.
import subprocess,time,json,math
from playwright.sync_api import sync_playwright
s=subprocess.Popen(['python3','-m','http.server','8270','-d','web'],stdout=-3,stderr=-3);time.sleep(1)
cor=[];t=0
for k in range(60):
  a=k/59*2*math.pi; cor+=[round(360+13*16*math.sin(a)**3),round(185-11*(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))),t]; t+=40
PNG='data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=='
M=open('pruebas/tableta.py').read().split("MOCK='''")[1].split("'''")[0]+"localStorage.getItem('casa1')||localStorage.setItem('casa1',JSON.stringify({ip:'192.168.0.7'}));localStorage.getItem('casa1n')||localStorage.setItem('casa1n',JSON.stringify([{id:'a',t:Date.now()-6e5,de:'Ana',img:'%s',tr:[%s]},{id:'b',t:Date.now()-9e5,de:'Luis',txt:'Te dejé <b>café</b> hecho. ¡Buen día!'},{id:'v',t:Date.now()-1e6,de:'Luis',img:'%s'}]));st.status='pause';"%(PNG,json.dumps(cor),PNG)
def ok(n,c): print(('bien ' if c else 'MAL  ')+n,flush=True); assert c,n
try:
  with sync_playwright() as p:
    g=p.chromium.launch().new_page(viewport={'width':1138,'height':712}); g.set_default_timeout(6000); E=[]; g.on('pageerror',lambda e:E.append(str(e))); g.add_init_script(M+"window.RA=requestAnimationFrame.bind(window);window.AV=0;window.requestAnimationFrame=f=>RA(t=>f(t+AV));"); g.goto('http://localhost:8270/'); w=g.wait_for_timeout; ev=g.evaluate; cl=lambda:ev('document.body.className')
    tinta=lambda:ev("(()=>{const c=document.getElementById('gcv'),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let i=3;i<d.length;i+=4)if(d[i]>40)n++;return n})()")
    w(1200); a=tinta(); g.screenshot(path='/tmp/g1.png'); w(1700); b=tinta(); ok('se va formando (%d, %d)'%(a,b),'gal' in cl().split() and 0<a<b); w(1500); g.screenshot(path='/tmp/g2.png'); ok('la hora se ve',g.locator('#reloj').is_visible() and 'Ana' in g.inner_text('#gde'))
    ev('AV+=40000'); w(1000); c=tinta(); ok('se desforma',c<b); w(1500); ok('sigue la otra, sin HTML ajeno','Te dejé <b>café</b> hecho' in ' '.join(g.inner_text('#gtx').split()) and 'Luis' in g.inner_text('#gde')); w(3000); g.screenshot(path='/tmp/g3.png')
    ev('AV+=44000'); w(2500); ok('dibujo viejo sin trazos',g.inner_text('#gtx')=='' and 'gal' in cl().split()); ev('AV+=44000'); w(2500); ok('al final, el reloj','gal' not in cl().split()); g.screenshot(path='/tmp/g4.png'); ev('AV+=41000'); w(1500); ok('y vuelve a empezar','gal' in cl().split() and 'Ana' in g.inner_text('#gde'))
    ev("st.status='play'"); w(7500); ok('con música, la música','suena' in cl().split() and 'gal' not in cl().split()); ev("st.status='pause'"); w(8000); ok('al pausar, vuelven','gal' in cl().split())
    g.mouse.move(600,650); g.mouse.click(1080,690); w(300); g.click('#p-dib'); w(600); q=g.locator('#lienzo').bounding_box(); g.mouse.move(q['x']+60,q['y']+60); g.mouse.down(); [g.mouse.move(q['x']+60+k*8,q['y']+60+20*math.sin(k/3)) for k in range(40)]; g.mouse.up(); g.locator('#hoja [data-w]').first.click(); w(900); N=json.loads(ev('localStorage.casa1n')); ok('dibujo de la tablet con trazos',len(N)==4 and len(N[0]['tr'])==1 and len(N[0]['tr'][0])>40 and max(N[0]['tr'][0][::3])<=720); w(1500); ok('se muestra de una vez','gal' in cl().split() and tinta()>0); ok('sin errores '+str(E),not E)
finally: s.kill()
