# Subwoofer SVS simulado: contesta partido en trozos de 20 bytes, como el real. Los mensajes se comparan con la referencia (pySVS).
import subprocess,time,json
from binascii import crc_hqx
from playwright.sync_api import sync_playwright
le=lambda n:n.to_bytes(2,'little')
def fr(t,d): f=b'\xaa'+t+le(len(d)+7)+d; return (f+le(crc_hqx(f,0))).hex()
def val(v): k=0 if v>=0 else 0xffff; return le(((int(10*abs(v))^k)+(k%2))&0xffff)
pone=lambda v:fr(b'\xf0\x1f',(4).to_bytes(4,'little')+le(0x2c)+le(2)+val(v)); lee=fr(b'\xf1\x1f',(4).to_bytes(4,'little')+le(0)+le(52))
s=subprocess.Popen(['python3','-m','http.server','8240','-d','web'],stdout=-3,stderr=-3);time.sleep(1)
MAC='AA:BB:CC:00:11:22'
M=open('pruebas/tableta.py').read().split("MOCK='''")[1].split("'''")[0]+"""if(!localStorage.getItem('casa1'))localStorage.setItem('casa1',JSON.stringify({ip:'192.168.0.7',idle:10}));window.SB={r:{},log:[],abre:true,on:false,svs:true};const R=(id,ok,t,ms=20)=>setTimeout(()=>natCb(id,ok,t),ms);Object.assign(Nat,{subPermiso(id){SB.log.push('permiso');R(id,true,'ok')},subBusca(id){SB.log.push('busca');R(id,true,JSON.stringify([{m:'11:22:33:44:55:66',n:'Tele',s:false},{m:'AA:BB:CC:00:11:22',n:'SUBPRUEBA',s:SB.svs}]))},subAbre(id,m){SB.log.push('abre '+m);SB.on=SB.abre;R(id,SB.abre,SB.abre?'ok':'El subwoofer no contesta.')},subCierra(){SB.on=false;SB.log.push('cierra')},subManda(id,h){SB.log.push(h);if(!SB.on)return R(id,false,'El subwoofer está desconectado.');R(id,true,'ok');SB.manda(h)}});"""
def ok(n,c): print(('bien ' if c else 'MAL  ')+n,flush=True); assert c,n
try:
  with sync_playwright() as p:
    b=p.chromium.launch()
    def resp(v): m=bytearray(52); m[0x2c:0x2e]=val(v); m[0x0a:0x0c]=val(80); return '0102'+fr(b'\xf2\x00',b'\0'*4+(4).to_bytes(4,'little')+le(0)+le(52)+bytes(m))
    SIM="SB.vol=-8;const RE="+json.dumps({str(v):resp(v) for v in range(-60,1)})+",PO="+json.dumps({pone(v):v for v in range(-60,1)})+",LE='"+lee+"';SB.manda=h=>{if(h===LE)setTimeout(()=>{const t=RE[SB.vol];for(let i=0;i<t.length;i+=40)subLlega(t.slice(i,i+40))},30);else if(h in PO)SB.vol=PO[h];else SB.raro=h};"
    class Vol:
      def __init__(s,g): s.g=g
      def __getitem__(s,i): return s.g.evaluate('SB.vol')
    def abre(extra=''):
      g=b.new_page(viewport={'width':1280,'height':800}); g.set_default_timeout(6000); g.on('pageerror',lambda e:E.append(str(e))); g.add_init_script(M+SIM+extra); g.goto('http://localhost:8240/'); g.wait_for_timeout(600); g.click('#n-musica'); g.wait_for_timeout(900); return g,Vol(g)
    E=[]; g,vol=abre(); w=g.wait_for_timeout; L=lambda:g.evaluate('SB.log'); g.click('#d-sub'); w(1200)
    ok('se conecta solo y lee -8',g.inner_text('#d-sub').split()==['-8dB','subwoofer'] or '-8' in g.inner_text('#d-sub')); ok('pide lo mismo que la referencia',L()==['permiso','busca','abre '+MAC,lee]); g.screenshot(path='/tmp/sub.png')
    c=g.locator('#d-sub').bounding_box(); g.focus('#d-sub'); [g.keyboard.press('ArrowLeft') for _ in range(4)]; w(1500); W=[x for x in L() if x.startswith('aaf01f')]; ok('manda el último valor (%d mensajes)'%len(W),W[-1]==pone(-12) and len(W)<=4 and vol[0]==-12); ok('confirma leyendo',L()[-1]==lee and '-12' in g.inner_text('#d-sub'))
    for v,k in ((-60,'ArrowLeft'),(0,'ArrowRight')):
      for _ in range(62): g.keyboard.press(k)
      w(1600); ok('ningún mensaje fuera de la referencia',g.evaluate('SB.raro||null') is None); ok('extremo %d'%v,vol[0]==v and [x for x in L() if x.startswith('aaf01f')][-1]==pone(v))
    z=g.locator('.bt').bounding_box(); cy=z['y']+17; g.mouse.move(z['x']+29,cy); g.mouse.down(); ok('tocarla no la mueve',vol[0]==0); g.mouse.move(z['x']+29,cy+60,steps=6); g.mouse.up(); w(1500); ok('se arrastra hacia abajo: %s'%vol[0],-25<vol[0]<-3); g.focus('#d-sub'); [g.keyboard.press('ArrowRight') for _ in range(30)]; w(1500)
    g.evaluate("SB.on=false;subCae()"); g.keyboard.press('ArrowLeft'); w(1800); ok('se reconecta si se cayó',vol[0]==-1 and L()[-1]==lee)
    ok('los dos a la vista',g.locator('#d-vol').is_visible() and g.locator('#d-sub').is_visible()); g.click('#n-cuadro'); w(900); g.evaluate("SB.log.length=0;SB.on=false;subCae()"); g.click('#n-musica'); w(1500); ok('la próxima vez se conecta solo al entrar',L()==['permiso','abre '+MAC,lee]); g.close()
    g,vol=abre('SB.svs=false;'); g.click('#d-sub'); w=g.wait_for_timeout; w(900); ok('si no se identifica, pregunta','SUBPRUEBA' in g.inner_text('#hoja')); g.click('text=SUBPRUEBA'); w(1200); ok('y conecta','-8' in g.inner_text('#d-sub')); g.close()
    g,vol=abre('SB.abre=false;'); g.click('#d-sub'); w=g.wait_for_timeout; w(900); ok('si falla, lo dice: '+g.inner_text('#toast'),'no contesta' in g.inner_text('#toast')); g.evaluate('SB.abre=true'); g.click('#d-sub'); w(1200); ok('reintenta al tocar','-8' in g.inner_text('#d-sub')); g.close()
    g,vol=abre('delete Nat.subAbre;'); ok('sin la app nueva no aparece',not g.locator('#d-sub').is_visible()); ok('sin errores '+str(E),not E)
finally: s.kill()
