# Tablet y celular reales (dos navegadores) con un ntfy simulado: CORS, sse, since y límite de 4096 bytes.
import subprocess,time,json,threading,queue,re
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright
MS=[];SU=[];FI=[]
class H(BaseHTTPRequestHandler):
  protocol_version='HTTP/1.0'
  def log_message(s,*a):pass
  def h(s,t): s.send_response(200); s.send_header('Access-Control-Allow-Origin','*'); s.send_header('Content-Type',t); s.end_headers()
  def do_POST(s):
    b=s.rfile.read(int(s.headers['Content-Length']))
    if 'filename=' in s.path:
      assert len(b)<=2000000; FI.append(b); m={'id':'m%d'%len(MS),'event':'message','topic':s.path[1:].split('?')[0],'message':'You received a file: copia.bin','attachment':{'url':'http://localhost:8199/file/%d.bin'%(len(FI)-1)}}; MS.append(m); [q.put(m) for q in SU]; s.h('application/json'); s.wfile.write(json.dumps(m).encode()); return
    assert len(b)<=4096; m={'id':'m%d'%len(MS),'event':'message','topic':s.path[1:],'message':b.decode()}; MS.append(m); [q.put(m) for q in SU]; s.h('application/json'); s.wfile.write(b'{}')
  def do_GET(s):
    if s.path.startswith('/file/'): s.h('application/octet-stream'); s.wfile.write(FI[int(s.path[6:].split('.')[0])]); return
    s.h('text/event-stream'); q=queue.Queue(); si=re.search('since=([^&]+)',s.path); i=next((k+1 for k,m in enumerate(MS) if si and m['id']==si[1]),0) if si and si[1]!='1m' else len(MS); [q.put(m) for m in MS[i:]]; SU.append(q)
    try:
      s.wfile.write(b'event: open\ndata: {"event":"open"}\n\n'); s.wfile.flush()
      while True: s.wfile.write(('data: '+json.dumps(q.get(timeout=60))+'\n\n').encode()); s.wfile.flush()
    except Exception: pass
    if q in SU: SU.remove(q)
