import subprocess,time
from playwright.sync_api import sync_playwright
s=subprocess.Popen(['python3','-m','http.server','8124','-d','web'],stdout=-3,stderr=-3); time.sleep(1)
MOCK='''window.LOG=[];window.st={status:'play',mode:'31',vol:'30',mute:'0',curpos:'60000',totlen:'200000'};
window.Nat={haptic(){},hasVib(){return true},bright(v){LOG.push('b'+v)},hasKey(){return true},setKey(){},
wiim(id,ip,c){LOG.push(c);let r='OK';if(c=='getPlayerStatus')r=JSON.stringify(st);if(c=='getMetaInfo')r=JSON.stringify({metaData:{title:'Tema',artist:'<b>Banda</b>',album:'Disco','albumArtURI ':''}});if(c=='getPresetInfo')r=JSON.stringify({preset_num:1,preset_list:[{number:1,name:'Radio Café'}]});if(c.includes('line-in'))st.mode='40';setTimeout(()=>natCb(id,true,r),10)},
scan(id){setTimeout(()=>natCb(id,true,'192.168.0.7'),50)},listen(id){LOG.push('LISTEN');setTimeout(()=>natCb(id,true,JSON.stringify({status:'success',result:{title:'Cara A',artist:'Trío',album:'Vinilo Azul',apple_music:{artwork:{url:'https://x/{w}x{h}.jpg'}}}})),50)},ask(id){natCb(id,true,'{}')}};'''
try:
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream']); g=b.new_page(viewport={'width':1280,'height':800}); g.on('pageerror',lambda e:print('ERR',e)); g.add_init_script(MOCK); g.goto('http://localhost:8124/')
    g.click('#n-musica'); print(g.inner_text('#mavt')); g.click('#mavb'); g.wait_for_timeout(800); print(g.inner_text('#tt'),g.inner_text('#mb'))
    g.click('[data-m=line-in]'); g.wait_for_timeout(3500); print(g.inner_text('#tt'), g.evaluate("[...document.querySelectorAll('#cov2 img')].length"))
    d=g.locator('#d-vol').bounding_box();cx=d['x']+d['width']/2;cy=d['y']+d['height']/2
    g.mouse.move(cx,cy-90);g.mouse.down();g.mouse.move(cx+60,cy-70,steps=8);g.mouse.up();g.wait_for_timeout(200); print(g.evaluate("[...new Set(LOG)]"))
    g.click('#n-cafe'); g.evaluate("()=>{Nat.ask=(id,p,j)=>{LOG.push('J'+j.length);natCb(id,true,'ok {\"esCafe\":true,\"name\":\"Café Nuevo\",\"info\":\"lavado\",\"roast\":\"claro\",\"ground\":false}')}}")
    g.click('#foto'); g.wait_for_timeout(1500); g.screenshot(path='/tmp/cam.png'); g.click('#si'); g.wait_for_timeout(500); print(g.input_value('#f-n')); g.click('#si'); print(g.inner_text('#bolsa'),g.inner_text('#gr'),g.inner_text('#sub')); print(g.evaluate("LOG.slice(-1)"))
    g.click('#n-set'); g.fill('#s-w','Casa; R:S'); g.fill('#s-p','a\\b"c,1'); g.click('#no'); g.click('#n-cuadro'); g.wait_for_timeout(400); g.locator('#wifi').screenshot(path='/tmp/q1.png'); g.screenshot(path='/tmp/idle.png'); g.click('#wifi'); g.locator('#qrg').screenshot(path='/tmp/q2.png'); g.click('#no')
    g.evaluate("()=>{Nat.ask=(id,p,j)=>{natCb(id,true,'{\"esVino\":true,\"name\":\"Reserva <i>X</i>\",\"prod\":\"Bodega Uno\",\"year\":\"2020\",\"region\":\"Rioja, España\",\"grape\":\"Tempranillo\",\"type\":\"Tinto\"}')}}")
    g.click('#n-vinos'); g.click('#v-fo'); g.wait_for_timeout(1200); g.click('#si'); g.wait_for_timeout(400); assert g.input_value('#w-p')=='Bodega Uno'
    d=g.locator('#d-v0').bounding_box(); x=d['x']+d['width']/2; y=d['y']+d['height']/2; g.mouse.move(x-50,y+50); g.mouse.down(); g.mouse.move(x-60,y,steps=4); g.mouse.move(x,y-60,steps=4); g.mouse.move(x+55,y-25,steps=4); g.mouse.up(); g.fill('#w-o','Muy rico'); g.click('#w-a'); g.screenshot(path='/tmp/v1.png'); g.click('#si'); g.wait_for_timeout(200)
    print('vino:',g.inner_text('#vlis'),'|',g.inner_text('#vres')); assert g.locator('#vlis i').count()==0; g.click('.vino'); g.screenshot(path='/tmp/v2.png'); g.locator('.vqr').screenshot(path='/tmp/v3.png'); g.click('#no')
    g.reload(); g.click('#n-vinos'); assert g.locator('.vino').count()==1; g.click('.vino'); g.click('#ed'); g.click('#del'); g.click('#del'); assert g.locator('.vino').count()==0; print('vinos bien')
    g.reload(); g.wait_for_timeout(300); print(g.inner_text('#bn') or g.evaluate("document.getElementById('bn').textContent"))
finally: s.kill()
