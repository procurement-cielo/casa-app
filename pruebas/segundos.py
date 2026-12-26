# Dial de segundos: calcula gramos e intensidad, respeta agua y molienda, el tope, y suelta el mando al girar la intensidad o hacer el café.
import subprocess,time,re
from playwright.sync_api import sync_playwright
s=subprocess.Popen(['python3','-m','http.server','8320','-d','web'],stdout=-3,stderr=-3);time.sleep(1)
M=open('pruebas/tableta.py').read().split("MOCK='''")[1].split("'''")[0]
def ok(n,c): print(('bien ' if c else 'MAL  ')+n,flush=True); assert c,n
try:
  with sync_playwright() as p:
    g=p.chromium.launch().new_page(viewport={'width':1138,'height':712}); g.set_default_timeout(6000); E=[]; g.on('pageerror',lambda e:E.append(str(e))); g.add_init_script(M); g.goto('http://localhost:8320/'); w=g.wait_for_timeout; w(1000); g.click('#n-cafe'); w(1200)
    n=lambda q:g.inner_text(q).split('\n')[0]; gr=lambda:float(n('#gr').split()[0].replace(',','.')); ra=lambda:float(n('#d-int .in').split(':')[1].replace(',','.')); va=lambda q:int(g.get_attribute(q,'aria-valuenow'))
    def pon(q,v):
      g.focus(q)
      while va(q)!=v:
        a=va(q); g.keyboard.press('ArrowRight' if a<v else 'ArrowLeft')
        if va(q)==a: break
    ok('empieza con la receta de siempre',va('#d-seg')==22 and abs(gr()-34.6)<.1 and ra()==15.4)
    pon('#d-seg',20); ok('20 s: %s g, 1:%s'%(gr(),ra()),abs(gr()-20*34.6/22)<.06 and abs(ra()-18*29.5735/(20*34.6/22))<.06 and '20 segundos' in g.inner_text('#sub')); g.screenshot(path='/tmp/s0.png')
    a=ra(); pon('#d-size',2); ok('menos agua, mismos segundos, más fuerte 1:%s'%ra(),va('#d-seg')==20 and ra()<a and 'cargado' in g.inner_text('#aviso')); pon('#d-size',4); pon('#d-mol',26); ok('molienda no medida: lo dice',va('#d-seg')==20 and 'aproximados' in g.inner_text('#sub')); pon('#d-mol',24)
    pon('#d-seg',12); ok('aguado, con la intensidad real 1:%s'%ra(),ra()>25 and 'aguado' in g.inner_text('#aviso')); pon('#d-seg',40); ok('no pasa del tope de la canasta: %s g'%gr(),gr()<=35 and 'tope' in g.inner_text('#aviso'))
    g.screenshot(path='/tmp/s1.png'); pon('#d-int',10); ok('al girar la intensidad, los segundos se calculan: %d'%va('#d-seg'),ra()==16 and va('#d-seg')==21 and not g.evaluate("JSON.parse(localStorage.casa1).segF"))
    b=g.locator('#d-seg').bounding_box(); X=b['x']+b['width']/2; Y=b['y']+b['height']/2; g.mouse.move(X,Y-40); g.mouse.down(); g.mouse.move(X+28,Y-28,steps=6); g.mouse.up(); ok('con el dedo: %d s'%va('#d-seg'),30<va('#d-seg')<=36 or va('#d-seg')==22)
    pon('#d-seg',20); g.click('#pes'); g.screenshot(path='/tmp/s2.png'); [g.click('#me') for _ in range(5)]; q=float(n('#gv').split()[0].replace(',','.')); g.click('#si'); w(200); ok('pesada: 20 s dan %s g'%gr(),abs(gr()-q)<.06 and va('#d-seg')==20)
    g.click('#pes'); [g.click('#ma') for _ in range(10)]; q2=float(n('#gv').split()[0].replace(',','.')); g.click('#si'); w(200); ok('segunda pesada: promedia %s'%gr(),q<gr()<q2); g.click('#pes'); ok('lista las pesadas','Pesadas anteriores' in g.inner_text('#hoja')); g.click('#pe-x'); w(200); ok('borra la última',abs(gr()-q)<.06)
    pon('#d-seg',19); z=gr(); g.click('#empezar'); ok('Preparar usa esos segundos','19 s' in g.inner_text('#hoja .big')); g.click('#si'); g.click('#si'); c=g.evaluate("JSON.parse(localStorage.casa1)"); ok('lo anota: %s g, 1:%s'%(c['brew']['g'],c['pend']['ratio']),abs(c['brew']['g']-z)<.11 and c['pend']['ratio']>17 and not c['segF']); ok('sin errores '+str(E),not E)
finally: s.kill()
