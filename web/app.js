{
const $ = i => document.getElementById(i);
const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => '&#' + c.charCodeAt(0) + ';');
const N = window.Nat || null;               // puente nativo (solo en la app de la tablet)
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const fmt = (n, d = 1) => n.toFixed(d).replace('.', ',').replace(/,0$/, '');

/* ---------- Datos de los equipos ---------- */
// Guía Ninja CFN600: onzas por tamaño. La dosis es igual en los tres estilos.
// tope: cucharadas máximas de la guía x 7 g aprox.
const SIZES = [
  { n: 'Taza pequeña', m: 'Sm Cup', c: 8, r: 7, tope: 21 }, { n: 'Taza', m: 'Cup', c: 10, r: 8, tope: 21 },
  { n: 'Taza grande', m: 'XL Cup', c: 12, r: 10, tope: 35 }, { n: 'Termo', m: 'Travel', c: 15, r: 12, tope: 35 },
  { n: 'Termo grande', m: 'XL Travel', c: 18, r: 16, tope: 35 }, { n: '¼ de jarra', m: '1/4 Carafe', c: 28, r: 26, tope: 70 },
  { n: '½ jarra', m: '1/2 Carafe', c: 37, r: 33, tope: 98 }, { n: '¾ de jarra', m: '3/4 Carafe', c: 46, r: 41, tope: 98 },
  { n: 'Jarra llena', m: 'Full Carafe', c: 55, r: 47, tope: 98 }];
const STY = [['classic', 'Classic'], ['rich', 'Rich'], ['ice', 'Over Ice']];
const ML = 29.5735;

const base = {
  size: 4, style: 'classic', bag: 'b1', pend: null, log: [], ip: '', sound: true, autoId: true, ritmo: true, vib: 2, idle: 3,
  rates: { 24: 34.6 / 22 },                 // medido el 23 dic 2026: 22 s = 34,6 g
  bags: [
    { id: 'b1', name: 'La Cumbre Tarrazú', info: 'Red honey, Finca La Esmeralda', roast: 'medio', ground: false, ratio: 15.4, grind: 24 },
    { id: 'b2', name: 'La Cumbre Tarrazú', info: 'Red honey, Finca La Esmeralda', roast: 'medio', ground: true, ratio: 16, grind: 24 }]
};
let S = Object.assign({}, base);
try { S = Object.assign({}, base, JSON.parse(localStorage.getItem('casa1') || '{}')); } catch (e) { }
if (!S.bags.length) S.bags = base.bags;
const save = () => { try { localStorage.setItem('casa1', JSON.stringify(S)); } catch (e) { } };
let B = S.brew || null;
const bag = () => S.bags.find(b => b.id === S.bag) || S.bags[0];

/* ---------- Tacto y sonido ---------- */
let ac = null;
// Duración de cada pulso en ms: [marca del dial, botón o tope]. La potencia ya va al máximo; más largo se siente más fuerte.
const VIB = [['suave', 18, 32], ['media', 32, 60], ['fuerte', 50, 100], ['máxima', 75, 150]]; let vibHasta = 0;
const vibra = strong => {
  const v = VIB[S.vib] || VIB[2], ms = strong ? v[2] : v[1], t = performance.now(); if (!strong && t < vibHasta) return;   // al girar rápido, pulsos separados y no un zumbido
  vibHasta = t + ms + 22; if (N) N.haptic(ms); else if (navigator.vibrate) try { navigator.vibrate(ms); } catch (e) { }
};
const tick = strong => {
  vibra(strong);
  if (!S.sound) return;
  try {
    ac = ac || new (window.AudioContext || window.webkitAudioContext)(); if (ac.state === 'suspended') ac.resume();
    const o = ac.createOscillator(), g = ac.createGain(), t = ac.currentTime;
    o.type = 'triangle'; o.frequency.setValueAtTime(strong ? 900 : 1900, t); o.frequency.exponentialRampToValueAtTime(180, t + .018);
    g.gain.setValueAtTime(strong ? .16 : .07, t); g.gain.exponentialRampToValueAtTime(.0001, t + .03);
    o.connect(g).connect(ac.destination); o.start(t); o.stop(t + .035);
  } catch (e) { }
};
let tt; const toast = m => { $('toast').textContent = m; $('toast').hidden = false; clearTimeout(tt); tt = setTimeout(() => $('toast').hidden = true, 3800); };

/* ---------- Dial: gira por arrastre relativo, nunca salta ---------- */
const pol = (r, a) => [100 + r * Math.sin(a * Math.PI / 180), 100 - r * Math.cos(a * Math.PI / 180)];
function Dial(el, o) {
  const A = 135, n = Math.round((o.max - o.min) / o.step), ang = v => -A + 2 * A * (v - o.min) / (o.max - o.min);
  const T = Math.min(n, o.ticks || n); let t = '';
  for (let i = 0; i <= T; i++) { const a = -A + 2 * A * i / T, p = pol(90, a), q = pol(o.big ? 99 : 98, a); t += `<line x1="${p[0]}" y1="${p[1]}" x2="${q[0]}" y2="${q[1]}" stroke-width="${o.big ? 1.5 : 1.8}" stroke-linecap="round"/>`; }
  // La luz vive en las capas CSS y no gira; solo giran el moleteado y la marca
  el.innerHTML = `<i class="base"></i><svg viewBox="0 0 200 200" aria-hidden="true"><g class="tk">${t}</g><g class="pt"><circle cx="100" cy="100" r="77.5" fill="none" stroke="#4b4843" stroke-width="4.5" stroke-dasharray="${(487 / (o.big ? 300 : 200)).toFixed(4)}"/></g></svg><i class="tapa"></i><svg class="marca" viewBox="0 0 200 200" aria-hidden="true"><g class="pt"><line x1="100" y1="${o.big ? 33 : 34}" x2="100" y2="${o.big ? 44 : 47}" stroke="#ecd08e" stroke-width="${o.big ? 2.4 : 3.4}" stroke-linecap="round"/></g></svg><div class="in"></div>`;
  el.tabIndex = 0; el.setAttribute('role', 'slider'); el.setAttribute('aria-label', o.label); el.setAttribute('aria-valuemin', o.min); el.setAttribute('aria-valuemax', o.max);
  const lines = el.querySelectorAll('.tk line'), pts = el.querySelectorAll('.pt'), inn = el.querySelector('.in'); let v = o.min, acc = 0, last = null;
  const gira = a => pts.forEach(p => p.setAttribute('transform', `rotate(${a} 100 100)`));
  const draw = () => {
    const a = ang(v); gira(a);
    lines.forEach((l, i) => { const on = -A + 2 * A * i / T <= a + .5; l.setAttribute('stroke', on ? o.tint || '#d4ac62' : '#f3ead7'); l.setAttribute('opacity', on ? 1 : .35); });
    inn.innerHTML = o.html(v); el.setAttribute('aria-valuenow', v); el.setAttribute('aria-valuetext', inn.textContent);
  };
  const put = (x, user) => { x = clamp(o.min + Math.round((x - o.min) / o.step) * o.step, o.min, o.max); x = +x.toFixed(2); if (x === v) return; v = x; draw(); if (user) { tick(v === o.min || v === o.max); o.on(v); } };
  const at = e => { const r = el.getBoundingClientRect(); return Math.atan2(e.clientX - r.left - r.width / 2, -(e.clientY - r.top - r.height / 2)) * 180 / Math.PI; };
  el.addEventListener('pointerdown', e => { last = at(e); acc = v; try { el.setPointerCapture(e.pointerId); } catch (x) { } api.held = true; });
  el.addEventListener('pointermove', e => {
    if (last === null) return; const a = at(e); let d = a - last; if (d > 180) d -= 360; if (d < -180) d += 360; last = a;
    acc = clamp(acc + d / (2 * A) * (o.max - o.min), o.min, o.max); put(acc, true); gira(ang(v) + (ang(acc) - ang(v)) * .55);
  });
  const up = () => { if (last !== null) gira(ang(v)); last = null; api.held = false; }; el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up);
  el.addEventListener('keydown', e => { const k = { ArrowRight: 1, ArrowUp: 1, ArrowLeft: -1, ArrowDown: -1 }[e.key]; if (k) { e.preventDefault(); put(v + k * o.step, true); } });
  const api = { set: x => put(x, false), draw, held: false }; draw(); return api;
}

/* ---------- Receta ---------- */
const oz = (i = S.size) => S.style === 'rich' ? SIZES[i].r : SIZES[i].c;
const rate = g => { const ks = Object.keys(S.rates).map(Number); const k = ks.sort((a, b) => Math.abs(a - g) - Math.abs(b - g))[0]; return { v: S.rates[k], exact: k === g }; };
function receta() {
  const z = SIZES[S.size], b = bag(), want = z.c * ML / b.ratio, g = Math.min(want, z.tope), r = rate(b.grind);
  return { g, capped: want > z.tope + .05, sec: Math.round(g / r.v), exact: r.exact, z, b };
}
const cafe = {};
const dSize = Dial($('d-size'), Object.assign({ min: 0, max: 8, step: 1, big: 1, label: 'Tamaño', html: i => `<div class="t">${SIZES[i].n}</div><div class="num">${oz(i)}</div><div class="t">oz, ${Math.round(oz(i) * ML)} ml</div>`, on: v => { S.size = v; rCafe(); } }, cafe));
const dInt = Dial($('d-int'), Object.assign({ min: 0, max: 20, step: 1, label: 'Intensidad', html: i => `<div class="num">1:${fmt(18 - i * .2)}</div>`, on: v => { bag().ratio = +(18 - v * .2).toFixed(1); rCafe(); } }, cafe));
const dMol = Dial($('d-mol'), Object.assign({ min: 16, max: 32, step: 1, label: 'Molienda', html: v => `<div class="num">${v}</div>`, on: v => { bag().grind = v; rCafe(); } }, cafe));
$('estilos').innerHTML = STY.map(s => `<button data-s="${s[0]}">${s[1]}</button>`).join('');
$('estilos').onclick = e => { const s = e.target.dataset.s; if (s) { S.style = s; tick(1); rCafe(); } };
function rCafe() {
  const r = receta(), b = r.b; save();
  dSize.set(S.size); dSize.draw(); dInt.set(Math.round((18 - b.ratio) / .2)); dMol.set(b.grind);
  document.querySelectorAll('#estilos button').forEach(x => x.setAttribute('aria-pressed', x.dataset.s === S.style));
  $('bn').textContent = b.name; $('bi').textContent = [b.info, 'tueste ' + b.roast, b.ground ? 'molido' : 'en grano'].filter(Boolean).join(', ');
  $('gr').innerHTML = fmt(r.g) + ' <small>g de café</small>';
  $('sub').textContent = b.ground ? 'Ya viene molido: solo pesalo.' : `Molino en ${b.grind}, ${r.exact ? '' : 'cerca de '}${r.sec} segundos.`;
  $('aviso').textContent = [r.capped ? 'Es el tope de la canasta para este tamaño; más café puede rebalsar.' : '', S.style === 'ice' ? 'Llená el vaso con hielo antes de empezar.' : ''].filter(Boolean).join(' ');
  $('mw').style.visibility = b.ground ? 'hidden' : 'visible'; $('p-rate').hidden = !S.pend || !!B;
}

