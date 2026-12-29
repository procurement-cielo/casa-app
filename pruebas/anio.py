# Fecha de la tele: siempre visible, con el año en que salió la canción.
import subprocess,time,json
from playwright.sync_api import sync_playwright
exec(open('pruebas/tele.py').read().split("M=open(")[0].split("s=subprocess")[1].split("\n",1)[1])
s=subprocess.Popen(['python3','-m','http.server','8398','-d','web'],stdout=-3,stderr=-3);time.sleep(1)
M=open('pruebas/tableta.py').read().split("MOCK='''")[1].split("'''")[0]
X="""window.TV=[];window.MB=[];window.CAE=0;Object.assign(Nat,{oye(){return true},tvAbre(){},tvFuera(){},tvClara(){return true},tvDi(id,j){TV.push(j);natCb(id,true,JSON.stringify(JSON.stringify({id:'',s:1})))}});localStorage.getItem('casa1')||localStorage.setItem('casa1',JSON.stringify({ip:'192.168.0.7',sp:{id:'7099211cdc7f4b318ae1bc07de0f9361',cu:[{n:'Uno',a:'X',r:'Y',t:9e15,e:9e15}],i:0}}));
const R0=o=>({ok:true,status:200,json:async()=>o,text:async()=>'',headers:{get:()=>null}});window.fetch=async(u,o)=>{u=String(u);if(u.includes('musicbrainz')){MB.push(u);if(CAE)throw new Error('red');const r=(t,a,f)=>({title:t,'artist-credit':[{name:a}],'first-release-date':f});return R0({recordings:[r('So What','Miles Davis','1997-03-25'),r('So What','Miles Davis','1959-08-17'),r('So What','Otro','1931'),r('So What Now','Miles Davis','1940'),r('So What (live)','Miles Davis','1960'),r('So What','Miles Davis','')]})}if(u.includes('/search'))return R0({tracks:{items:[{name:'So What (feat. X)',artists:[{name:'Miles Davis'}],album:{release_date:'2009-01-01'}}]}});return R0({items:[]})};"""
def ok(n,c): print(('bien ' if c else 'MAL  ')+n,flush=True); assert c,n
try:
  with sync_playwright() as p:
    b=p.chromium.launch(); E=[]
    v=b.new_page(viewport={'width':875,'height':656}); v.on('pageerror',lambda e:E.append(str(e))); v.route('**/iframe_api',lambda r:r.fulfill(body=YT,content_type='text/javascript')); v.goto('http://localhost:8398/video.html'); w=v.wait_for_timeout; T=lambda x,k='true':v.evaluate(f"tic('AAA',30,{k},{x})"); O=lambda:v.inner_text('#o3').replace('\n',' / ')
    w(600); T('{ch:5,vol:40,y:1959}'); T('{ch:5,vol:40,y:1959}'); w(2600); T('{ch:5,vol:40,y:1959}'); w(8500); T('{ch:5,vol:40,y:1959}'); v.evaluate('gT=1e15;fin()'); w(400); ok('sigue después de 7 s: '+O(),O().endswith('1959') and ('AM ' in O() or 'PM ' in O()) and v.inner_text('#o1')==''); v.screenshot(path='/tmp/an1.png')
    T('{ch:5,vol:60,y:1959}'); w(400); q=v.locator('#o3').bounding_box(); z=v.locator('#o5').bounding_box(); ok('el volumen no la tapa',O().endswith('1959') and z['y']+z['height']<=q['y']+2); v.screenshot(path='/tmp/an2.png'); T('{ch:5,vol:60}'); w(300); ok('sin año no inventa: '+O(),'1987' not in O() and O()[-1].isdigit() and len(O().split('/')[1].split())==2); T('{ch:5,vol:60,y:1959}','false'); w(500); ok('en pausa igual',O().endswith('1959'))
    g=b.new_page(viewport={'width':1138,'height':712}); g.on('pageerror',lambda e:E.append(str(e))); g.add_init_script(M+X); g.goto('http://localhost:8398/'); w=g.wait_for_timeout; ev=g.evaluate; w(3000)
    c="{t:'So What (feat. X) - 2009 Remaster',a:'Miles Davis, Otro'}"; ok('primero no sabe',ev(f'anioDe({c})')==0); w(400); ok('el más viejo: %s'%ev(f'anioDe({c})'),ev(f'anioDe({c})')==1959); n=ev('MB.length'); ev(f'anioDe({c})'); ok('no vuelve a preguntar',ev('MB.length')==n)
    g.click('#p-vid'); w(3000); ok('la tele lo recibe','"y":' in ev('TV')[-1]); ev("CAE=1;window.spApi=async()=>{throw 1};0"); ev("anioDe({t:'Otra',a:'Nadie'})"); w(300); ok('sin internet no queda anotado','nadie|otra' not in (ev('localStorage.casa1a') or '')); ok('sin errores '+str(E),not E)
finally: s.kill()