threading.Thread(target=ThreadingHTTPServer(('localhost',8199),H).serve_forever,daemon=True).start()
s=subprocess.Popen(['python3','-m','http.server','8198'],stdout=-3,stderr=-3);time.sleep(1)
M=open('pruebas/tableta.py').read().split("MOCK='''")[1].split("'''")[0]+"window.NTFY_PRUEBA='http://localhost:8199';window.CASA={nombres:'Ana y Luis'};"
def ok(n,c): print(('bien ' if c else 'MAL  ')+n); assert c,n
try:
  with sync_playwright() as p:
    b=p.chromium.launch(); E=[]; T=b.new_context(viewport={'width':1280,'height':800}); t=T.new_page(); t.on('pageerror',lambda e:E.append('T '+str(e))); t.add_init_script(M); U='http://localhost:8198/web/'; t.goto(U); w=t.wait_for_timeout; w(400)
    ok('apagado al inicio',not SU and not MS); t.click('#n-casa'); t.click('#c-cel'); t.click('#si'); w(500); t.locator('#qrg').screenshot(path='/tmp/ce.png'); import zxingcpp,cv2; l=zxingcpp.read_barcodes(cv2.imread('/tmp/ce.png'))[0].text; ok('QR se lee',l.startswith('https://procurement-cielo.github.io/casa-app/celular/#')); t.click('#no'); t.click('#n-cafe')
    C=b.new_context(viewport={'width':390,'height':800},has_touch=True); c=C.new_page(); c.on('pageerror',lambda e:E.append('C '+str(e))); c.on('console',lambda m:m.type=='error' and E.append('C '+m.text)); c.goto('http://localhost:8198/celular/?prueba=1#'+l.split('#')[1]); w(1800); ok('se ven',c.inner_text('#est')=='Conectado con la tablet.')
    c.click('text=Soy Luis'); c.fill('#tx','Compré <b>pan</b> ñ 🥖'); c.click('#en'); w(1800); ok('llega a la tablet',t.evaluate("document.getElementById('nota').textContent").startswith('Compré <b>pan</b> ñ 🥖Luis')); ok('el celular la ve en la pared','Quitar' in c.inner_text('#li')); c.screenshot(path='/tmp/cel.png')
    ok('nada legible en el camino',not any('pan' in m['message'] or 'Luis' in m['message'] for m in MS))
    c.click('#m-d'); q=c.locator('#cv').bounding_box()
    for k in range(6): c.mouse.move(q['x']+20,q['y']+20+k*28); c.mouse.down(); [c.mouse.move(q['x']+20+z*16,q['y']+20+k*28+(z%3)*9) for z in range(20)]; c.mouse.up()
    c.click('#en'); w(2500); t.mouse.click(640,30); t.click('#n-casa'); ok('dibujo en partes',t.locator('#cnot img').count()==1); t.screenshot(path='/tmp/tab.png')
    t.goto('about:blank'); c.click('#m-t'); c.fill('#tx','Con la tablet apagada'); c.click('#en'); w(600); ok('queda enviada','Enviada' in c.inner_text('#li')); t.goto(U); w(2500); t.click('#n-casa'); ok('llega al volver, sin repetir','Con la tablet apagada' in t.inner_text('#cnot') and t.locator('.nt').count()==3); ok('el celular se entera','Enviada' not in c.inner_text('#li'))
    c.locator('#li button').first.click(); w(1500); ok('quitar desde el celular',t.locator('.nt').count()==2); 
    # copia de seguridad
    t.evaluate("(()=>{localStorage.casa1v=JSON.stringify([{id:'v1',t:1,name:'Vino <b>uno</b>',type:'Tinto',r:[4],img:'data:image/jpeg;base64,'+'A'.repeat(2600000)}]);localStorage.casa1d=JSON.stringify({discos:[{id:'d1',album:'Disco',artist:'X',veces:[5]}],diario:[{t:9,c:'c',a:'a'}]});const s=JSON.parse(localStorage.casa1);s.sp={id:'',cu:[{a:'SECRETO',r:'SECRETO',e:0,n:'z'}],i:0};localStorage.casa1=JSON.stringify(s)})()"); t.goto(U); w(1500); FI.clear(); c.click('#c-h'); w(4000); ok('copia guardada en el celular','1 vinos, 1 discos, 2 notas' in c.inner_text('#co')); ok('en partes y cifrada',len(FI)==2 and not any(b'Vino' in f for f in FI))
    with c.expect_download() as dl: c.click('#c-g')
    j=open(dl.value.path()).read(); ok('archivo sin secretos',dl.value.suggested_filename.startswith('Casa copia 20') and 'SECRETO' not in j and 'ntfy' not in j and json.loads(j)['vinos'][0]['name']=='Vino <b>uno</b>'); open('/tmp/copia.json','w').write(j)
    t.evaluate("localStorage.casa1v='[]';localStorage.casa1d=JSON.stringify({discos:[{id:'n',album:'Nuevo',artist:'N',veces:[]}],diario:[]})"); t.goto(U); w(1500); c.reload(); w(1500); ok('la copia sigue tras cerrar','1 vinos' in c.inner_text('#co')); c.click('#c-r'); c.click('#c-u'); w(4000); ok('tablet pide confirmar','1 vinos' in t.inner_text('#hoja')); t.screenshot(path='/tmp/res.png'); t.click('#si'); w(400); LS=lambda k:json.loads(t.evaluate(f"localStorage.getItem('{k}')")); ok('restaura sin borrar lo nuevo',len(LS('casa1v'))==1 and {x['album'] for x in LS('casa1d')['discos']}=={'Disco','Nuevo'}); ok('Spotify sigue conectado',LS('casa1')['sp']['cu'][0]['a']=='SECRETO')
    c.click('#c-r'); c.set_input_files('#c-f','/tmp/copia.json'); w(4000); t.click('#r-t'); t.click('#r-t'); w(400); ok('reemplazar desde archivo',[x['album'] for x in LS('casa1d')['discos']]==['Disco']); c.screenshot(path='/tmp/cel2.png',full_page=True); t.click('#n-casa')
    t.click('#c-cel'); ok('la tablet anota la copia','Última copia' in t.inner_text('#hoja')); t.click('#ce-x'); t.click('#ce-x'); n=len(MS); c.fill('#tx','no'); c.click('#en'); w(1200); ok('desconectar corta',t.locator('.nt').count()==2); print('mensajes usados:',n); ok('sin errores '+str(E),not E)
finally: s.kill()
