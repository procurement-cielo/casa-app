# Entrar a Spotify (PKCE), buscar, poner en el WiiM, cola, renovar sesión, y letras sincronizadas. Todo simulado, con texto inventado.
import subprocess,time,json
from playwright.sync_api import sync_playwright
s=subprocess.Popen(['python3','-m','http.server','8200','-d','web'],stdout=-3,stderr=-3);time.sleep(1)
M=open('pruebas/tableta.py').read().split("MOCK='''")[1].split("'''")[0]+"""if(!localStorage.getItem('casa1'))localStorage.setItem('casa1',JSON.stringify({ip:'192.168.0.7'}));
window.URLS=[];window.VU='';window.DEV=true;window.VENCE=false;window.PROMPT='';Object.assign(Nat,{entrar(u){URLS.push(u)},vuelta(){const v=VU;VU='';return v},abre(){return false}});const W0=Nat.wiim;Nat.wiim=(id,ip,c)=>c=='getStatusEx'?natCb(id,true,JSON.stringify({DeviceName:'Sala Amp'})):W0(id,ip,c);
window.REQ=[];window.fetch=async(u,o={})=>{u=String(u);REQ.push([o.method||'GET',u,String(o.body||''),(o.headers||{}).Authorization||'']);const R=(b,st=200)=>({ok:st<400,status:st,json:async()=>b});const T=n=>({name:'Canción '+n,uri:'spotify:track:'+n,artists:[{name:'<b>Grupo</b>'}],album:{images:[]}});
 if(u.includes('/api/token'))return R({access_token:'A'+REQ.length,refresh_token:'R'+REQ.length,expires_in:3600}); if(u.endsWith('/v1/me'))return R({id:'u1',display_name:'Prueba'});
 if(u.includes('api.spotify')&&VENCE&&(o.headers.Authorization=='Bearer '+VENCE))return R({error:{message:'expired'}},401);
 if(u.includes('/v1/search'))return R({tracks:{items:[T(1),null,T(2)]},albums:{items:[{name:'Álbum X',uri:'spotify:album:x',artists:[{name:'G'}],images:[]}]},playlists:{items:[null,{name:'Lista Y',uri:'spotify:playlist:y',owner:{display_name:'O'}}]},artists:{items:[]}});
 if(u.includes('/me/playlists'))return R({items:[{name:'Mía',uri:'spotify:playlist:m',owner:{display_name:'Yo'}}]}); if(u.includes('recently'))return R({items:[{track:T(5)},{track:T(5)}]}); if(u.includes('/me/albums'))return R({items:[]});
 if(u.includes('/devices'))return R({devices:DEV?[{id:'cel',name:'Celular'},{id:'amp',name:'Sala Amp'}]:[{id:'cel',name:'Celular'}]}); if(u.includes('/player/play')||u.includes('/queue'))return R(null,204);
 if(u.includes('lrclib')&&u.includes('/get'))return R({},404); if(u.includes('lrclib'))return R([{duration:200,syncedLyrics:'[00:58.00]Línea inventada uno\\n[01:03.00]Segunda <i>línea</i> falsa\\n[01:08.00]\\n[01:15.00]Fin de prueba',plainLyrics:'x'},{duration:90,syncedLyrics:'[00:01.00]mala'}]); return R({current:{temperature_2m:20,weather_code:0},hourly:{time:[],precipitation_probability:[]}})};"""
def ok(n,c): print(('bien ' if c else 'MAL  ')+n); assert c,n
try:
  with sync_playwright() as p:
    g=p.chromium.launch().new_page(viewport={'width':1280,'height':800}); g.set_default_timeout(7000); E=[]; g.on('pageerror',lambda e:E.append(str(e))); g.add_init_script(M); g.goto('http://localhost:8200/'); w=g.wait_for_timeout; ev=g.evaluate; w(400)
    g.click('#n-musica'); g.click('#m-bu'); g.click('#sp-en'); w(300); u=ev('URLS[0]'); ok('pide permiso con PKCE','client_id=7099211cdc7f4b318ae1bc07de0f9361' in u and 'code_challenge_method=S256' in u and 'redirect_uri=casa-pared-app%3A%2F%2Fspotify' in u)
    ev("VU='casa-pared-app://spotify?code=C&state=otro';spotifyVuelve()"); w(200); ok('rechaza una vuelta ajena',not any('api/token' in r[1] for r in ev('REQ')))
    st=u.split('state=')[1].split('&')[0]; ev(f"VU='casa-pared-app://spotify?code=C&state={st}';spotifyVuelve()"); w(700); ok('conectado','Prueba' in g.inner_text('#sp-cu') and 'Mía' in g.inner_text('#sp-l')); ok('manda el verificador',any('code_verifier=' in r[2] for r in ev('REQ')))
    g.fill('#sp-q','algo & más'); w(900); t=g.inner_text('#sp-l'); ok('busca',all(x in t for x in('Canción 2','Álbum X','Lista Y','<b>Grupo</b>')) and any('q=algo%20%26%20m' in r[1] for r in ev('REQ'))); g.screenshot(path='/tmp/sp1.png')
    g.click('[data-c]'); w(200); ok('cola',any('/queue?uri=spotify%3Atrack%3A1' in r[1] for r in ev('REQ'))); g.locator('.spf').nth(1).locator('button').first.click(); w(700); r=[x for x in ev('REQ') if '/player/play' in x[1]][-1]; ok('suena en el WiiM desde esa canción','device_id=amp' in r[1] and json.loads(r[2])=={'uris':['spotify:track:1','spotify:track:2'],'offset':{'position':1}})
    g.click('#n-musica'); g.click('#m-bu'); ev("VENCE=JSON.parse(localStorage.casa1).sp.cu[0].a"); g.fill('#sp-q','otra'); w(1000); ok('renueva la sesión sola','Canción 1' in g.inner_text('#sp-l') and any('grant_type=refresh_token' in x[2] for x in ev('REQ')))
    ev('DEV=false'); g.locator('.dgr button').first.click(); w(3400); ok('avisa si no ve el WiiM','no ve el WiiM' in g.inner_text('#hoja')); g.click('#no')
    # letras
    g.click('#n-musica'); g.click('#m-le'); w(1200); ok('letra correcta por duración',g.locator('#le-l p').count()==4 and 'uno' in g.inner_text('#le-l .ya')); A=time.time(); ev("st.curpos='62500'"); w(3800); ok('avanza sola',g.inner_text('#le-l .ya').startswith('Segunda <i>línea</i>')); ok('pinta palabra por palabra',1<=g.locator('#le-l .ya .on').count()<=3); g.screenshot(path='/tmp/le1.png'); c=ev("(()=>{const a=document.querySelector('#le-l .ya').getBoundingClientRect(),b=document.getElementById('lev').getBoundingClientRect();return (a.top+a.height/2-b.top)/b.height})()"); ok('línea centrada %.2f'%c,.36<c<.48)
    g.click('#le-p'); ok('ajuste guardado',ev("JSON.parse(localStorage.casa1).leA")==.25); g.click('#le-s'); g.click('#p-le'); ok('desde el cuadro',g.locator('#letra').is_visible()); ok('sin errores '+str(E),not E)
finally: s.kill()