/* ---------- Hojas (diálogos) ---------- */
let onClose = null;
const hoja = (h, ancha) => { $('hoja').innerHTML = h; $('hoja').classList.toggle('ancha', !!ancha); $('ov').classList.add('on'); $('hoja').scrollTop = 0; };
const cerrar = () => { $('ov').classList.remove('on'); $('hoja').innerHTML = ''; if (onClose) { const f = onClose; onClose = null; f(); } };
$('ov').onclick = e => { if (e.target === $('ov')) cerrar(); };

function preparar(paso = 1, gramos) {
  const r = receta(), b = r.b; if (gramos == null) gramos = Math.round(r.g * 10) / 10;
  if (paso === 1) {
    hoja(`<h2>${b.ground ? 'Pesá el café' : 'Molé el café'}</h2><div class="big">${b.ground ? fmt(r.g) + ' g' : r.sec + ' s'}</div>
    <p>${b.ground ? 'Poné el recipiente en la balanza, tara, y serví.' : `Molino en ${b.grind}. Recipiente en la balanza, tara, y a moler hasta ${fmt(r.g)} g.`}</p>
    ${b.ground ? '' : `<p>¿Cuánto marcó la balanza?</p><div class="row"><button id="me">−</button><b id="gv" class="num" style="font-size:36px;min-width:130px;text-align:center"></b><button id="ma">+</button></div>`}
    <div class="row"><button id="no" class="x">Cancelar</button><button id="si" class="go x">Listo</button></div>`);
    if (!b.ground) { const sh = () => $('gv').textContent = fmt(gramos) + ' g'; sh(); const mv = d => () => { gramos = Math.max(1, Math.round((gramos + d) * 10) / 10); tick(); sh(); }; $('me').onclick = mv(-.1); $('ma').onclick = mv(.1); }
    $('no').onclick = cerrar;
    $('si').onclick = () => { tick(1); if (!b.ground && Math.abs(gramos - r.g) > .25) { S.rates[b.grind] = gramos / r.sec; save(); } preparar(2, gramos); };
  } else {
    hoja(`<h2>Ahora la Ninja</h2><p style="font-size:20px">Filtro #4, café en la canasta y agua suficiente en el tanque.</p>
    <div class="row"><div class="x"><p>Estilo</p><b class="num" style="font-size:34px">${STY.find(s => s[0] === S.style)[1]}</b></div><div class="x"><p>Dial</p><b class="num" style="font-size:34px;color:var(--mi)">${oz()} oz</b><p>${esc(r.z.m)}</p></div><div class="x"><p>Antigoteo</p><b class="num" style="font-size:34px">open</b></div></div>
    <p>Presioná START BREW en la máquina.</p><div class="row"><button id="no" class="x">Atrás</button><button id="si" class="go x">Ya está chorreando</button></div>`);
    $('no').onclick = () => preparar(1, gramos);
    $('si').onclick = () => { tick(1); S.pend = { t: Date.now(), bag: b.id, oz: oz(), style: S.style, g: gramos, grind: b.ground ? null : b.grind, ratio: b.ratio }; B = S.brew = { t: Date.now(), k: S.size + S.style, oz: oz(), g: gramos, name: b.name }; save(); cerrar(); rCafe(); reloj(); suena(tocando); ir('cuadro'); };
  }
}
function calificar() {
  const p = S.pend; if (!p) return; const b = S.bags.find(x => x.id === p.bag);
  hoja(`<h2>¿Cómo quedó el café?</h2><p>${esc(b ? b.name : 'Café')}, ${p.oz} oz con ${fmt(p.g)} g${p.grind ? ', molienda ' + p.grind : ''}.</p>
  <div class="row">${['En su punto', 'Amargo', 'Ácido', 'Aguado', 'Muy fuerte'].map((x, i) => `<button class="x ${i ? '' : 'go'}" data-r="${x}" style="min-height:76px">${x}</button>`).join('')}</div><button id="no">Después</button>`);
  $('no').onclick = cerrar;
  $('hoja').querySelectorAll('[data-r]').forEach(x => x.onclick = () => {
    const q = x.dataset.r; let m = 'Guardado. Repetimos esta receta.'; tick(1);
    if (b) {
      const mo = d => { b.grind = clamp(b.grind + d, 16, 32); }, ra = d => { b.ratio = +clamp(b.ratio + d, 14, 18).toFixed(1); };
      if (q === 'Amargo') { b.ground ? ra(.6) : mo(2); m = b.ground ? 'La próxima lleva un poco menos de café.' : `La próxima, más grueso: molienda ${b.grind}.`; }
      if (q === 'Ácido') { b.ground ? ra(-.6) : mo(-2); m = b.ground ? 'La próxima lleva un poco más de café.' : `La próxima, más fino: molienda ${b.grind}.`; }
      if (q === 'Aguado') { ra(-.8); m = 'La próxima lleva más café.'; }
      if (q === 'Muy fuerte') { ra(.8); m = 'La próxima lleva menos café.'; }
    }
    S.log.unshift(Object.assign({ q }, p)); S.log = S.log.slice(0, 60); S.pend = null; rCafe(); cerrar(); toast(m);
  });
}
$('empezar').onclick = () => { tick(1); preparar(); }; $('p-rate').onclick = e => { e.stopPropagation(); calificar(); };

function bolsas() {
  hoja(`<h2>Bolsas de café</h2>${S.bags.map(b => `<div class="li"><button data-b="${esc(b.id)}" aria-pressed="${b.id === S.bag}">${esc(b.name)}<br><small>${esc(b.info || 'Sin detalles')}, ${b.ground ? 'molido' : 'en grano'}</small></button><button data-e="${esc(b.id)}">Editar</button></div>`).join('')}
  ${S.log.length ? `<p>Últimos cafés</p><div>${S.log.slice(0, 6).map(l => `<p style="font-size:15px">${new Date(l.t).toLocaleDateString('es-CR', { day: 'numeric', month: 'short' })}: ${l.oz} oz, ${fmt(l.g)} g${l.grind ? ', molienda ' + l.grind : ''}. ${esc(l.q)}</p>`).join('')}</div>` : ''}
  <div class="row"><button id="no" class="x">Cerrar</button><button id="man" class="x">Agregar a mano</button><button id="fo" class="go x">Con foto</button></div>`);
  $('hoja').querySelectorAll('[data-b]').forEach(x => x.onclick = () => { S.bag = x.dataset.b; tick(1); cerrar(); rCafe(); });
  $('hoja').querySelectorAll('[data-e]').forEach(x => x.onclick = () => editar(S.bags.find(b => b.id === x.dataset.e)));
  $('no').onclick = cerrar; $('man').onclick = () => editar(); $('fo').onclick = fotoBolsa;
}
const nueva = d => { const ro = /clar|light/i.test(d.roast || '') ? 'claro' : /osc|dark/i.test(d.roast || '') ? 'oscuro' : 'medio'; return { name: d.name || '', info: d.info || '', roast: ro, ground: !!d.ground, ratio: { claro: 15.4, medio: 15.8, oscuro: 16.6 }[ro], grind: { claro: 22, medio: 24, oscuro: 26 }[ro] }; };
function editar(b) {
  const ex = b && b.id, d = b || nueva({});
  hoja(`<h2>${ex ? 'Editar bolsa' : 'Bolsa nueva'}</h2><label>Nombre<input id="f-n" maxlength="60" value="${esc(d.name)}"></label><label>Proceso, finca u origen<input id="f-i" maxlength="100" value="${esc(d.info)}"></label>
  <div class="row"><label class="x">Tueste<select id="f-r">${['claro', 'medio', 'oscuro'].map(x => `<option ${x === d.roast ? 'selected' : ''}>${x}</option>`).join('')}</select></label><label class="x">Viene<select id="f-g"><option value="0">en grano</option><option value="1" ${d.ground ? 'selected' : ''}>molido</option></select></label></div>
  <div class="row"><button id="no" class="x">Cancelar</button>${ex && S.bags.length > 1 ? '<button id="del" class="x">Borrar</button>' : ''}<button id="si" class="go x">Guardar</button></div>`);
  $('no').onclick = bolsas; if ($('del')) $('del').onclick = () => { S.bags = S.bags.filter(x => x.id !== b.id); if (S.bag === b.id) S.bag = S.bags[0].id; rCafe(); bolsas(); };
  $('si').onclick = () => {
    const name = $('f-n').value.trim(); if (!name) { $('f-n').focus(); return toast('Ponele un nombre a la bolsa.'); }
    const o = nueva({ name, info: $('f-i').value.trim(), roast: $('f-r').value, ground: $('f-g').value === '1' });
    if (ex) { if (o.roast === b.roast) { o.ratio = b.ratio; o.grind = b.grind; } Object.assign(b, o); S.bag = b.id; } else { o.id = 'b' + Date.now(); S.bags.unshift(o); S.bag = o.id; }
    tick(1); cerrar(); rCafe(); ir('cafe');
  };
}
$('bolsa').onclick = bolsas;

