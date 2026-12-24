# Tablet y celular reales (dos navegadores) con un Firebase simulado.
import subprocess,time,json,threading,queue,re
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright
DB={};SU=[];TODO=[];LK=threading.RLock()
def parte(p): return [x for x in p.split('?')[0].removesuffix('.json').strip('/').split('/') if x]
def ve(p):
  d=DB
  for k in p:
    d=d.get(k) if isinstance(d,dict) else None
    if d is None: return None
  return d
def ts(v): return int(time.time()*1000) if v=={'.sv':'timestamp'} else {k:ts(x) for k,x in v.items() if x is not None} if isinstance(v,dict) else {str(i):ts(x) for i,x in enumerate(v)} if isinstance(v,list) else v
def pone(p,v):
  d=DB
  for k in p[:-1]: d=d.setdefault(k,{})
  if v is None: d.pop(p[-1],None)
  else: d[p[-1]]=v
def avisa(tipo,p,v):
  for s,q in SU:
    if p[:len(s)]==s: q.put((tipo,'/'+'/'.join(p[len(s):]),v))
    elif s[:len(p)]==p: q.put(('put','/',ve(s)))
class H(BaseHTTPRequestHandler):        # imita Firebase Realtime Database: CORS con preflight, reglas y avisos put/patch
  protocol_version='HTTP/1.0'
  def log_message(s,*a):pass
  def h(s,t,c=200):
    s.send_response(c); s.send_header('Access-Control-Allow-Origin','*'); s.send_header('Access-Control-Allow-Methods','GET,PUT,POST,PATCH,DELETE'); s.send_header('Content-Type',t); s.end_headers()
  def do_OPTIONS(s): s.h('text/plain')
  def cambia(s):
    n=int(s.headers.get('Content-Length') or 0); raw=s.rfile.read(n).decode(); TODO.append(raw); p=parte(s.path)
    if len(p)<2 or p[0]!='casa' or len(p[1])<32: s.h('application/json',401); s.wfile.write(b'{"error":"Permission denied"}'); return
    v=ts(json.loads(raw)) if raw else None; assert not isinstance(v,str) or len(v)<10485760
    with LK:
      if s.command=='POST': k='-N%06d'%len(TODO); pone(p+[k],v); avisa('put',p+[k],v); r={'name':k}
      elif s.command=='PATCH': [pone(p+[k],x) for k,x in v.items()]; avisa('patch',p,v); r=v
      else: v=None if s.command=='DELETE' else v; pone(p,v); avisa('put',p,v); r=v
    s.h('application/json'); s.wfile.write(json.dumps(r).encode())
  do_POST=do_PUT=do_PATCH=do_DELETE=cambia
  def do_GET(s):
    p=parte(s.path)
    if len(p)<2 or len(p[1])<32: s.h('application/json',401); return
    if 'event-stream' not in (s.headers.get('Accept') or ''): s.h('application/json'); s.wfile.write(json.dumps(ve(p)).encode()); return
    s.h('text/event-stream'); q=queue.Queue()
    with LK: q.put(('put','/',ve(p))); SU.append((p,q))
    try:
      while True: x=q.get(timeout=90); s.wfile.write(f'event: {x[0]}\ndata: {json.dumps({"path":x[1],"data":x[2]})}\n\n'.encode()); s.wfile.flush()
    except Exception: pass
    SU[:]=[z for z in SU if z[1] is not q]
