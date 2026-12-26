# Entrenar los sonidos: moler, inicio (un pitido), final (tres), falla; y que avión, portón, aspiradora y lluvia no sean el molino.
import subprocess,time
from playwright.sync_api import sync_playwright
s=subprocess.Popen(['python3','-m','http.server','8330','-d','web'],stdout=-3,stderr=-3);time.sleep(1)
src=open('pruebas/cafetera.py').read(); M=open('pruebas/tableta.py').read().split("MOCK='''")[1].split("'''")[0]+src.split('+"""',1)[1].split('"""')[0]+"""
// ruido con filtro, subida y bajada, y motor con armónicos
window.son=({g=.1,d=6,lp=9000,hp=20,sube=.15,f=0,h=8,gm=.05,am=0,ama=0})=>{const t=A.currentTime+.05,n=A.sampleRate*d|0,b=A.createBuffer(1,n,A.sampleRate),x=b.getChannelData(0);for(let i=0;i<n;i++)x[i]=(Math.random()*2-1)*(1-ama*(.5+.5*Math.sin(6.283*am*i/A.sampleRate)));const s=A.createBufferSource();s.buffer=b;const L=A.createBiquadFilter(),H=A.createBiquadFilter(),G=A.createGain();L.type='lowpass';L.frequency.value=lp;H.type='highpass';H.frequency.value=hp;G.gain.setValueAtTime(.0001,t);G.gain.exponentialRampToValueAtTime(1,t+sube);G.gain.setValueAtTime(1,t+Math.max(sube+.01,d-Math.min(sube,d/3)));G.gain.exponentialRampToValueAtTime(.0001,t+d);const gn=A.createGain();gn.gain.value=g;s.connect(L).connect(H).connect(gn).connect(G).connect(SA);s.start(t);if(f)for(let k=1;k<=h;k++){const o=A.createOscillator(),q=A.createGain();o.frequency.value=f*k;q.gain.value=gm/Math.sqrt(k);o.connect(q).connect(G);o.start(t);o.stop(t+d)}};
window.elMol=(d=7,v=1,r=1)=>son({g:.12*v,d,lp:6500,hp:250,sube:.12,f:310*r,h:9,gm:.035*v});
window.RU={avion:()=>son({g:.35,d:14,lp:900,sube:6}),avion2:()=>son({g:.3,d:12,lp:2500,sube:3}),porton:()=>son({g:.05,d:10,lp:2500,hp:80,sube:.4,f:120,h:12,gm:.02,am:7,ama:.8}),aspiradora:()=>son({g:.15,d:9,lp:9000,hp:150,sube:1.4,f:520,h:5,gm:.05}),licuadora:()=>son({g:.1,d:8,lp:8000,hp:300,sube:.12,f:430,h:9,gm:.06}),moto:()=>son({g:.08,d:8,lp:1500,sube:.6,f:95,h:14,gm:.05,am:12,ama:.6}),lluvia:()=>son({g:.09,d:12,lp:12000,hp:900,sube:4}),golpe:()=>son({g:.3,d:.5,lp:3000,sube:.02}),tubo:()=>son({g:.06,d:9,lp:11000,hp:1200,sube:.2})};"""
def ok(n,c): print(('bien ' if c else 'MAL  ')+n,flush=True); assert c,n
try:
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); g=b.new_page(viewport={'width':1138,'height':712}); g.set_default_timeout(8000); E=[]; g.on('pageerror',lambda e:E.append(str(e))); g.add_init_script(M)
    js=open('web/app.js').read(); k=js.index('function oyeMol('); js=js[:k]+'window.PR={mo2,mol,pip,cerca:e=>cercaMol(e,S.mol2),B:()=>B};\n'+js[k:]; g.route('**/app.js*',lambda r:r.fulfill(body=js,content_type='text/javascript')); g.goto('http://localhost:8330/'); w=g.wait_for_timeout; ev=g.evaluate; w(3000); est=lambda k:ev("k=>JSON.parse(localStorage.casa1)[k]",k); T=lambda q='#hoja':g.inner_text(q)
    # sin enseñarle, ningún ruido es el molino
    ev('elMol()'); w(8500); ok('sin enseñarle no abre nada',not g.locator('#ov').is_visible())
    g.click('#n-set'); g.click('#s-so'); w(300); g.screenshot(path='/tmp/e0.png'); ok('las cuatro lecciones',all(x in T() for x in('cómo muelo','inicia la máquina','cuando termina','la falla')))
    # 1. moler
    g.click('#nj-m'); w(2500); ev('RU.avion()'); w(16500); ok('un avión no sirve de lección: '+T('#em-t'),g.locator('#si').is_hidden()); ev('elMol(6)'); w(3500); g.screenshot(path='/tmp/e1.png'); w(5000); ok(T('#em-t'),'6 segundos' in T('#em-t')); g.click('#si'); w(500); ok('guardado',len(est('mol2'))==1)
    g.click('#nj-m'); w(3500); ev('elMol(7,.8,1.02)'); w(9500); g.click('#si'); w(400); ok('dos molidas',len(est('mol2'))==2)
    # 2. inicio: un pitido
    g.click('#nj-i'); w(1500); ev("pips(2700,[[.2,.18],[.2,.18],[.2,0]])"); w(2500); ok('tres no son el inicio: '+T('#nj-t'),'Busco uno solo' in T('#nj-t')); ev("pips(2700,[[.35,0]])"); w(2500); g.click('#si'); w(400); ok('inicio',len(est('nin')['ini'])==1)
    # 3. falla
    g.click('#nj-a'); w(1500); ev("pips(2700,[[.35,0]])"); w(2500); g.click('#si'); ok('la falla no puede sonar igual al inicio','igual' in T('#toast') and not est('nin').get('agua')); ev("pips(2700,[[.12,.12],[.12,.12],[.12,.12],[.12,.12],[.12,0]])"); w(2500); g.click('#si'); w(400); ok('falla',len(est('nin')['agua'])==5)
    # 4. final, mientras se hace un café de verdad
    g.click('#nj-f'); g.click('#si'); w(500); ev("pips(2700,[[.35,0]])"); w(3500); ok('esperando el final, igual arranca el café',est('brew') is not None); print('  brew',est('brew') is not None)
    if est('brew'): ev("()=>{PR.B().t-=300000}")
    ev("pips(2700,[[.2,.18],[.2,.18],[.2,0]])"); w(4000); ok('final aprendido',len((est('nin').get('fin') or []))==3 and est('brew') is None)
    if g.locator('#listo').is_visible(): g.screenshot(path='/tmp/e4.png'); g.click('#li-s') if g.locator('#li-s').is_visible() else None
    w(800)
    # 5. probar lo aprendido, sin empezar cafés
    g.click('#n-set'); g.click('#s-so'); g.click('#nj-p'); w(4000); r=lambda:g.inner_text('#ps-l p >> nth=0')
    ev("pips(2700,[[.35,0]])"); w(2500); ok(r(),'Empieza' in r()); ev("pips(2700,[[.2,.18],[.2,.18],[.2,0]])"); w(3000); ok(r(),'Terminó' in r()); ev("pips(2700,[[.12,.12],[.12,.12],[.12,.12],[.12,.12],[.12,0]])"); w(3000); ok(r(),'falla' in r()); ev("pips(3300,[[.35,0]])"); w(2500); ok(r(),'no es de la Ninja' in r())
    mal=[]
    for i,(d,v,q) in enumerate([(7,1,1),(5,.7,.97),(8,1.3,1.03),(6,.9,1.01)]):
      ev("document.getElementById('ps-l').innerHTML=''"); ev(f'elMol({d},{v},{q})'); w(d*1000+4500); t=T('#ps-l'); print('  molino',v,q,'->',t.strip()[:60]); ('El molino' in t.split('\n')) or mal.append('molino%d'%i)
    for k in ev('Object.keys(RU)'):
      ev("document.getElementById('ps-l').innerHTML=''"); ev(f'RU.{k}()'); w(17500 if 'avion' in k else 14000); t=T('#ps-l'); e=ev("PR.mo2.eco&&[PR.mo2.eco.up,PR.mo2.eco.lv,PR.mo2.eco.va,PR.cerca(PR.mo2.eco)]"); print('  ',k,'->',t.strip()[:60] or '(nada)',e); ('El molino' in t.split('\n')) and mal.append(k)
    g.screenshot(path='/tmp/e2.png'); ok('distingue el molino de los demás ruidos '+str(mal),not mal); ok('probar no empieza cafés',est('brew') is None)
    # 6. en el cuadro: el avión no, el molino sí
    g.click('#no'); w(300); g.click('#no'); g.evaluate("PR.mol.abre=0"); w(3000); ev('RU.avion2()'); w(14000); ev('RU.porton()'); w(13000); ok('avión y portón, nada',not g.locator('#ov').is_visible()); ev('elMol(8)'); w(6000); ok('el molino abre la receta',g.locator('#mo-l').is_visible()); g.screenshot(path='/tmp/e3.png'); ok('sin errores '+str(E),not E)
finally: s.kill()
