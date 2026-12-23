# Título largo, frase bajo la carátula y parlantes despiertos.
import subprocess,time
from playwright.sync_api import sync_playwright
s=subprocess.Popen(['python3','-m','http.server','8260','-d','web'],stdout=-3,stderr=-3);time.sleep(1)
M=open('pruebas/tableta.py').read().split("MOCK='''")[1].split("'''")[0]+"""localStorage.setItem('casa1',JSON.stringify({ip:'192.168.0.7'}));const D0=Date.now.bind(Date);window.SALTO=0;Date.now=()=>D0()+SALTO;window.TI='La Montaña (feat. Artista Inventado Uno, Persona Imaginaria Dos, Músico Ficticio Tres, Cantante Falso Cuatro and Banda Inventada Cinco)';const W0=Nat.wiim;Nat.wiim=(id,ip,c)=>{if(c=='getMetaInfo'){LOG.push(c);return natCb(id,true,JSON.stringify({metaData:{title:TI,artist:'Grupo de Prueba',album:'Disco'}}))}W0(id,ip,c)};window.fetch=async u=>({ok:true,status:200,json:async()=>({duration:200,syncedLyrics:Array.from({length:60},(_,i)=>'['+String(Math.floor(i*3/60)).padStart(2,'0')+':'+(i*3%60).toFixed(2).padStart(5,'0')+']Frase inventada número '+i).join('\\n')})});"""
def ok(n,c): print(('bien ' if c else 'MAL  ')+n,flush=True); assert c,n
try:
  with sync_playwright() as p:
    for vw,vh in ((1280,800),(1138,712)):
      g=p.chromium.launch().new_page(viewport={'width':vw,'height':vh}); g.set_default_timeout(6000); E=[]; g.on('pageerror',lambda e:E.append(str(e))); g.add_init_script(M); g.goto('http://localhost:8260/'); w=g.wait_for_timeout; ev=g.evaluate; w(3500)
      ok('frase en el cuadro: '+g.inner_text('#fr1'),'Frase inventada' in g.inner_text('#fr1')); q=g.locator('#fr1').bounding_box(); ok('dentro de la pantalla',q['y']+q['height']<=vh+12); g.screenshot(path=f'/tmp/fr{vw}a.png')
      g.click('#n-musica'); w(1500); B=lambda x:g.locator(x).bounding_box(); c,f,t,a=B('#cov2'),B('#fr2'),B('#ct2'),B('#pr'); ok('título limpio: '+g.inner_text('#ct2'),g.inner_text('#ct2')=='La Montaña' and 'Con Artista' in g.inner_text('#ca2')); ok('nada encima de la carátula',c['y']>=0 and c['y']+c['height']<=f['y']+1 and f['y']+f['height']<=t['y']+1 and a['y']+a['height']<vh); g.screenshot(path=f'/tmp/fr{vw}b.png')
      ev("TI='Un título larguísimo sin paréntesis que sigue y sigue con muchas palabras hasta que ya no cabe en ninguna parte de la pantalla'"); w(3500); c,t,a=B('#cov2'),B('#ct2'),B('#pr'); ok('título largo se achica %s'%ev("getComputedStyle(document.getElementById('ct2')).fontSize"),t['y']>c['y']+c['height'] and a['y']+a['height']<vh and c['y']>=0); g.screenshot(path=f'/tmp/fr{vw}c.png')
    pr=lambda:[x for x in ev('LOG') if 'Prompt' in x]; ev('SALTO+=30*60000'); w(16000); ok('con música no manda sonidos',pr()==[]); ev("st.status='pause'"); w(5000); ev('SALTO+=5*60000'); w(15500); ok('a los 5 minutos todavía no',pr()==[]); ev('SALTO+=5*60000'); w(16000); ok('a los 10, uno: %s'%pr(),len(pr())==1 and pr()[0].endswith('despierta.wav')); ev("st.mode='40';SALTO+=20*60000"); w(18000); ok('con vinilo no',len(pr())==1)
    ok('sin errores '+str(E),not E)
finally: s.kill()