threading.Thread(target=ThreadingHTTPServer(('localhost',8199),H).serve_forever,daemon=True).start()
s=subprocess.Popen(['python3','-m','http.server','8198'],stdout=-3,stderr=-3);time.sleep(1)
M=open('pruebas/tableta.py').read().split("MOCK='''")[1].split("'''")[0]+"window.NUBE_PRUEBA='http://localhost:8199';window.CASA={nombres:'Ana y Luis'};"
def ok(n,c): print(('bien ' if c else 'MAL  ')+n); assert c,n
try:
  with sync_playwright() as p:
    b=p.chromium.launch(); E=[]; T=b.new_context(viewport={'width':1280,'height':800}); t=T.new_page(); t.on('pageerror',lambda e:E.append('T '+str(e))); t.add_init_script(M); U='http://localhost:8198/web/'; t.goto(U); w=t.wait_for_timeout; w(400)
    ok('apagado al inicio',not SU and not TODO); t.click('#n-casa'); t.click('#c-cel'); t.click('#si'); w(500); t.locator('#qrg').screenshot(path='/tmp/ce.png'); import zxingcpp,cv2; l=zxingcpp.read_barcodes(cv2.imread('/tmp/ce.png'))[0].text; ok('QR se lee',l.startswith('https://procurement-cielo.github.io/casa-app/celular/#')); CA=json.loads(t.evaluate('localStorage.casa1'))['cel']['c']; t.click('#no'); t.click('#n-cafe')
    C=b.new_context(viewport={'width':390,'height':800},has_touch=True); c=C.new_page(); c.on('pageerror',lambda e:E.append('C '+str(e))); c.on('console',lambda m:m.type=='error' and E.append('C '+m.text)); c.goto('http://localhost:8198/celular/?prueba=1#'+l.split('#')[1]); w(1800); ok('se ven',c.inner_text('#est')=='Conectado con la tablet.')
    c.click('text=Soy Luis'); c.fill('#tx','Compré <b>pan</b> ñ 🥖'); c.click('#en'); w(1800); ok('llega a la tablet',t.evaluate("document.getElementById('nota').textContent").startswith('Compré <b>pan</b> ñ 🥖Luis')); ok('el celular la ve en la pared','Quitar' in c.inner_text('#li')); D2=b.new_context(viewport={'width':390,'height':800}).new_page(); D2.goto('http://localhost:8198/celular/?prueba=1#'+l.split('#')[1]); D2.wait_for_timeout(1500); ok('el otro celular también','pan' in D2.inner_text('#li')); c.screenshot(path='/tmp/cel.png')
    ok('nada legible en el camino',not any('pan' in m or 'Luis' in m for m in TODO) and not (ve(['casa',CA]).get('m')))
    c.click('#m-d'); q=c.locator('#cv').bounding_box()
    for k in range(6): c.mouse.move(q['x']+20,q['y']+20+k*28); c.mouse.down(); [c.mouse.move(q['x']+20+z*16,q['y']+20+k*28+(z%3)*9) for z in range(20)]; c.mouse.up()
    c.click('#en'); w(2500); t.mouse.click(640,30); t.click('#n-casa'); ok('dibujo en la tablet',t.locator('#cnot img').count()==1); ok('y en el otro celular',D2.locator('#li img').count()==1); D2.screenshot(path='/tmp/cel3.png'); t.screenshot(path='/tmp/tab.png')
    t.goto('about:blank'); c.click('#m-t'); c.fill('#tx','Con la tablet apagada'); c.click('#en'); w(600); ok('queda enviada','Enviada' in c.inner_text('#li')); t.goto(U); w(2500); t.click('#n-casa'); ok('llega al volver, sin repetir','Con la tablet apagada' in t.inner_text('#cnot') and t.locator('.nt').count()==3); ok('el celular se entera','Enviada' not in c.inner_text('#li'))
    c.locator('#li button').first.click(); w(1500); ok('quitar desde el celular',t.locator('.nt').count()==2); 
    # dentro de la app: ventanita rápida; y el descifrado del widget en Java
    A=b.new_context(viewport={'width':340,'height':323},device_scale_factor=2).new_page(); A.on('pageerror',lambda e:E.append('A '+str(e))); A.add_init_script("window.LG=[];window.CasaApp={yo:n=>LG.push('yo '+n),cambio(){LG.push('cambio')},teclado(){LG.push('teclado')},listo(){LG.push('listo')}}"); A.goto('http://localhost:8198/celular/?prueba=1&r=t#'+l.split('#')[1]); A.wait_for_timeout(1500); ok('ventanita limpia',not A.locator('#li').is_visible() and A.evaluate("document.activeElement.id")=='tx'); A.screenshot(path='/tmp/rap1.png'); A.fill('#tx','Desde el widget'); A.click('#en'); A.wait_for_timeout(1500); ok('avisa a la app %s'%A.evaluate('LG'),'listo' in A.evaluate('LG') and A.evaluate('LG')[0]=='yo Ana'); w(800); ok('llegó a la pared','Desde el widget' in t.inner_text('#cnot'))
    A.goto('about:blank'); A.goto('http://localhost:8198/celular/?prueba=1&r=d#'+l.split('#')[1]); A.wait_for_timeout(900); ok('abre dibujando',A.locator('#cv').is_visible()); A.screenshot(path='/tmp/rap2.png'); A.close()
    import base64; h=l.split('#')[1]; par=json.loads(base64.urlsafe_b64decode(h+'='*(-len(h)%4))); open('/tmp/X.java','w').write('package casa.celular; public class X { public static void main(String[] a) throws Exception { System.out.println(Datos.abre(java.util.Base64.getDecoder().decode(a[0]), java.util.Base64.getDecoder().decode(a[1])).contains("Desde el widget")); } }'); subprocess.run('mkdir -p /tmp/xj && javac -d /tmp/xj celular-app/src/Datos.java /tmp/X.java',shell=True,check=True,stderr=-3); ok('el widget descifra',subprocess.run(['java','-cp','/tmp/xj','casa.celular.X',ve(['casa',CA,'e','l']),par['k']],capture_output=True,text=True).stdout.strip()=='true')
    t.locator('.nt button').first.click(); w(900)
    # copia de seguridad
    t.evaluate("(()=>{localStorage.casa1v=JSON.stringify([{id:'v1',t:1,name:'Vino <b>uno</b>',type:'Tinto',r:[4],img:'data:image/jpeg;base64,'+'A'.repeat(2600000)}]);localStorage.casa1d=JSON.stringify({discos:[{id:'d1',album:'Disco',artist:'X',veces:[5]}],diario:[{t:9,c:'c',a:'a'}]});const s=JSON.parse(localStorage.casa1);s.sp={id:'',cu:[{a:'SECRETO',r:'SECRETO',e:0,n:'z'}],i:0};localStorage.casa1=JSON.stringify(s)})()"); t.goto(U); w(1500); c.click('#c-h'); w(5000); ok('copia guardada en el celular','1 vinos, 1 discos y' in c.inner_text('#co')); CO=ve(['casa',CA,'copia']); ok('en partes y cifrada (%d)'%CO['n'],CO['n']==len(CO['p'])>=2 and not any('Vino' in x for x in TODO)); D2.wait_for_timeout(500); ok('el otro celular la guardó solo','1 vinos' in D2.inner_text('#co'))
    with c.expect_download() as dl: c.click('#c-g')
    j=open(dl.value.path()).read(); ok('archivo sin secretos',dl.value.suggested_filename.startswith('Casa copia 20') and 'SECRETO' not in j and 'firebase' not in j and json.loads(j)['vinos'][0]['name']=='Vino <b>uno</b>'); open('/tmp/copia.json','w').write(j)
    t.evaluate("localStorage.casa1v='[]';localStorage.casa1d=JSON.stringify({discos:[{id:'n',album:'Nuevo',artist:'N',veces:[]}],diario:[]})"); t.goto(U); w(1500); c.reload(); w(1500); ok('la copia sigue tras cerrar','1 vinos' in c.inner_text('#co')); c.click('#c-r'); c.click('#c-u'); w(4000); ok('tablet pide confirmar','1 vinos' in t.inner_text('#hoja')); t.screenshot(path='/tmp/res.png'); t.click('#si'); w(400); LS=lambda k:json.loads(t.evaluate(f"localStorage.getItem('{k}')")); ok('restaura sin borrar lo nuevo',len(LS('casa1v'))==1 and {x['album'] for x in LS('casa1d')['discos']}=={'Disco','Nuevo'}); ok('Spotify sigue conectado',LS('casa1')['sp']['cu'][0]['a']=='SECRETO')
    c.click('#c-r'); c.set_input_files('#c-f','/tmp/copia.json'); w(4000); t.click('#r-t'); t.click('#r-t'); w(400); ok('reemplazar desde archivo',[x['album'] for x in LS('casa1d')['discos']]==['Disco']); c.screenshot(path='/tmp/cel2.png',full_page=True); t.click('#n-casa')
    ABRE="""async x=>{const P=JSON.parse(decodeURIComponent(escape(atob(location.hash.slice(1).replace(/-/g,'+').replace(/_/g,'/'))))),d=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0)),k=await crypto.subtle.importKey('raw',d(P.k),'AES-GCM',false,['decrypt']),u=d(x);return JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt({name:'AES-GCM',iv:u.subarray(0,12)},k,u.subarray(12))))}"""
    BD="""m=>new Promise(ok=>{const r=indexedDB.open('casa',1);r.onsuccess=()=>{const s=r.result.transaction('c','readwrite').objectStore('c'),g=s.get('ultima');g.onsuccess=()=>{const d=g.result;if(m){d.notas=[{txt:'secreta'}];s.put(d,'ultima').onsuccess=()=>ok(1)}else ok(Object.keys(d))}}})"""
    cp=ve(['casa',CA,'copia'])['p']; ok('la copia no lleva notitas','notas' not in c.evaluate(ABRE,''.join(cp.values() if isinstance(cp,dict) else cp)))
    # vencen a las 24 horas en todos lados; la reciente queda
    t.evaluate("(()=>{const n=JSON.parse(localStorage.casa1n);n.push({id:'vieja',t:Date.now()-864e5+45000,de:'Ana',txt:'Por vencer'},{id:'vencida',t:Date.now()-9e7,de:'Ana',txt:'Vencida'});localStorage.casa1n=JSON.stringify(n)})()"); n0=len(LS('casa1n')); c.evaluate(BD,True); t.reload(); w(3500); t.click('#n-casa'); w(300); ok('la vencida no vuelve al abrir',len(LS('casa1n'))==n0-1 and 'Por vencer' in t.inner_text('#cnot') and 'Por vencer' in c.inner_text('#li') and 'Vencida' not in c.inner_text('#li'))
    V=b.new_context(viewport={'width':390,'height':800}).new_page(); V.add_init_script("const D0=Date.now;Date.now=()=>D0()-9e7"); V.goto('http://localhost:8198/celular/?prueba=1#'+l.split('#')[1]); w(1000); V.fill('#tx','Llegó tarde'); V.click('#en'); w(1500); V.close(); ok('una de hace más de un día no entra','Llegó tarde' not in t.inner_text('#cnot') and not ve(['casa',CA]).get('m')); w(52000); ok('se borra sola de la tablet','Por vencer' not in t.inner_text('#cnot') and len(LS('casa1n'))==n0-2); w(1500); ok('y del celular y la nube','Por vencer' not in c.inner_text('#li') and 'Por vencer' not in json.dumps(c.evaluate(ABRE,ve(['casa',CA,'e','l']))))
    c.reload(); w(2000); ok('se limpia la copia guardada en el celular','notas' not in c.evaluate(BD,False)); t.mouse.click(640,30); t.click('#n-casa')
    t.click('#c-cel'); ok('la tablet anota la copia','Última copia' in t.inner_text('#hoja')); t.click('#ce-x'); t.click('#ce-x'); w(500); ok('desconectar borra todo de la nube',ve(['casa',CA]) is None); c.fill('#tx','no'); c.click('#en'); w(1200); ok('desconectar corta',t.locator('.nt').count()==2); ok('sin errores '+str(E),not E)
finally: s.kill()
