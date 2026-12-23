# La tablet oye la Ninja y el molino (sonidos sintéticos, con y sin música), aprende los tiempos, anuncia y califica.
import subprocess,time
from playwright.sync_api import sync_playwright
s=subprocess.Popen(['python3','-m','http.server','8230','-d','web'],stdout=-3,stderr=-3);time.sleep(1)
M=open('pruebas/tableta.py').read().split("MOCK='''")[1].split("'''")[0]+"""Nat.oye=()=>true;Nat.hasKey=()=>false;localStorage.getItem('casa1')||localStorage.setItem('casa1',JSON.stringify({ip:''}));
const A=new AudioContext(),SA=A.createMediaStreamDestination();window.AA=A;window.SAL=SA;navigator.mediaDevices.getUserMedia=async()=>SA.stream.clone();
const ru=(g,d,t0=0,lp=9000)=>{const n=A.sampleRate*d,b=A.createBuffer(1,n,A.sampleRate),x=b.getChannelData(0);for(let i=0;i<n;i++)x[i]=Math.random()*2-1;const s=A.createBufferSource();s.buffer=b;const f=A.createBiquadFilter();f.type='lowpass';f.frequency.value=lp;const G=A.createGain();G.gain.value=g;s.connect(f).connect(G).connect(SA);s.start(A.currentTime+t0);return s};
const fo=ru(.0015,4);fo.loop=true;
window.pips=(f,L,g=.05)=>{let t=A.currentTime+.05;for(const[d,h]of L){const o=A.createOscillator(),G=A.createGain();o.frequency.value=f;G.gain.setValueAtTime(0,t);G.gain.linearRampToValueAtTime(g,t+.006);G.gain.setValueAtTime(g,t+d-.006);G.gain.linearRampToValueAtTime(0,t+d);o.connect(G).connect(SA);o.start(t);o.stop(t+d+.01);t+=d+h}};
window.musica=(s,g=.03)=>{let t=A.currentTime;const F=[220,330,440,523,659,784,880,1046,1318,1568,1760,2093];for(let i=0;i<s*5;i++){for(let k=0;k<3;k++){const o=A.createOscillator(),G=A.createGain();o.type='triangle';o.frequency.value=F[(i*7+k*5)%12];G.gain.setValueAtTime(g,t);G.gain.exponentialRampToValueAtTime(.0008,t+.35);o.connect(G).connect(SA);o.start(t);o.stop(t+.36)}t+=.2}};
window.muele=d=>ru(.25,d,0,4500);"""
INI="pips(2700,[[.35,0]])";FIN="pips(2700,[[.2,.18],[.2,.18],[.2,0]])"
def ok(n,c): print(('bien ' if c else 'MAL  ')+n,flush=True); assert c,n
try:
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); x=b.new_context(viewport={'width':1280,'height':800}); g=x.new_page(); g.set_default_timeout(8000); E=[]; g.on('pageerror',lambda e:E.append(str(e))); g.add_init_script(M); g.goto('http://localhost:8230/'); w=g.wait_for_timeout; ev=g.evaluate; w(2500)
    est=lambda k:ev("k=>JSON.parse(localStorage.casa1)[k]",k); atras=lambda s:(ev("s=>{const c=JSON.parse(localStorage.casa1);c.brew.t-=s*1000;localStorage.casa1=JSON.stringify(c)}",s),g.reload(),w(2500))
    # 1. molino en dos tandas y botón justo después del pip
    g.click('#n-cafe'); g.click('#empezar'); ev('muele(6)'); w(8500); ev('muele(2)'); w(3500); t=g.inner_text('#mo-l'); seg=float(t.split(': ')[1].split(' ')[0].replace(',','.')); ok('cuenta el molino '+t,7<=seg<=9.6)
    g.click('#si'); ok('aprende el molino',est('molino') is not None); ev(INI); w(2200); ev("pips(3000,[[.12,0]],.0012)"); w(1900); g.click('#si'); w(2600); ok('pregunta por el pip: '+g.inner_text('#hoja h2'),'1 pip' in g.inner_text('#hoja h2')); g.click('#si'); w(300); ok('chorreando',g.locator('#cafi').is_visible() and len(est('nin')['ini'])==1 and abs(est('nin')['ini'][0]['f']-2700)<40)
    atras(300); ev(FIN); w(3500); ok('no termina con un sonido que no conoce',g.locator('#cafi').is_visible()); g.click('#b-fin'); w(1200); ok('aprende el final',"3 pips" in g.inner_text('#hoja h2')); g.click('#si'); w(1600); ok('anuncia','listo' in g.inner_text('#listo') and 'La Cumbre' in g.inner_text('#listo') and 'miel' in g.inner_text('#listo')); g.screenshot(path='/tmp/listo.png'); g.click('#li-c'); w(500); g.click('[data-s="4"]'); g.click('[data-e=acido][data-v="1"]'); g.click('[data-n="0"]'); g.screenshot(path='/tmp/cali.png'); g.click('#si'); ok('ajusta: '+g.inner_text('#toast'),'más fino: molienda 22' in g.inner_text('#toast') and est('log')[0]['est']==4)
    # 2. todo solo, con música
    w(1500); d0=list(est('dur').values())[0]; ok('anotó la duración %s'%d0,300<=d0<=330); ev('musica(8)'); w(6000); ok('la música no arranca nada',est('brew') is None); w(2500); [(ev(INI),w(2200)) for _ in range(3)]; ok('un pitido suelto, sin moler antes, no es café',est('brew') is None and not g.locator('#ov').is_visible()); ev('muele(8)'); w(11000); ok('oyó el molino',g.locator('#mo-l').is_visible()); g.click('#si'); ev('musica(9)'); w(1500); ev(INI); w(4500); ok('oye el inicio con música',est('brew') is not None and est('brew')['solo']); ok('deja corregir',g.locator('#b-no').is_visible())
    ev(FIN); w(4000); ok('final demasiado pronto no cuenta',est('brew') is not None); atras(250); g.screenshot(path='/tmp/chorrea.png'); ev('musica(9)'); w(1500); ev(FIN); w(5000); ok('oye el final con música',est('brew') is None and g.locator('#listo').is_visible()); du=est('durH'); ok('promedia lo que oyó '+str(du),list(du.values())[0][-1][1]==1); g.click('#li-s')
    # 3. otro tamaño: estima; y un pip distinto no engaña
    ev("pips(2700,[[.35,.3],[.35,0]])"); w(3500); ev("pips(3300,[[.35,0]])"); w(3000); ok('otros pips no cuentan',est('brew') is None); g.click('#n-cafe'); g.click('#empezar'); g.click('#si'); ev(INI); w(3500); ok('arranca con Preparar',est('brew') is not None); g.click('#b-no'); ok('se puede cancelar',est('brew') is None)
    # silencio con un zumbido débil que va y viene, como el que se oyó en la casa: ni con la receta preparada arranca
    ev("(()=>{const o=AA.createOscillator(),G=AA.createGain();o.frequency.value=2700;o.connect(G).connect(SAL);for(let i=0;i<60;i++)G.gain.setValueAtTime(i%2?.0006:.0001,AA.currentTime+i*.25);o.start();o.stop(AA.currentTime+15)})()"); g.click('#n-cafe'); g.click('#empezar'); g.click('#si'); w(12000); ok('el zumbido no es un pitido',est('brew') is None); g.click('#no'); g.click('#no')
    # 4. molino con la tablet en el cuadro
    w(1000); ev("musica(14,.12)"); w(16000); ok('música fuerte no es molino',not g.locator('#ov').is_visible()); g.click('#n-set'); g.click('#s-so'); g.screenshot(path='/tmp/son.png'); ok('lista de sonidos','ya lo conoce' in g.inner_text('#hoja')); ok('sin errores '+str(E),not E)
finally: s.kill()
