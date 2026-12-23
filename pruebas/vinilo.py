# Sigue un disco simulado: segundo exacto, paso solo a la siguiente canción, y silencio que alinea el cambio.
import subprocess,time,wave,numpy as np
from playwright.sync_api import sync_playwright
sr=48000;t=np.arange(sr*14)/sr;k=t%.5;x=(.6*np.exp(-k*9)*np.sin(2*np.pi*90*k)+.1*np.sin(2*np.pi*440*t))*(t<11)
w=wave.open('/tmp/lado.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((x*32000).astype('<i2').tobytes());w.close()
s=subprocess.Popen(['python3','-m','http.server','8151','-d','web'],stdout=-3,stderr=-3);time.sleep(1)
M=open('pruebas/tableta.py').read().split("MOCK='''")[1].split("'''")[0]+"""Nat.oye=()=>true;st.mode='40';localStorage.setItem('casa1',JSON.stringify({ip:'192.168.0.7'}));
Nat.listen=id=>{LOG.push('LISTEN');setTimeout(()=>natCb(id,true,JSON.stringify({status:'success',result:{title:'Dos',artist:'Trío',album:'Álbum',timecode:'03:%s',apple_music:{durationInMillis:200000,trackNumber:2,url:'https://music.apple.com/us/album/algo/123456?i=22',artwork:{url:''}}}})),50)};
Nat.disco=(id,a)=>{LOG.push('DISCO '+a);natCb(id,true,JSON.stringify({results:[{wrapperType:'collection'},...[1,2,3,4].map(n=>({wrapperType:'track',kind:'song',discNumber:1,trackNumber:n,trackId:n*11,trackName:['Uno','Dos','Tres','Cuatro'][n-1],artistName:'Trío',trackTimeMillis:200000}))]}))};"""
T="[document.getElementById('ct1').textContent,document.getElementById('fu').textContent]"
try:
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--use-file-for-fake-audio-capture=/tmp/lado.wav','--autoplay-policy=no-user-gesture-required'])
    for tc,n in (('12','paso solo'),('08','silencio alinea')):
      g=b.new_page(viewport={'width':1280,'height':800}); g.on('pageerror',lambda e:print('ERR',e)); g.add_init_script(M%tc); g.goto('http://localhost:8151/'); t0=time.time(); a=None
      while time.time()-t0<17:
        c=g.evaluate(T)
        if c!=a: print(n,round(time.time()-t0,1),c); a=c
        g.wait_for_timeout(200)
      print('consultas:',g.evaluate("LOG.filter(x=>x=='LISTEN'||x.startsWith('DISCO'))")); g.screenshot(path='/tmp/a1.png'); g.close()
finally: s.kill()