/* ---------- Puente: llamadas asíncronas ---------- */
let cid = 0; const wait = {};
window.natCb = (id, ok, txt) => { const w = wait[id]; delete wait[id]; if (w) ok ? w[0](txt) : w[1](new Error(txt)); };
const call = (m, ...a) => new Promise((ok, no) => { if (!N) return no(new Error('sin app')); const id = 'c' + (++cid); wait[id] = [ok, no]; N[m](id, ...a); });

/* ---------- Cámara ---------- */
const chico = (src, w, h) => { const k = Math.min(1, 1400 / Math.max(w, h)), c = document.createElement('canvas'); c.width = w * k; c.height = h * k; c.getContext('2d').drawImage(src, 0, 0, c.width, c.height); return c; };
function camara(titulo, listo) {
  let st = null, cara = N ? 'user' : 'environment', vivo = true;
  hoja(`<h2>${titulo}</h2><div id="cam"><video id="vid" playsinline muted autoplay></video></div><p id="cm">Acercala hasta que se lea bien el texto.</p>
  <div class="row"><button id="no" class="x">Cancelar</button><button id="vol" class="x">Girar cámara</button><button id="arch" class="x">Elegir foto</button><button id="si" class="go x">Tomar foto</button></div><input type="file" id="fi" accept="image/*" hidden>`);
  if (N) $('arch').hidden = true;
  const parar = () => { if (st) st.getTracks().forEach(t => t.stop()); st = null; };
  const abrir = async () => {
    parar();
    try { const s = await navigator.mediaDevices.getUserMedia({ video: { facingMode: cara, width: { ideal: 1920 }, height: { ideal: 1080 } } }); if (!vivo) return s.getTracks().forEach(t => t.stop()); st = s; $('vid').srcObject = s; $('vid').style.transform = cara === 'user' ? 'scaleX(-1)' : ''; }
    catch (e) { if (!vivo) return; $('cam').style.display = 'none'; $('si').hidden = $('vol').hidden = true; $('cm').textContent = N ? 'No pude abrir la cámara. Revisá el permiso de Cámara de la app.' : 'La cámara en vivo no está disponible aquí. Elegí o tomá una foto.'; $('arch').classList.add('go'); }
  };
  onClose = () => { vivo = false; parar(); }; $('no').onclick = cerrar;
  $('vol').onclick = () => { cara = cara === 'user' ? 'environment' : 'user'; abrir(); };
  const fin = c => { tick(1); cerrar(); listo(c); };
  $('si').onclick = () => { const v = $('vid'); if (v.videoWidth) fin(chico(v, v.videoWidth, v.videoHeight)); };
  $('arch').onclick = () => $('fi').click();
  $('fi').onchange = () => { const f = $('fi').files[0]; if (!f) return; const im = new Image(), u = URL.createObjectURL(f); im.onload = () => { fin(chico(im, im.naturalWidth, im.naturalHeight)); URL.revokeObjectURL(u); }; im.onerror = () => toast('No pude abrir esa foto.'); im.src = u; };
  abrir();
}
async function claude(prompt, cv) {
  let t;
  if (N) t = await call('ask', prompt, cv.toDataURL('image/jpeg', .85).split(',')[1]);
  else {
    const s = window.claude && window.claude.use ? await window.claude.use('sample') : null; if (!s) throw new Error('Leer fotos no está disponible aquí.');
    const bl = await new Promise(r => cv.toBlob(r, 'image/jpeg', .85)); t = (await s(prompt, { images: [bl], cache: false })).text;
  }
  const m = t.match(/\{[\s\S]*\}/); if (!m) throw new Error('No entendí la foto. Probá con más luz.'); return JSON.parse(m[0]);
}
function fotoBolsa() {
  if (N && !N.hasKey('claude')) { hoja(`<h2>Falta la clave de Claude</h2><p>Para leer bolsas con la cámara, la app usa la API de Claude. Podés poner la clave en Ajustes o agregar la bolsa a mano.</p><div class="row"><button id="no" class="x">A mano</button><button id="si" class="go x">Ir a Ajustes</button></div>`); $('no').onclick = () => editar(); $('si').onclick = ajustes; return; }
  camara('Mostrá la bolsa', async cv => {
    hoja('<h2>Leyendo la bolsa…</h2><p>Tarda unos segundos.</p>');
    try {
      const d = await claude('Esta es una foto de una bolsa de café. Leé solo lo que se ve; no inventés. Respondé únicamente con JSON: {"esCafe":true/false,"name":"marca y origen, corto","info":"proceso, finca, variedad, corto, en español","roast":"claro|medio|oscuro o vacío","ground":true si dice molido/ground, false si dice grano/whole bean}', cv);
      if (!d.esCafe) throw new Error('No veo una bolsa de café en la foto.');
      const b = nueva({ name: String(d.name || '').slice(0, 60), info: String(d.info || '').slice(0, 100), roast: String(d.roast || ''), ground: d.ground === true });
      const ya = S.bags.find(x => x.name.toLowerCase() === b.name.toLowerCase() && x.ground === b.ground);
      if (ya) { S.bag = ya.id; cerrar(); rCafe(); ir('cafe'); toast('Ya la conocía: uso tu receta guardada.'); } else { editar(b); }
    } catch (e) { hoja(`<h2>No se pudo leer</h2><p>${esc(e.message || 'Hubo un problema.')}</p><div class="row"><button id="no" class="x">A mano</button><button id="si" class="go x">Otra foto</button></div>`); $('no').onclick = () => editar(); $('si').onclick = fotoBolsa; }
  });
}
$('foto').onclick = fotoBolsa;

/* ---------- Música ---------- */
let M = { on: false, st: 'pause', mode: 0, vol: 30, mute: false, title: '', artist: '', album: '', art: '', pos: 0, len: 0 }, V = null, demo = !N, fail = 0, presets = [], volT = 0, volHold = 0, listening = false, lastListen = 0, misses = 0;

const vinilo = () => M.mode === 40;
const wi = c => demo ? Promise.resolve('OK') : call('wiim', S.ip, c);
const cmd = async c => { try { await wi('setPlayerCmd:' + c); setTimeout(poll, 350); } catch (e) { toast('El WiiM no respondió.'); } };
const dVol = Dial($('d-vol'), { min: 0, max: 100, step: 1, ticks: 100, big: 1, label: 'Volumen', tint: '#d4ac62', html: v => `<div class="num">${v}</div><div>volumen</div>`, on: v => {
  M.vol = v; volHold = Date.now(); clearTimeout(volT); volT = setTimeout(() => wi('setPlayerCmd:vol:' + v).catch(() => toast('El WiiM no respondió.')), 90); } });
