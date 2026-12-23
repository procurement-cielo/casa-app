# Temporizadores, recetas, maridaje, discos, diario, clima, notas y visitas.
import subprocess,time,json
from playwright.sync_api import sync_playwright
s=subprocess.Popen(['python3','-m','http.server','8170','-d','web'],stdout=-3,stderr=-3);time.sleep(1)
M=open('pruebas/tableta.py').read().split("MOCK='''")[1].split("'''")[0]+"""window.ASK=[];window.WIFI='WIFI:T:WPA;S:x;P:y;;';Nat.ask=(id,p,j)=>{ASK.push([p,j.length]);const R=p.includes('3 comidas')?{recetas:[{nombre:'Arroz <b>rico</b>',minutos:25,falta:'culantro',pasos:['Picar','Cocinar']}]}:p.includes('Vinos que')?{i:0,porque:'Va bien.',comprar:'Malbec'}:p.includes('carátula')?{album:'Kind Album',artist:'Trío'}:p.includes('café')?{esCafe:true,name:'Bolsa Z',info:'x',roast:'medio',ground:false,gramos:250}:{};setTimeout(()=>natCb(id,true,JSON.stringify(R)),60)};
if(!localStorage.getItem('casa1'))localStorage.setItem('casa1',JSON.stringify({ip:'192.168.0.7',no:'maní'}));
Nat.listen=id=>setTimeout(()=>natCb(id,true,JSON.stringify({status:'success',result:null})),50);const F=window.fetch;window.fetch=async u=>{LOG.push('F '+u);const J=x=>({json:async()=>x});if(u.includes('geocoding'))return J({results:[{name:'San José',country:'Estados Unidos',country_code:'US',latitude:1,longitude:2},{name:'San José',country:'Costa Rica',country_code:'CR',admin1:'San José',latitude:9.9,longitude:-84}]});return J({current:{temperature_2m:23.6,weather_code:2},hourly:{time:['2026-12-23T12:00','2026-12-23T13:00'],precipitation_probability:[10,80]}})};"""
def ok(n,c): print(('bien ' if c else 'MAL  ')+n); assert c,n
try:
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream']); g=b.new_page(viewport={'width':1280,'height':800}); g.set_default_timeout(6000); E=[]; g.on('pageerror',lambda e:E.append(str(e))); g.add_init_script(M); g.goto('http://localhost:8170/'); w=g.wait_for_timeout; t=g.inner_text
    LS=lambda k:json.loads(g.evaluate(f"localStorage.getItem('{k}')")or'{}')
    # temporizadores
    g.click('#n-cocina'); g.click('[data-n=Pasta]'); g.click('[data-n=Arroz]'); w(1100); ok('dos en marcha',g.locator('.tem').count()==2); g.click('[data-mas]'); ok('más un minuto',t('.tem b').startswith('10:5')); g.click('#n-cuadro'); ok('se ven en el cuadro','Pasta' in t('#tc'))
    g.evaluate("(()=>{const s=JSON.parse(localStorage.casa1);s.timers=[{id:'z',n:'Pan',fin:Date.now()+2500}];localStorage.casa1=JSON.stringify(s)})()"); g.reload(); w(4200); ok('sobrevive a recargar y suena','Pan' in t('#alarma')); g.screenshot(path='/tmp/f0.png'); g.click('#t0'); ok('se apaga',not g.locator('#alarma').is_visible())
    # café restante
    g.click('#n-cafe'); g.click('#bolsa'); g.click('[data-e=b1]'); g.fill('#f-q','100'); g.click('#si'); ok('cuenta preparaciones','100 g, unas 2' in t('#bi')); g.click('#empezar'); g.click('#si'); g.click('#si'); g.click('#b-fin'); g.click('#li-s'); g.click('#n-cafe'); ok('resta lo usado','65 g, una prep' in t('#bi'))
    # recetas y maridaje
    g.click('#n-cocina'); g.click('#k-rec'); g.fill('#q-i','pollo'); g.click('#si'); g.click('[data-i="0"]'); ok('receta','<b>rico</b>' in t('#hoja') and 'maní' in g.evaluate('ASK.at(-1)[0]')); g.click('#si'); g.click('#no'); g.click('#no'); ok('temporizador de receta','rico' in t('#klis'))
    g.click('#n-vinos'); g.click('#v-man'); g.fill('#w-n','Reserva'); g.click('#w-h'); g.click('#si'); g.click('#v-mar'); g.fill('#q-c','lomo'); g.click('#si'); g.wait_for_selector('.vde'); ok('maridaje','Reserva' in t('#hoja') and 'Hay en casa' in t('#hoja')); g.click('#no')
    # discos
    g.click('#n-musica'); w(300); g.click('#mavb') if g.locator('#mavb').is_visible() else 0; w(400); g.click('#m-dis'); g.click('#g-f'); w(1200); g.click('#si'); w(400); ok('lee carátula',g.input_value('#g-a')=='Kind Album'); g.click('#si'); g.click('#g-s'); ok('sorpresa','¿Y si ponen este?' in t('#hoja')); g.click('#si'); w(2500); ok('lo pone',"setPlayerCmd:switchmode:line-in" in g.evaluate('LOG') and 'Kind Album' in g.evaluate("document.getElementById('ct2').textContent")); ok('cuenta la vez',len(LS('casa1d')['discos'][0]['veces'])==1)
    # diario
    g.evaluate("st.mode='31'"); w(37000); ok('diario anota a los 30 s',any(x['c']=='Tema' for x in LS('casa1d')['diario'])); g.mouse.click(640,30); g.click('#n-musica'); g.click('#m-dia'); ok('diario del mes','Tema' in t('#hoja')); g.click('#g-p'); g.click('#g-n'); g.click('#no')
    # clima
    g.click('#n-cuadro'); ok('clima sin configurar',t('#clima').startswith('24°') and any('latitude=9.93&longitude=-84.09' in str(x) for x in g.evaluate('LOG')))
    g.click('#n-set'); g.fill('#s-l','sabana sur'); g.mouse.click(5,5); w(300); ok('guarda al tocar afuera',LS('casa1')['lugar']['n']=='Sabana Sur')
    g.click('#n-set'); g.fill('#s-l','Liberia, Costa Rica'); g.click('#no'); w(400); g.click('#n-cuadro'); ok('clima',t('#clima').startswith('24°') and 'la 1 p.\u00a0m.' in t('#clima')); ok('ciudad correcta','latitude=9.9' in g.evaluate("LOG.filter(x=>String(x).includes('forecast?')).at(-1)"))
    # notas
    g.click('#n-casa'); g.click('#c-esc'); g.fill('#o-t','<i>hola</i>'); g.click('[data-w="0"]'); ok('nota en el cuadro','<i>hola</i>' in t('#nota')); g.click('#n-casa'); g.click('#c-dib'); l=g.locator('#lienzo').bounding_box(); g.mouse.move(l['x']+50,l['y']+50); g.mouse.down(); g.mouse.move(l['x']+200,l['y']+120,steps=8); g.mouse.up(); g.click('[data-w="0"]'); g.click('#n-casa'); ok('dibujo',g.locator('#cnot img').count()==1); g.click('[data-q]'); ok('quitar',g.locator('.nt').count()==1)
    # visitas
    g.click('#c-vis'); ok('visitas',"Bienvenidos" in t('#visitas') and 'Reserva' in t('#visitas') and g.locator('#vwq').is_visible()); g.fill('#p-c','Una canción'); g.click('#p-a'); g.click('[data-pq]'); ok('QR del pedido',g.locator('#qrg').is_visible()); g.click('#no'); g.reload(); w(300); ok('sigue tras recargar','Una canción' in t('#visitas')); g.click('#p-s'); ok('sale',not g.locator('#visitas').is_visible())
    # caja negra
    ok('sin errores '+str(E),not E)
finally: s.kill()
