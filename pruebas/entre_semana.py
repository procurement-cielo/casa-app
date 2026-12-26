# Corre una prueba como si fuera miércoles, para que las velas de Shabat no cambien la pantalla: python3 pruebas/entre_semana.py novedades
import sys,runpy,datetime
from playwright.sync_api import Browser,BrowserContext
d=(datetime.datetime.now().weekday()-2)%7
JS="(()=>{const D=Date,k=%d*864e5;class F extends D{constructor(...a){a.length?super(...a):super(D.now()-k)}static now(){return D.now()-k}};window.Date=F})()"%d
if d:
  for C in(Browser,BrowserContext):
    n='new_page'; o=getattr(C,n)
    def f(s,*a,_o=o,**k): p=_o(s,*a,**k); p.add_init_script(JS); return p
    setattr(C,n,f)
runpy.run_path(f'pruebas/{sys.argv[1]}.py',run_name='__main__')