const LP = '<svg viewBox="0 0 200 200"><rect width="200" height="200" fill="#211f1c"/><g class="G"><circle cx="100" cy="100" r="92" fill="#121110"/><g fill="none" stroke="#3a3733"><circle cx="100" cy="100" r="82"/><circle cx="100" cy="100" r="73"/><circle cx="100" cy="100" r="64"/><circle cx="100" cy="100" r="55"/><circle cx="100" cy="100" r="46"/></g><circle cx="100" cy="100" r="32" fill="#d4ac62"/><path d="M100 68A32 32 0 0 1 100 132Z" fill="#cf7f45"/><circle cx="100" cy="100" r="4" fill="#191816"/></g></svg>';
const uri = s => 'data:image/svg+xml,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">' + s + '</svg>');
const ART1 = uri('<rect width="200" height="200" fill="#c79a4e"/><path d="M0 120A100 100 0 0 1 200 120V200H0Z" fill="#2a2018"/><circle cx="100" cy="86" r="42" fill="#f3ead7"/><path d="M100 44A42 42 0 0 1 100 128Z" fill="#cf7f45"/><path d="M0 160Q50 130 100 160T200 160V200H0Z" fill="#d4ac62"/>');
const ART2 = uri('<rect width="200" height="200" fill="#d4ac62"/><path d="M0 0H100V100A100 100 0 0 1 0 0Z" fill="#cf7f45"/><path d="M200 200H100V100A100 100 0 0 1 200 200Z" fill="#4a3220"/><circle cx="150" cy="50" r="34" fill="#f3ead7"/><circle cx="50" cy="150" r="34" fill="#2a2018"/>');
let artKey = '';
function rMus() {
  const v = vinilo(), t = v ? (V ? V.title || V.album : 'Vinilo') : M.title || (M.on ? 'Nada sonando' : 'Sin conexión'), a = v ? (V ? [V.artist, V.title ? V.album : ''].filter(Boolean).join(', ') : listening ? 'Escuchando el disco…' : 'Tornamesa') : [M.artist, M.album].filter(Boolean).join(', '), art = v ? (V && V.art) || '' : M.art, play = M.st === 'play' || M.st === 'loading';
  $('ct1').textContent = $('ct2').textContent = t; $('ca1').textContent = $('ca2').textContent = a;
  const k = art + play; if (k !== artKey) { artKey = k; ['cov1', 'cov2'].forEach(i => { const c = $(i); c.innerHTML = play ? LP.replace('class="G"', 'class="gira"') : LP; if (/^(https?:|data:image)/.test(art)) { const im = new Image(); im.alt = ''; im.onerror = () => im.remove(); im.src = art; c.appendChild(im); } }); }
  document.querySelectorAll('.pp').forEach(x => x.setAttribute('d', play ? 'M6 5h4v14H6zM14 5h4v14h-4z' : 'M7 4v16l13-8z')); $('fu').textContent = v ? 'Vinilo' + (V && V.lista ? `, canción ${V.i + 1} de ${V.lista.length}` : '') : M.mode === 31 ? 'Spotify' : 'Música'; $('p-next').hidden = v; document.body.style.setProperty('--mu', v ? 'var(--vi)' : 'var(--sp)'); $('cov1').classList.toggle('gira', v && play); suena(play);
  const largo = v ? (V && V.at && V.len) || 0 : M.len, va = v ? vPos() : M.pos; $('pr').style.visibility = largo > 0 ? 'visible' : 'hidden'; $('pr').style.pointerEvents = v ? 'none' : ''; $('pr').querySelector('b').style.width = (largo ? clamp(va / largo * 100, 0, 100) : 0) + '%';
  if (!dVol.held && Date.now() - volHold > 2500) dVol.set(M.vol); $('mute').setAttribute('aria-pressed', M.mute); $('mute').textContent = M.mute ? 'Quitar silencio' : 'Silenciar';
  $('prev').disabled = $('next').disabled = v; $('prev').style.opacity = $('next').style.opacity = v ? .3 : 1;
  $('mavi').hidden = M.on; $('mavt').textContent = S.ip ? 'No encuentro el WiiM en ' + S.ip + '.' : 'Todavía no está conectado al WiiM.'; $('mavb').hidden = demo;
  $('mb').querySelectorAll('[data-m]').forEach(b => b.setAttribute('aria-pressed', (b.dataset.m === 'line-in') === v && M.on)); $('mb').querySelectorAll('.vin').forEach(b => b.hidden = !v);
}
function rBar() {
  $('mb').innerHTML = `<button data-m="wifi">Spotify y Wi-Fi</button><button data-m="line-in">Vinilo</button><button class="vin" id="oir">Reconocer disco</button><button class="vin" id="car">Foto de la carátula</button>${presets.length ? '<hr>' : ''}${presets.map(p => `<button data-p="${+p.number}">${esc(p.name || 'Favorito ' + p.number)}</button>`).join('')}`;
  $('oir').onclick = () => escuchar(true); $('car').onclick = () => camara('Mostrá la carátula', async cv => {
    const k = Math.min(cv.width, cv.height), c = document.createElement('canvas'); c.width = c.height = 700; c.getContext('2d').drawImage(cv, (cv.width - k) / 2, (cv.height - k) / 2, k, k, 0, 0, 700, 700);
    V = { art: c.toDataURL('image/jpeg', .85), album: 'Vinilo', artist: '', title: '', foto: true }; rMus();
    if (N && !N.hasKey('claude')) return;
    try { const d = await claude('Foto de la carátula de un disco. Respondé solo JSON {"album":"","artist":""} con el álbum y artista que se lean o reconozcás; vacío si no estás seguro.', cv); if (V && V.foto) { V.album = d.album || 'Vinilo'; V.artist = d.artist || ''; rMus(); } } catch (e) { toast('Uso la foto, pero no pude identificar el disco.'); }
  });
}
$('mb').addEventListener('click', async e => {
  const b = e.target.closest('button'); if (!b) return; tick(1);
  if (b.dataset.p) { try { await wi('MCUKeyShortClick:' + b.dataset.p); setTimeout(poll, 1200); } catch (x) { toast('El WiiM no respondió.'); } }
  if (b.dataset.m) {
    if (demo) { M.mode = b.dataset.m === 'wifi' ? 31 : 40; if (vinilo()) V = null; return rMus(); }
    try { if (b.dataset.m === 'line-in' && !vinilo() && M.st === 'play') await wi('setPlayerCmd:pause'); await wi('setPlayerCmd:switchmode:' + b.dataset.m); setTimeout(poll, 900); toast(b.dataset.m === 'wifi' ? 'Listo. En Spotify elegí el WiiM.' : 'Listo. Bajá la aguja.'); } catch (x) { toast('El WiiM no respondió.'); }
  }
});
const toggle = () => { tick(1); if (demo) { M.st = M.st === 'play' ? 'pause' : 'play'; return rMus(); } if (!M.on) return ir('musica'); cmd('onepause'); };
$('play').onclick = toggle; $('p-play').onclick = toggle; $('p-next').onclick = () => { tick(); cmd('next'); };
$('prev').onclick = () => { tick(); cmd('prev'); }; $('next').onclick = () => { tick(); cmd('next'); };
$('mute').onclick = () => { tick(1); M.mute = !M.mute; rMus(); cmd('mute:' + (M.mute ? 1 : 0)); };
$('pr').onclick = e => { const r = $('pr').getBoundingClientRect(); M.pos = M.len * clamp((e.clientX - r.left) / r.width, 0, 1); tick(); rMus(); cmd('seek:' + Math.round(M.pos / 1000)); };

const un = s => (!s || /^(unknown|un_?known|null)$/i.test(s)) ? '' : s;
let polling = false;
async function poll() {
  if (demo || !S.ip || polling) return rMus(); polling = true;
  try {
    const p = JSON.parse(await wi('getPlayerStatus')), was = M.mode; fail = 0;
    M.on = true; M.st = p.status === 'none' ? 'stop' : p.status; M.mode = +p.mode; M.vol = +p.vol; M.mute = p.mute === '1' || p.mute === 1; M.pos = +p.curpos || 0; M.len = +p.totlen || 0;
    if (M.mode === 40 && was !== 40) { V = null; lastListen = 0; misses = 0; lado = { t0: Date.now(), fin: false }; }
    if (!vinilo()) { try { const o = JSON.parse(await wi('getMetaInfo')).metaData || {}, m = {}; Object.keys(o).forEach(k => m[k.trim()] = o[k]); M.title = un(m.title); M.artist = un(m.artist); M.album = un(m.album); M.art = un(m.albumArtURI); } catch (e) { } }
    if (!presets.length && !poll.p) { poll.p = 1; try { presets = (JSON.parse(await wi('getPresetInfo')).preset_list || []).slice(0, 12); rBar(); } catch (e) { } }
    // Vinilo: escucha al inicio, cuando no sabe qué sigue, y confirma cada 10 min; tras 3 fallos seguidos, solo a pedido
    if (vinilo() && S.autoId && N.hasKey('audd') && !lado.fin && misses < 3 && M.st === 'play' && Date.now() - lastListen > (!V || !V.at ? 45000 : V.pide ? 12000 : 600000)) escuchar(false);
  } catch (e) { if (++fail > 2) M.on = false; } finally { polling = false; rMus(); }
}
/* Seguir el disco: con el segundo exacto y la lista del álbum, la app sabe qué suena sin volver a consultar */
let lado = { t0: Date.now(), fin: false }; const listas = {};
const vPos = () => V && V.at ? V.p + (Date.now() - V.at) / 1000 : 0;
async function ponLista(v, id, cancion) {
  try {
    const l = listas[id] || (listas[id] = JSON.parse(await call('disco', id)).results.filter(x => x.wrapperType === 'track' && x.kind === 'song' && x.trackTimeMillis).sort((a, b) => a.discNumber - b.discNumber || a.trackNumber - b.trackNumber).map(x => ({ id: String(x.trackId), t: x.trackName, a: x.artistName, len: x.trackTimeMillis / 1000 })));
    let i = l.findIndex(x => x.id === cancion); if (i < 0) i = l.findIndex(x => x.t.toLowerCase() === String(v.title).toLowerCase()); if (V === v && i >= 0) { v.lista = l; v.i = i; v.len = l[i].len; rMus(); }
  } catch (e) { }
}
function siguiente(p) { const x = V.lista && V.lista[V.i + 1]; if (!x) return false; V = Object.assign({}, V, { i: V.i + 1, n: V.i + 2, title: x.t, artist: x.a, len: x.len, p, at: Date.now() }); rMus(); return true; }
function huecoVinilo(seg) {                       // hubo silencio y volvió la música
  if (!vinilo()) return; if (seg > 15) { lado = { t0: Date.now(), fin: false }; misses = 0; if (V) V.pide = true; return; }   // otro lado u otro disco
  if (!V || !V.at) return; const falta = V.len - vPos();
  if (V.lista && falta < 15 && falta > -5) siguiente(0); else if (V.lista && vPos() < 15) { V.p = 0; V.at = Date.now(); } else V.pide = true;
}
function sigueVinilo() {
  if (!vinilo() || !V || !V.len || lado.fin || M.st !== 'play') return; const p = vPos(); if (p > V.len + 2 && !siguiente(p - V.len) && p > V.len + 8) V.pide = true; if (act !== 'cafe') rMus();
}
/** Avance en el lado y dónde empieza cada canción, de 0 (borde) a 1 (centro). Los lados se estiman partiendo el álbum en mitades. */
function avance() {
  if (V && V.lista) {
    const l = V.lista, T = l.reduce((a, x) => a + x.len, 0), n = T <= 3120 ? 2 : Math.ceil(T / 1380); let c = 0, k = 0, ini = 0, aqui = 0, li = 0; const cor = [];
    for (let i = 0; i < l.length; i++) { if (i && k < n - 1 && c + l[i].len / 2 > T * (k + 1) / n) { k++; ini = c; } cor.push([k, c - ini]); if (i === V.i) { aqui = c - ini; li = k; } c += l[i].len; }
    const S0 = Math.max(1320, T / n); return { f: clamp((aqui + Math.min(vPos(), V.len)) / S0, 0, 1), cortes: cor.filter(x => x[0] === li && x[1]).map(x => x[1] / S0) };
  }
  return { f: clamp((Date.now() - lado.t0) / 1320000, 0, 1), cortes: [] };
}
async function escuchar(manual) {
  if (demo) return toast('En la tablet, aquí escucha el disco con el micrófono.');
  if (!N.hasKey('audd')) return manual && (toast('Falta la clave de AudD en Ajustes. También podés usar la foto.'));
  if (listening) return; listening = true; lastListen = Date.now(); rMus(); oido.pausa = true; callaOido();   // el reconocimiento usa el micrófono solo
  try {
    const r = JSON.parse(await call('listen')), s = r.result; if (r.status !== 'success') throw new Error((r.error && r.error.error_message) || 'AudD no respondió.');
    if (!s) { misses++; if (manual) toast('No reconocí este disco. Probá en otra parte de la canción.'); }
    else { misses = 0; let art = ''; const am = s.apple_music || {}, sp = s.spotify || {}, tc = String(s.timecode || '0').split(':').reduce((a, b) => a * 60 + (+b || 0), 0), foto = V && V.foto; if (s.apple_music && s.apple_music.artwork) art = s.apple_music.artwork.url.replace('{w}', 1000).replace('{h}', 1000); else if (s.spotify && s.spotify.album && s.spotify.album.images[0]) art = s.spotify.album.images[0].url; V = { title: s.title, artist: s.artist, album: s.album, art: foto ? V.art : art, foto, p: tc, at: lastListen, len: (am.durationInMillis || sp.duration_ms || 0) / 1000, n: am.trackNumber || sp.track_number || 0, visto: Date.now() };
      const u = String(am.url || '').match(/\/album\/[^?]*?(\d+)(?:\?.*?\bi=(\d+))?/); if (u && N.disco) ponLista(V, u[1], u[2]); }
  } catch (e) { misses++; if (manual) toast(e.message); } finally { listening = false; oido.pausa = false; atiende(); if (manual) misses = 0; rMus(); }
}
async function buscar() {
  toast('Buscando el WiiM en la red…'); try { S.ip = await call('scan'); save(); poll.p = 0; await poll(); toast('WiiM conectado en ' + S.ip); if ($('s-ip')) $('s-ip').value = S.ip; } catch (e) { toast(e.message); }
}
$('mavb').onclick = buscar; rBar();

