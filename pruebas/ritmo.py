# Bombo a 120 por minuto por un micrófono simulado: las líneas deben latir con él.
import subprocess,time,wave,numpy as np
from playwright.sync_api import sync_playwright
sr=48000;t=np.arange(sr*10)/sr;k=t%.5;x=.7*np.exp(-k*14)*np.sin(2*np.pi*(55+60*np.exp(-k*30))*k)+.04*np.sin(2*np.pi*880*t)*(t%2<1)
w=wave.open('/tmp/bombo.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((x*32000).astype('<i2').tobytes());w.close()
s=subprocess.Popen(['python3','-m','http.server','8150','-d','web'],stdout=-3,stderr=-3);time.sleep(1)
M=open('pruebas/tableta.py').read().split("MOCK='''")[1].split("'''")[0]+"Nat.oye=()=>true;localStorage.getItem('casa1')||localStorage.setItem('casa1',JSON.stringify({ip:'192.168.0.7'}));const G=navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices);window.MICS=[];navigator.mediaDevices.getUserMedia=async c=>{const s=await G(c);MICS.push(s);return s};"
AC="MICS.filter(s=>s.getTracks().some(t=>t.readyState=='live')).length"
def largo(g): return g.evaluate("(()=>{const c=document.getElementById('cv'),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let i=3;i<d.length;i+=16)n+=d[i];return n})()")
try:
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--use-file-for-fake-audio-capture=/tmp/bombo.wav','--autoplay-policy=no-user-gesture-required']); g=b.new_page(viewport={'width':1280,'height':800}); g.on('pageerror',lambda e:print('ERR',e)); g.add_init_script(M); g.goto('http://localhost:8150/'); g.wait_for_timeout(4000)
    print('micrófonos abiertos:',g.evaluate(AC)); L=[];T=[];t0=time.time()
    while time.time()-t0<8: L.append(largo(g));T.append(time.time()-t0)
    u=np.arange(0,8,.02);y=np.interp(u,T,L);y-=np.convolve(y,np.ones(75)/75,'same');f=np.abs(np.fft.rfft(y*np.hanning(len(y)),4096));q=np.fft.rfftfreq(4096,.02);z=(q>.7)&(q<5);print('muestras/s',round(len(L)/8),'pulso medido:',round(q[z][f[z].argmax()],2),'por segundo (esperado 2)'); g.screenshot(path='/tmp/r1.png')
    g.click('#n-cafe'); g.wait_for_timeout(1300); print('en Café:',g.evaluate(AC)); g.click('#n-cuadro'); g.wait_for_timeout(1500); print('de vuelta:',g.evaluate(AC)); g.evaluate("st.status='pause'"); g.wait_for_timeout(7500); print('en pausa:',g.evaluate(AC))
    g.evaluate("st.status='play';st.mode='40'"); g.wait_for_timeout(7500); print('vinilo:',g.evaluate(AC), g.evaluate("LOG.includes('LISTEN')")); g.screenshot(path='/tmp/r2.png'); g.mouse.click(640,60); g.click('#n-set'); g.click('#s-r'); g.wait_for_timeout(300); print('apagado en Ajustes:',g.evaluate(AC))
finally: s.kill()
