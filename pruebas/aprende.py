# "No era café": el sonido que confundió no vuelve a arrancar, la Ninja sí, y lo dudoso espera el ruido de la cafetera.
import subprocess,time,json
from playwright.sync_api import sync_playwright
s=subprocess.Popen(['python3','-m','http.server','8310','-d','web'],stdout=-3,stderr=-3);time.sleep(1)
src=open('pruebas/cafetera.py').read(); M=open('pruebas/tableta.py').read().split("MOCK='''")[1].split("'''")[0]+src.split('+"""',1)[1].split('"""')[0]+"""
window.ru=ru;window.pipA=(f,d,g,ar=0)=>{const t=A.currentTime+.05;[[1,1],[2,ar],[3,ar*.6]].forEach(([k,v])=>{if(!v)return;const o=A.createOscillator(),G=A.createGain();o.frequency.value=f*k;G.gain.setValueAtTime(0,t);G.gain.linearRampToValueAtTime(g*v,t+.006);G.gain.setValueAtTime(g*v,t+d-.006);G.gain.linearRampToValueAtTime(0,t+d);o.connect(G).connect(SA);o.start(t);o.stop(t+d+.01)})};"""
NINJA="pipA(2700,.35,.05,.35)"; MICRO="pipA(2722,.37,.04)"; PARECIDO="pipA(2708,.35,.046,.12)"
def ok(n,c): print(('bien ' if c else 'MAL  ')+n,flush=True); assert c,n
try:
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); g=b.new_page(viewport={'width':1138,'height':712}); g.set_default_timeout(8000); E=[]; g.on('pageerror',lambda e:E.append(str(e))); g.add_init_script(M); g.goto('http://localhost:8310/'); w=g.wait_for_timeout; ev=g.evaluate; w(2500)
    est=lambda k:ev("k=>JSON.parse(localStorage.casa1)[k]",k); pon=lambda js:(ev("()=>{const c=JSON.parse(localStorage.casa1);%s;localStorage.casa1=JSON.stringify(c)}"%js),g.reload(),w(2500))
    # aprende el pitido de la Ninja de verdad
    g.click('#n-set'); g.click('#s-so'); g.click('#nj-i'); w(1800); ev(NINJA); w(2500); g.click('#si'); w(300); g.click('#no'); w(400); ok('conoce el inicio',est('nin')['ini'][0]['d']>300)
    ev(NINJA); w(3000); ok('arranca con la Ninja',est('brew') is not None); g.reload(); w(2000); pon("c.nin.si=[c.brew.mu];c.brew=null;c.pend=null")
    gr=ev("JSON.parse(localStorage.casa1).bags[0].gr"); ev(MICRO); w(3000); ok('el microondas la engaña la primera vez',est('brew') is not None); g.screenshot(path='/tmp/a0.png'); g.click('#b-no'); w(300); ok('No era café: no lo cuenta y lo guarda',est('brew') is None and len(est('nin')['noes'])==1 and ev("JSON.parse(localStorage.casa1).bags[0].gr")==gr and not est('pend')); print('  huella',est('nin')['noes'][0],'ninja',est('nin')['si'][0])
    for i in range(3): ev(MICRO.replace('.04',['.04','.034','.046'][i])); w(3000); ok('el microondas ya no (%d)'%(i+1),est('brew') is None)
    ev(NINJA); w(3000); ok('la Ninja sigue arrancando',est('brew') is not None); 
    # termina y dicen que no era: se deshace
    ev("()=>{const c=JSON.parse(localStorage.casa1);window.X=c}"); pon("c.brew.t-=300000;c.durH={'%s':[[280,1]]};c.dur={'%s':280}"%((est('brew')['k'],)*2)); g.click('#b-fin'); w(800); ok('el aviso ofrece decir que no',g.locator('#li-n').is_visible()); g.screenshot(path='/tmp/a1.png'); g.click('#li-n'); w(400); ok('deshace tiempo, gramos y calificación',list(est('dur').values())==[280] and not est('pend') and len(est('nin')['noes'])==2 and g.locator('#p-rate').is_hidden())
    # ahora hay un "no" idéntico a la Ninja: no adivina, espera el ruido
    pon("c.nin.si=[c.nin.noes[0].map(x=>x+.1)]"); w(9000); ev(NINJA); w(4000); ok('ante la duda no arranca',est('brew') is None); w(20000); ok('sin ruido de cafetera, nada',est('brew') is None)
    g.reload(); w(14000); ev(NINJA); w(4500); ev("ru(.03,45)"); w(26000); br=est('brew'); ok('con ruido de cafetera sí, y con la hora del pitido',br is not None and br['solo'] and ev('Date.now()')-br['t']>27000); g.click('#b-no'); w(300)
    # molino
    P="(()=>{const c=JSON.parse(localStorage.casa1);c.mol2=null;localStorage.casa1=JSON.stringify(c)})()"; ev(P); g.reload(); w(2500); g.click('#n-cafe'); g.click('#empezar'); g.click('#mo-a'); w(1500); ev('muele(7)'); w(9500); g.click('#si'); g.click('#no'); g.click('#no'); ok('conoce el molino',len(est('mol2'))==1); g.reload(); w(4000); ev("ru(.24,9,0,4000)"); w(8000); ok('una licuadora parecida lo engaña',g.locator('#mo-l').is_visible() and 'No era el molino' in g.inner_text('#no')); g.screenshot(path='/tmp/a2.png'); g.click('#no'); w(300); ok('lo guarda',len(est('mol2no'))==1); g.reload(); w(4500); ev("ru(.24,9,0,4000)"); w(9500); ok('la licuadora ya no',not g.locator('#ov').is_visible()); w(2500); ev("muele(9)"); w(8500); ok('el molino sí',g.locator('#mo-l').is_visible()); g.click('#no'); w(300)
    g.click('#n-set'); g.click('#s-so'); ok('se ve lo aprendido: '+g.inner_text('#hoja .li:nth-of-type(5)').replace('\n',' ') if g.locator('#hoja .li').count()>4 else 'lista','no confundo' in g.inner_text('#hoja')); g.screenshot(path='/tmp/a3.png'); ok('sin errores '+str(E),not E)
finally: s.kill()