/* ---------- Vinos: bitácora propia, guardada en la tablet ---------- */
const VT = ['Tinto', 'Blanco', 'Rosado', 'Espumante', 'Dulce'];
const quienes = () => { const n = ((window.CASA && window.CASA.nombres) || '').split(' y ').filter(Boolean); return n.length === 2 ? n : ['Nota 1', 'Nota 2']; };
let W = [], vf = 'Todos', vo = 'nuevos';
try { W = JSON.parse(localStorage.getItem('casa1v') || '[]'); } catch (e) { }
if (demo && !W.length) W = [
  { id: 'e1', t: Date.now() - 864e5, name: 'Tinto de ejemplo', prod: 'Bodega de ejemplo', year: '2021', region: 'Mendoza, Argentina', grape: 'Malbec', type: 'Tinto', price: '9 500', note: 'Ejemplo: ciruela, suave, perfecto con carne.', again: true, r: [4.2, 3.9] },
  { id: 'e2', t: Date.now() - 6 * 864e5, name: 'Blanco de ejemplo', prod: 'Viña de ejemplo', year: '2023', region: 'Rías Baixas, España', grape: 'Albariño', type: 'Blanco', price: '', note: '', again: false, r: [3.6, 4.4] },
  { id: 'e3', t: Date.now() - 12 * 864e5, name: 'Rosado de ejemplo', prod: 'Casa de ejemplo', year: '2024', region: 'Provenza, Francia', grape: 'Garnacha', type: 'Rosado', price: '', note: '', again: false, r: [3.1, null] }];
const saveV = () => { try { localStorage.setItem('casa1v', JSON.stringify(W)); return true; } catch (e) { toast('No queda espacio en la tablet. Borren algún vino viejo.'); return false; } };
const prom = v => { const x = (v.r || []).filter(n => n > 0); return x.length ? x.reduce((a, b) => a + b, 0) / x.length : 0; };
const VC = { Tinto: '#7a1f33', Blanco: '#d9c27a', Rosado: '#d98c86', Espumante: '#e6d6a4', Dulce: '#b9772f' };
const botella = t => `<svg viewBox="0 0 200 250"><rect width="200" height="250" fill="#14110d"/><path d="M88 30h24v58c0 14 18 20 18 44v96H70v-96c0-24 18-30 18-44z" fill="${VC[t] || VC.Tinto}"/><path d="M88 30h24v26H88z" fill="#d4ac62"/><rect x="70" y="150" width="60" height="50" fill="#f3ead7"/><path d="M82 168h36M88 180h24" stroke="#a4977f" stroke-width="3"/></svg>`;
const vfoto = v => /^data:image\/jpeg/.test(v.img || '') ? `<img alt="" src="${esc(v.img)}">` : botella(v.type);
const vivino = v => 'https://www.vivino.com/search/wines?q=' + encodeURIComponent([v.prod, v.name, v.year].filter(Boolean).join(' '));
function rVinos() {
  const L = W.filter(v => vf === 'Todos' || (vf === 'Repetir' ? v.again : v.type === vf)).sort(vo === 'nuevos' ? (a, b) => b.t - a.t : (a, b) => prom(b) - prom(a) || b.t - a.t);
  $('v-ord').textContent = vo === 'nuevos' ? 'Orden: recientes' : 'Orden: mejores';
  const top = W.slice().sort((a, b) => prom(b) - prom(a))[0]; $('vres').textContent = W.length ? `${W.length} ${W.length === 1 ? 'vino probado' : 'vinos probados'}.${top && prom(top) ? ` El favorito: ${top.name}, ${fmt(prom(top))}.` : ''}` : '';
  $('vfil').innerHTML = ['Todos', 'Repetir'].concat(VT.filter(t => W.some(v => v.type === t))).map(t => `<button data-f="${t}" aria-pressed="${t === vf}">${t}</button>`).join(''); $('vfil').hidden = !W.length;
  $('vlis').innerHTML = L.length ? L.map(v => `<button class="vino" data-v="${esc(v.id)}"><div class="vfo">${vfoto(v)}${prom(v) ? `<span class="vno">${fmt(prom(v))}</span>` : ''}</div><b>${esc(v.name)}${v.year ? ' ' + esc(v.year) : ''}</b><small>${esc(v.region || v.prod || v.type)}</small></button>`).join('') : `<div id="vvac">${W.length ? 'No hay vinos en este filtro.' : 'Todavía no hay vinos. Muestren una etiqueta a la cámara para registrar el primero.'}</div>`;
}
$('vfil').onclick = e => { const f = e.target.dataset.f; if (f) { vf = f; tick(); rVinos(); } };
$('v-ord').onclick = () => { vo = vo === 'nuevos' ? 'mejores' : 'nuevos'; tick(); rVinos(); };
$('vlis').onclick = e => { const b = e.target.closest('[data-v]'); if (b) { tick(1); verVino(W.find(v => v.id === b.dataset.v)); } };
function verVino(v) {
  const q = quienes(), no = v.r || [];
  hoja(`<div class="vde"><div><div class="vfo">${vfoto(v)}</div></div><div style="display:grid;gap:14px;align-content:start"><h2>${esc(v.name)}${v.year ? ' ' + esc(v.year) : ''}</h2><p>${esc([v.prod, v.region].filter(Boolean).join(', '))}</p><p style="color:var(--gr)">${esc([v.type, v.grape, v.price && '₡' + v.price].filter(Boolean).join(', '))}. ${new Date(v.t).toLocaleDateString('es-CR', { day: 'numeric', month: 'long', year: 'numeric' })}</p>
  <div class="row">${q.map((n, i) => `<div class="x"><p>${esc(n)}</p><b class="num" style="font-size:44px;font-weight:300;color:var(--co)">${no[i] ? fmt(no[i]) : 'Sin nota'}</b></div>`).join('')}</div>${v.note ? `<p>${esc(v.note)}</p>` : ''}${v.again ? '<p style="color:var(--co)">Para repetir</p>' : ''}
  <div class="row" style="flex-wrap:nowrap"><div class="vqr" style="flex:none">${cuadritos(vivino(v), '#fff')}</div><p style="font-size:16px;color:var(--gr)">Escaneá para buscarlo en Vivino desde el celular.</p></div></div></div>
  <div class="row"><button id="no" class="x">Cerrar</button><button id="ed" class="go x">Editar</button></div>`, true);
  $('no').onclick = cerrar; $('ed').onclick = () => editaVino(v);
}
function editaVino(v) {
  const ex = W.includes(v), q = quienes(), no = (v.r || []).slice();
  hoja(`<h2>${ex ? 'Editar vino' : 'Vino nuevo'}</h2><div class="vdi">${q.map((n, i) => `<div><div class="dial" id="d-v${i}"></div><p style="margin-top:6px">${esc(n)}</p></div>`).join('')}</div>
  <div class="row"><label class="x" style="flex-basis:260px">Nombre<input id="w-n" maxlength="80" value="${esc(v.name)}"></label><label class="x" style="flex-basis:220px">Bodega<input id="w-p" maxlength="80" value="${esc(v.prod)}"></label></div>
  <div class="row"><label class="x">Tipo<select id="w-t">${VT.map(t => `<option ${t === v.type ? 'selected' : ''}>${t}</option>`).join('')}</select></label><label class="x">Año<input id="w-y" inputmode="numeric" maxlength="4" value="${esc(v.year)}"></label><label class="x">Región<input id="w-r" maxlength="80" value="${esc(v.region)}"></label><label class="x">Uva<input id="w-g" maxlength="60" value="${esc(v.grape)}"></label><label class="x">Precio en colones<input id="w-c" inputmode="numeric" maxlength="12" value="${esc(v.price)}"></label></div>
  <label>Qué nos pareció<textarea id="w-o" maxlength="600">${esc(v.note)}</textarea></label>
  <div class="row"><button id="w-a" class="x"></button>${ex ? '<button id="del" class="x">Borrar</button>' : ''}<button id="no" class="x">Cancelar</button><button id="si" class="go x">Guardar</button></div>`, true);
  let ag = !!v.again; const pa = () => { $('w-a').textContent = ag ? 'Para repetir: sí' : 'Para repetir: no'; $('w-a').setAttribute('aria-pressed', ag); }; pa(); $('w-a').onclick = () => { ag = !ag; tick(1); pa(); };
  q.forEach((n, i) => { const d = Dial($('d-v' + i), { min: .9, max: 5, step: .1, ticks: 20, label: 'Nota de ' + n, html: x => x < 1 ? '<div>Sin nota</div>' : `<div class="num">${fmt(x)}</div>`, on: x => { no[i] = x < 1 ? null : x; } }); if (no[i]) d.set(no[i]); });
  $('no').onclick = cerrar;
  if (ex) $('del').onclick = () => { if ($('del').dataset.s) { W = W.filter(x => x !== v); saveV(); rVinos(); cerrar(); toast('Vino borrado.'); } else { $('del').dataset.s = 1; $('del').textContent = '¿Seguro? Borrar'; } };
  $('si').onclick = () => {
    const g = i => $(i).value.trim(); if (!g('w-n')) { $('w-n').focus(); return toast('Falta el nombre del vino.'); }
    const antes = Object.assign({}, v); Object.assign(v, { name: g('w-n'), prod: g('w-p'), type: g('w-t'), year: g('w-y'), region: g('w-r'), grape: g('w-g'), price: g('w-c'), note: g('w-o'), again: ag, r: no });
    if (!ex) W.push(v); if (!saveV()) { if (!ex) W.pop(); else Object.assign(v, antes); return; }
    tick(1); vf = 'Todos'; cerrar(); rVinos(); ir('vinos'); toast(ex ? 'Cambios guardados.' : '¡Salud! Vino guardado.');
  };
}
const vinoNuevo = d => ({ id: 'v' + Date.now(), t: Date.now(), name: '', prod: '', year: '', region: '', grape: '', type: 'Tinto', price: '', note: '', again: false, r: [], img: '', ...d });
function fotoVino() {
  camara('Mostrá la etiqueta', async cv => {
    const c = document.createElement('canvas'), k = Math.min(cv.width / 4, cv.height / 5); c.width = 320; c.height = 400; c.getContext('2d').drawImage(cv, (cv.width - 4 * k) / 2, (cv.height - 5 * k) / 2, 4 * k, 5 * k, 0, 0, 320, 400);
    const img = c.toDataURL('image/jpeg', .72); if (N && !N.hasKey('claude')) { editaVino(vinoNuevo({ img })); return toast('Guardé la foto. Los datos van a mano hasta poner la clave de Claude.'); }
    hoja('<h2>Leyendo la etiqueta…</h2><p>Tarda unos segundos.</p>'); const h = $('hoja').firstChild;
    try {
      const d = await claude('Foto de una botella o etiqueta de vino. Leé lo que se ve; si región o uva no aparecen pero son seguras por la denominación, incluilas; si no, dejá vacío. No inventés. Respondé solo JSON: {"esVino":true/false,"name":"nombre del vino sin la bodega ni el año","prod":"bodega","year":"año o vacío","region":"región, país, en español","grape":"uva o mezcla","type":"Tinto|Blanco|Rosado|Espumante|Dulce"}', cv);
      if ($('hoja').firstChild !== h) return; if (!d.esVino) throw new Error('No veo una etiqueta de vino en la foto.');
      const s = (x, n) => String(x || '').slice(0, n), n = vinoNuevo({ img, name: s(d.name || d.prod, 80), prod: s(d.prod, 80), year: s(d.year, 4), region: s(d.region, 80), grape: s(d.grape, 60), type: VT.includes(d.type) ? d.type : 'Tinto' });
      const ya = W.find(x => x.name.toLowerCase() === n.name.toLowerCase() && (x.prod || '').toLowerCase() === n.prod.toLowerCase()); editaVino(n); if (ya) toast(`Ya lo probaron${ya.year ? ' (' + ya.year + ')' : ''}${prom(ya) ? ': le dieron ' + fmt(prom(ya)) : ''}.`);
    } catch (e) { if ($('hoja').firstChild !== h) return; hoja(`<h2>No se pudo leer</h2><p>${esc(e.message || 'Hubo un problema.')}</p><div class="row"><button id="no" class="x">A mano</button><button id="si" class="go x">Otra foto</button></div>`); $('no').onclick = () => editaVino(vinoNuevo({ img })); $('si').onclick = fotoVino; }
  });
}
$('v-fo').onclick = () => { tick(1); fotoVino(); }; $('v-man').onclick = () => { tick(1); editaVino(vinoNuevo()); };

/* ---------- QR del Wi-Fi: se genera aquí, la contraseña no sale de la tablet ---------- */
const wesc = s => s.replace(/([\\;,:"])/g, '\\$1');
const cuadritos = (txt, fondo) => { qrcode.stringToBytes = qrcode.stringToBytesFuncs['UTF-8']; const q = qrcode(0, 'M'); q.addData(txt); q.make(); const n = q.getModuleCount(); let d = ''; for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) if (q.isDark(y, x)) d += `M${x + 3} ${y + 3}h1v1h-1z`; return `<svg viewBox="0 0 ${n + 6} ${n + 6}" shape-rendering="crispEdges"><path fill="${fondo}" d="M0 0h${n + 6}v${n + 6}H0z"/><path fill="#100f0e" d="${d}"/></svg>`; };
function qr(claro) {
  const f = demo ? { n: 'Red de ejemplo', p: 'ejemplo123' } : S.wifi && S.wifi.n ? S.wifi : null, raw = !f && window.WIFI; if (!f && !raw) return '';
  return cuadritos(raw || `WIFI:T:${f.p ? 'WPA' : 'nopass'};S:${wesc(f.n)};${f.p ? 'P:' + wesc(f.p) + ';' : ''};`, claro ? '#fff' : '#b39a68');
}
function rWifi() { const s = qr(false); $('wifi').innerHTML = s; $('wifi').hidden = !s; }
$('wifi').onclick = () => { tick(1); hoja(`<h2>Wi-Fi de la casa</h2><div id="qrg">${qr(true)}</div><p style="text-align:center">${demo ? 'Código de ejemplo: no conecta a ninguna red.' : 'Apuntá la cámara del celular para conectarte.'}</p><button id="no">Cerrar</button>`); $('no').onclick = cerrar; const o = $('no'); setTimeout(() => { if ($('no') === o) cerrar(); }, 60000); };

/* ---------- Ajustes ---------- */
function ajustes() {
  const chk = (id, t, v) => `<button id="${id}" aria-pressed="${v}" class="x">${t}: ${v ? 'sí' : 'no'}</button>`;
  hoja(`<h2>Ajustes</h2>${N ? `<label>Dirección del WiiM<input id="s-ip" inputmode="decimal" placeholder="192.168.0.20" value="${esc(S.ip)}"></label><div class="row"><button id="s-b" class="x">Buscar WiiM</button><button id="k1" class="x">Clave de Claude: ${N.hasKey('claude') ? 'puesta' : 'falta'}</button><button id="k2" class="x">Clave de AudD: ${N.hasKey('audd') ? 'puesta' : 'falta'}</button></div>` : '<p>La conexión al WiiM, las claves y el Wi-Fi se ponen en la app de la tablet.</p>'}
  ${N ? `<div class="row"><label class="x">Otra red para el QR<input id="s-w" placeholder="${window.WIFI ? 'Usando el QR que ya tiene la app' : ''}" autocomplete="off" value="${esc(S.wifi ? S.wifi.n : '')}"></label><label class="x">Contraseña de la red<input id="s-p" type="password" autocomplete="off" value="${esc(S.wifi ? S.wifi.p : '')}"></label></div>` : ''}
  <div class="row">${chk('s-s', 'Clic al girar', S.sound)}${!N || N.hasVib() ? `<button id="s-vb" class="x">Vibración: ${(VIB[S.vib] || VIB[2])[0]}</button>` : ''}${N ? chk('s-a', 'Reconocer vinilos solo', S.autoId) : ''}${N && N.oye ? chk('s-r', 'Líneas al ritmo', S.ritmo) : ''}<button id="s-i" class="x">Volver al cuadro: ${S.idle} min</button></div>
  ${N ? `<p>${N.hasVib() ? 'Esta tablet tiene motor de vibración.' : 'Esta tablet no tiene motor de vibración: el clic lo reemplaza.'}</p>` : ''}${N && N.version ? `<button id="s-v">Versión ${N.version()}. Buscar actualización</button>` : ''}<button id="no" class="go">Listo</button>`);
  if ($('s-v')) $('s-v').onclick = async () => { leer(); toast('Buscando…'); try { toast(await call('actualizar')); } catch (e) { toast(e.message); } };
  const leer = () => { if ($('s-ip')) { const x = $('s-ip').value.trim().replace(',', '.'); if (x !== S.ip) { S.ip = x; fail = 0; poll.p = 0; poll(); } S.wifi = { n: $('s-w').value.trim(), p: $('s-p').value }; rWifi(); } save(); };
  if (N) { $('s-b').onclick = () => { leer(); buscar(); }; $('k1').onclick = () => { leer(); N.setKey('claude'); }; $('k2').onclick = () => { leer(); N.setKey('audd'); }; $('s-a').onclick = () => { S.autoId = !S.autoId; leer(); ajustes(); }; }
  if ($('s-r')) $('s-r').onclick = () => { S.ritmo = !S.ritmo; oido.falla = false; tick(1); leer(); atiende(); ajustes(); };
  if ($('s-vb')) $('s-vb').onclick = () => { S.vib = ((S.vib == null ? 2 : S.vib) + 1) % VIB.length; tick(1); leer(); ajustes(); };
  $('s-s').onclick = () => { S.sound = !S.sound; tick(1); leer(); ajustes(); }; $('s-i').onclick = () => { S.idle = { 1: 3, 3: 5, 5: 10, 10: 1 }[S.idle] || 3; tick(); leer(); ajustes(); };
  $('no').onclick = () => { leer(); cerrar(); };
}
window.keySaved = ajustes;

/* ---------- Actualizaciones: llegan solas y se aplican cuando nadie está usando la tablet ---------- */
let hayNueva = false; window.otaLista = () => { hayNueva = true; };
const aplicaSiPuede = () => { if (hayNueva && N && N.aplicar && !$('ov').classList.contains('on') && !listening && Date.now() - ult > 20000) { hayNueva = false; save(); N.aplicar(); } };

/* ---------- Cuadro: un solo aro de líneas que cambia según lo que pasa ---------- */
let tocando = false, brewN = 0;
function suena(p) { tocando = p; const c = document.body.classList; c.toggle('suena', p); c.toggle('chorrea', !!B); c.toggle('reposo', !p && !B); }
const mmss = s => Math.floor(s / 60) + ':' + String(Math.floor(s % 60)).padStart(2, '0');
const durs = () => S.dur || (S.dur = {});
function reloj() {
  const d = new Date(), h = d.getHours(), q = d.getMinutes(), hm = h + ':' + String(q).padStart(2, '0');
  $('reloj').textContent = hm; const f = d.toLocaleDateString('es-CR', { weekday: 'long', day: 'numeric', month: 'long' }); $('fecha').textContent = f[0].toUpperCase() + f.slice(1);
  const n = forzarNoche || h >= 22 || h < 5; $('cuadro').classList.toggle('noche', n && !tocando && !B);
  // Pantalla AMOLED: toda la composición se corre unos pixeles para no marcarse
  $('cuadro').style.transform = `translate(${Math.sin(q / 30 * Math.PI) * 14}px,${Math.cos(q / 30 * Math.PI) * 10}px)`;
  if (B) {
    const s = (Date.now() - B.t) / 1000, est = B.est || durs()[B.k];
    if (s > 2400) { B = S.brew = null; save(); rCafe(); suena(tocando); return; }   // olvidado: no cuenta como medición
    brewN = est ? Math.min(1, s / est) : -1;
    $('bq').textContent = B.oz + ' oz, ' + fmt(B.g) + ' g'; $('bt').textContent = est ? (s < est ? 'Faltan ' + mmss(est - s) : 'Ya debería estar') : mmss(s) + '. Tocá al terminar y aprendo cuánto tarda.';
    $('pct').textContent = est ? Math.round(brewN * 100) + '%' : mmss(s); $('pcs').textContent = est ? 'del café' : 'chorreando';
  } else { $('pct').textContent = $('pcs').textContent = ''; }
}
$('b-fin').onclick = () => { tick(1); if (B && !demo) { const s = (Date.now() - B.t) / 1000; if (s > 45) durs()[B.k] = Math.round(s); } B = S.brew = null; save(); rCafe(); reloj(); suena(tocando); if (S.pend) calificar(); };
/* ---------- Oído: el micrófono mueve las líneas. Se analiza aquí mismo; no se graba ni se envía ---------- */
const oido = { on: false, falla: false, abriendo: false, st: null, an: null, ctx: null, b: new Uint8Array(512), v: new Float32Array(90), bajo: 0, medio: 0, golpe: 0, max: 40, vivo: 0, pausa: false };
const quiereOir = () => tocando && act === 'cuadro' && S.ritmo && !oido.falla && !oido.pausa && !document.hidden && !!(N && N.oye);
function callaOido() { oido.on = false; if (oido.st) oido.st.getTracks().forEach(t => t.stop()); oido.st = null; if (oido.ctx) oido.ctx.close().catch(() => { }); oido.ctx = oido.an = null; }
async function atiende() {
  if (!quiereOir()) { if (oido.on) callaOido(); return; } if (oido.on || oido.abriendo) return; oido.abriendo = true;
  try {
    const s = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false } }); oido.st = s;
    if (!quiereOir()) return callaOido();
    const c = oido.ctx = new (window.AudioContext || window.webkitAudioContext)(), an = oido.an = c.createAnalyser(); an.fftSize = 2048; an.smoothingTimeConstant = .55; an.minDecibels = -95; an.maxDecibels = -20;
    oido.b = new Uint8Array(an.frequencyBinCount); c.createMediaStreamSource(s).connect(an); c.resume().catch(() => { }); oido.on = true; oido.vivo = 0; oido.calla = 0;
  } catch (e) { oido.falla = true; callaOido(); if (e.name === 'NotAllowedError') toast('Sin permiso de micrófono, las líneas se mueven solas.'); }
  finally { oido.abriendo = false; }
}
function escuchaRitmo(ms) {
  if (!oido.on || !oido.an) return false; const o = oido, b = o.b, hz = o.ctx.sampleRate / 2 / b.length; o.an.getByteFrequencyData(b);
  let pico = 0; const banda = (f0, f1) => { const i0 = Math.max(1, Math.floor(f0 / hz)), i1 = Math.max(i0 + 1, Math.ceil(f1 / hz)); let s = 0; for (let i = i0; i < i1; i++) s += b[i] || 0; return s / (i1 - i0); };
  const cr = []; for (let i = 0; i < 90; i++) { const f = 45 * Math.pow(180, i / 90); cr.push(banda(f, f * 1.07) * (.75 + i / 180)); pico = Math.max(pico, cr[i]); }
  o.max = Math.max(45, pico, o.max * .996); if (pico > 28) o.vivo = ms;      // se ajusta solo a música suave o fuerte
  for (let i = 0; i < 90; i++) { const x = Math.pow(clamp((cr[i] - 14) / (o.max - 14), 0, 1), 1.5); o.v[i] += (x - o.v[i]) * (x > o.v[i] ? .7 : .2); }
  if (vinilo()) { const callado = pico < 24 || pico < o.max * .3; if (callado) { if (!o.calla) o.calla = ms; if (ms - o.calla > 20000) lado.fin = true; } else if (o.calla) { const s = (ms - o.calla) / 1000; o.calla = 0; if (s > 1 || lado.fin) { huecoVinilo(lado.fin ? 99 : s); } } }
  const g = clamp(banda(45, 150) / o.max, 0, 1), sube = g - o.bajo; o.golpe = Math.max(o.golpe * .86, sube > .07 ? Math.min(1, sube * 3.5) : 0); o.bajo += (g - o.bajo) * (sube > 0 ? .45 : .12); o.medio += (clamp(banda(300, 2500) / o.max, 0, 1) - o.medio) * .25;
  return ms - o.vivo < 4000;      // sin sonido por 4 s: vuelve la animación suave
}
document.addEventListener('visibilitychange', atiende);

const cv = $('cv'), cx = cv.getContext('2d'), quieto = matchMedia('(prefers-reduced-motion:reduce)').matches; let lastD = 0, punto = .775;
function pinta(t) {
  const w = cv.clientWidth; if (!w) return; const k = Math.min(2, devicePixelRatio || 1), W = Math.round(w * k); if (cv.width !== W) cv.width = cv.height = W;
  const R = W / 2, P = (r, a) => [R + R * r * Math.sin(a), R - R * r * Math.cos(a)], TAU = Math.PI * 2; if (quieto) t = 9;
  cx.clearRect(0, 0, W, W); cx.lineCap = 'round';
  const ln = (a, r1, r2, col, al, lw) => { const p = P(r1, a), q = P(r2, a); cx.globalAlpha = al; cx.strokeStyle = col; cx.lineWidth = lw * k; cx.beginPath(); cx.moveTo(p[0], p[1]); cx.lineTo(q[0], q[1]); cx.stroke(); };
  const arc = (r, a0, a1, col, al, lw) => { cx.globalAlpha = al; cx.strokeStyle = col; cx.lineWidth = lw * k; cx.beginPath(); cx.arc(R, R, R * r, a0 - TAU / 4, a1 - TAU / 4); cx.stroke(); };
  const dot = (r, a, s, col, al = 1) => { const p = P(r, a); cx.globalAlpha = al; cx.fillStyle = col; cx.beginPath(); cx.arc(p[0], p[1], s * k, 0, TAU); cx.fill(); };
  const TX = '#f3ead7', AU = '#d4ac62', CO = '#cf7f45', SP = AU, VI = AU, v = vinilo();
  const oye = tocando && escuchaRitmo(t * 1000), O = oido;
  if (tocando && v) {
    // Surcos: lo ya tocado del lado queda en dorado; lo que falta, tenue
    const av = avance(), RS = f => .775 - .255 * f, meta = lado.fin ? .515 : RS(av.f); punto += (meta - punto) * .05;
    for (let i = 0; i < 17; i++) {
      const r = .52 + i * .016, ya = r >= punto - .004, x = oye ? O.v[Math.min(89, i * 5)] : 0; cx.globalAlpha = Math.min(1, (ya ? .5 : .13 + .1 * Math.abs(Math.sin(i * 1.7))) + .5 * x); cx.strokeStyle = ya ? VI : TX; cx.lineWidth = 1.1 * k; cx.beginPath();
      for (let j = 0; j <= 150; j++) { const a = j / 150 * TAU, p = P(r + (oye ? .004 + .022 * x + .008 * O.golpe : .009) * Math.sin(a * 3 + t * 1.1 + i * .33) * Math.sin(a + t * .4), a); j ? cx.lineTo(p[0], p[1]) : cx.moveTo(p[0], p[1]); } cx.stroke();
    }
    av.cortes.forEach(f => arc(RS(f), 0, TAU, '#0b0a08', 1, 3.5));      // separación entre canciones
    const g = t * 1.2 % TAU; for (let i = 0; i < 9; i++) { arc(.5 + i * .032, g + i * .02, g + .34 + i * .02, TX, .16, 1.4); arc(.5 + i * .032, g + Math.PI + i * .02, g + Math.PI + .34 + i * .02, TX, .16, 1.4); }
    if (V && V.at && V.len) arc(.475, 0, TAU * clamp(vPos() / V.len, 0, 1), VI, 1, 3);
    // El punto: una vuelta por canción, y hacia el centro según avanza el lado
    const va = V && V.at && V.len ? TAU * clamp(vPos() / V.len, 0, 1) : (Date.now() - lado.t0) / 240000 * TAU, q = P(punto, va), h = 1 + (oye ? O.golpe * .8 : .15 * Math.sin(t * 2)), gl = cx.createRadialGradient(q[0], q[1], 0, q[0], q[1], 22 * k * h);
    gl.addColorStop(0, 'rgba(236,208,142,.75)'); gl.addColorStop(1, 'rgba(236,208,142,0)'); cx.globalAlpha = lado.fin ? .3 : 1; cx.fillStyle = gl; cx.beginPath(); cx.arc(q[0], q[1], 22 * k * h, 0, TAU); cx.fill(); for (let i = 1; i < 26; i++) dot(punto, va - i * .012, 2.6 * (1 - i / 26), '#ecd08e', .5 * (1 - i / 26)); dot(punto, va, 5.5, '#fff3d6', lado.fin ? .4 : 1);
  } else if (tocando && oye) {
    // Espectro en espejo: graves arriba, agudos abajo; los bajos empujan todo el aro
    const e = O.golpe * .03;
    for (let i = 0; i < 180; i++) { const a = i / 180 * TAU, j = Math.min(89, i < 90 ? i : 179 - i), x = O.v[j], o1 = Math.max(0, Math.sin(a * 2 + t * .4)), o2 = Math.max(0, Math.sin(a * 3 - t * .3 + 2)); ln(a, .5, .54 + e + o2 * O.medio * .3, TX, .28, 1.2); ln(a, .5, .53 + e + o1 * O.bajo * .26, AU, .36, 1.2); ln(a, .5, .52 + e + x * .34, AU, .55 + .45 * x, 1.4); }
    if (M.len) arc(.475, 0, TAU * clamp(M.pos / M.len, 0, 1), SP, 1, 3);
  } else if (tocando) {
    // Rayos en capas, como un sunburst que respira
    for (let L = 0; L < 3; L++) for (let i = 0; i < 180; i++) { const a = i / 180 * TAU, z = Math.max(0, Math.sin(a * (L + 1) + t * (.32 + L * .13) * (L % 2 ? -1 : 1) + L * 2)), b = .5 + .5 * Math.sin(t * 2.6 + i * .21 + L); ln(a, .5, .53 + z * (.15 + .08 * L) + b * .02, L === 1 ? TX : AU, L ? .38 : .85, 1.2); }
    if (M.len) arc(.475, 0, TAU * clamp(M.pos / M.len, 0, 1), SP, 1, 3);
  } else if (B) {
    arc(.5, 0, TAU, TX, .16, 15); if (brewN >= 0) { cx.lineCap = 'butt'; arc(.5, 0, TAU * brewN, CO, 1, 15); cx.lineCap = 'round'; } else arc(.5, t * .8, t * .8 + 1.2, CO, 1, 15);
    for (let i = 0; i < 120; i++) { const a = i / 120 * TAU, on = brewN < 0 ? .5 + .5 * Math.cos(a - t * .8 - .6) > .8 : i / 120 <= brewN; ln(a, .6, .66 + (on ? .1 + .05 * Math.sin(t * 2 + i * .35) : 0) + (i % 10 ? 0 : .04), on ? CO : TX, on ? .95 : .3, 1.4); }
  } else {
    // Reposo: reloj sunburst
    const d = new Date(), h = d.getHours() % 12 + d.getMinutes() / 60, m = d.getMinutes() + d.getSeconds() / 60, col = [AU, AU, AU, AU];
    for (let i = 0; i < 180; i++) { const a = i / 180 * TAU, H = i % 15 === 0, z = Math.pow(Math.abs(Math.cos(a * 6)), 3); ln(a, .46, H ? .86 : .5 + z * .2 + .012 * Math.sin(t * .5 + i * .2), H ? AU : i % 2 ? TX : AU, H ? .95 : .22 + z * .35, H ? 2 : 1.1); }
    for (let i = 0; i < 12; i++) dot(.9, i / 12 * TAU, i % 3 ? 5 : 8, AU);
    arc(.44, 0, TAU, AU, .8, 1.4);
    ln(h / 12 * TAU, -.05, .24, TX, 1, 6); ln(m / 60 * TAU, -.07, .37, TX, 1, 3); dot(0, 0, 7, AU); dot(0, 0, 2.5, '#0b0a08'); dot(.4, d.getSeconds() / 60 * TAU, 3, CO);
  }
  if (tocando && B) { arc(.94, 0, TAU, TX, .16, 7); if (brewN >= 0) arc(.94, 0, TAU * brewN, CO, 1, 7); else arc(.94, t * .8, t * .8 + 1, CO, 1, 7); const e = brewN >= 0 ? TAU * brewN : t * .8 + 1; dot(.94, e, 9, CO); }
  cx.globalAlpha = 1;
}
function anima(ms) { requestAnimationFrame(anima); if (act !== 'cuadro') return; const gap = tocando || B ? (quieto ? 1000 : oido.on ? 30 : 45) : quieto ? 1000 : 100; if (ms - lastD < gap) return; lastD = ms; pinta(ms / 1000); }

/* ---------- Escenarios (solo en la demostración web) ---------- */
let forzarNoche = false;
const ESC = [['Reposo'], ['Spotify', 's'], ['Vinilo', 'v'], ['Solo café', 'c'], ['Café y Spotify', 'cs'], ['Café y vinilo', 'cv'], ['Noche', 'n'], ['Receta', 'cafe'], ['Control de música', 'smusica'], ['Vinilo sin reconocer', 'xv'], ['Vinos', 'vinos']];
function escena(i) {
  const k = ESC[i][1] || '', sp = /^c?s/.test(k), vi = /^(c|x)?v/.test(k), cafe = /^c(s|v)?$/.test(k); forzarNoche = k === 'n';
  Object.assign(M, { on: true, st: sp || vi ? 'play' : 'pause', mode: vi ? 40 : 31, title: 'Canción de ejemplo', artist: 'Artista de ejemplo', album: '', art: ART1, pos: 82000, len: 214000, vol: 34 });
  V = vi && k !== 'xv' ? { title: 'Canción tres', album: 'Disco de ejemplo', artist: 'Artista de ejemplo', art: ART2, p: 96, at: Date.now(), len: 228, i: 2, lista: [205, 251, 228, 190, 262, 214, 240, 199, 233, 275].map((len, i) => ({ t: 'Canción ' + ['uno', 'dos', 'tres', 'cuatro', 'cinco', 'seis', 'siete', 'ocho', 'nueve', 'diez'][i], a: 'Artista de ejemplo', len })) } : null; listening = k === 'xv';
  B = cafe ? { t: Date.now() - 151000, est: 240, k: 'x', oz: 18, g: 34.6, name: '' } : null;
  $('esc').querySelectorAll('button').forEach((b, n) => b.setAttribute('aria-pressed', n === i)); rCafe(); reloj(); rMus(); ir(k === 'cafe' || k === 'vinos' ? k : k === 'smusica' || k === 'xv' ? 'musica' : 'cuadro');
}

/* ---------- Navegación, reposo ---------- */
let act = 'cuadro', ult = Date.now();
const brillo = () => { if (!N) return; const h = new Date().getHours(), n = h >= 22 || h < 5; N.bright(act === 'cuadro' && Date.now() - ult > 60000 ? (n ? .03 : .35) : -1); };
function ir(s) { act = s; ['cuadro', 'cafe', 'musica', 'vinos'].forEach(x => { $(x).classList.toggle('on', x === s); $('n-' + x).setAttribute('aria-pressed', x === s); }); if (s === 'musica') poll(); atiende(); if (s === 'vinos') rVinos(); brillo(); }
['cuadro', 'cafe', 'musica', 'vinos'].forEach(x => $('n-' + x).onclick = () => { tick(1); ir(x); }); $('n-set').onclick = () => { tick(1); ajustes(); };
$('p-cafe').onclick = () => { tick(1); ir('cafe'); }; $('mus').onclick = $('cen').onclick = () => { if (M.st === 'play') ir('musica'); else if (B) ir('cafe'); };
['pointerdown', 'keydown'].forEach(t => addEventListener(t, () => { ult = Date.now(); document.body.classList.remove('quieto'); brillo(); }, true));
let n = 0; setInterval(() => {
  n++; reloj(); atiende(); sigueVinilo(); document.body.classList.toggle('quieto', act === 'cuadro' && Date.now() - ult > 15000); if (M.st === 'play' && M.len) { M.pos = Math.min(M.len, M.pos + 1000); if (demo) rMus(); }
  if (n % (act === 'musica' ? 2 : 5) === 0 && !demo) poll(); if (n % 20 === 0) brillo(); aplicaSiPuede();
  if (N && n > 3600 && new Date().getHours() === 4 && M.st !== 'play' && !B) location.reload();   // refresco diario de madrugada
  if (act !== 'cuadro' && !$('ov').classList.contains('on') && Date.now() - ult > S.idle * 60000) ir('cuadro');
}, 1000);
if (demo) { document.body.classList.add('demo'); $('esc').hidden = false; $('esc').innerHTML = '<span>Probar escenario:</span>' + ESC.map(e => `<button>${e[0]}</button>`).join(''); $('esc').querySelectorAll('button').forEach((b, i) => b.onclick = () => escena(i)); }
reloj(); rCafe(); rWifi(); rMus(); demo ? escena(4) : ir('cuadro'); poll(); requestAnimationFrame(anima);
if (window.CASA && window.CASA.nombres) { $('casa').textContent = window.CASA.nombres; }
if (N && N.arranco) setTimeout(() => N.arranco(), 3000);   // si no llega aquí, la tablet vuelve a la versión anterior
}
