{
/* Notas desde el celular. La llave viaja solo en el QR (después del #) y nunca llega a ningún servidor.
   Firebase guarda y reparte todo cifrado con AES-GCM; no puede leerlo. */
const $ = i => document.getElementById(i), BASE = new URLSearchParams(location.search).get('prueba') === '1' && location.hostname === 'localhost' ? 'http://localhost:8199' : 'https://casa-7c25c-default-rtdb.firebaseio.com';
const b64 = u => { let s = ''; for (let i = 0; i < u.length; i += 8192) s += String.fromCharCode.apply(null, u.subarray(i, i + 8192)); return btoa(s); }, de64 = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
const lee = k => { try { return localStorage.getItem(k); } catch (e) { return null; } }, pon = (k, v) => { try { localStorage.setItem(k, v); } catch (e) { } };
let P = null, llave = null, es = null, L = [], mias = {}, quien = +(lee('casa-yo') || 0), dib = false, hay = false, E = {}, tCorte = 0;
const dato = h => { try { const p = JSON.parse(decodeURIComponent(escape(atob(h.replace(/-/g, '+').replace(/_/g, '/'))))); return /^casa-[0-9a-f]{32}$/.test(p.c) && p.k ? p : null; } catch (e) { return null; } };
const est = t => $('est').textContent = t;
/* Dentro de la app del celular (celular-app/): widget, avisos y una ventanita rápida (?r=t escribe, ?r=d dibuja) */
const APP = window.CasaApp || null, RAP = APP ? new URLSearchParams(location.search).get('r') : null, soy = () => { if (APP && P) APP.yo(P.n[quien] || P.n[0] || 'Celular'); };

const nube = async (ruta, met, d) => { const r = await fetch(`${BASE}/casa/${P.c}/${ruta}.json`, met ? { method: met, body: JSON.stringify(d) } : {}); if (!r.ok) throw new Error(r.status === 401 ? 'La base de datos está cerrada. Revisen las reglas en Firebase.' : 'No se pudo mandar.'); return r.json(); };
const cifra = async o => { const iv = crypto.getRandomValues(new Uint8Array(12)), c = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, llave, new TextEncoder().encode(JSON.stringify(o)))), u = new Uint8Array(12 + c.length); u.set(iv); u.set(c, 12); return b64(u); };
const abreO = async t => { const u = de64(t); return JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: u.subarray(0, 12) }, llave, u.subarray(12)))); };
const manda = async o => nube('m', 'POST', { x: await cifra(o) });
/* E es el estado que publica la tablet: v, última señal; l, lo que hay en la pared; c, fecha de la copia */
const señal = () => { const m = (Date.now() - (E.v || 0)) / 60000; est(!E.v ? 'Todavía no hay señal de la tablet. Lo que manden le llega cuando se conecte.' : m < 25 ? 'Conectado con la tablet.' : `La tablet está sin conexión desde ${new Date(E.v).toLocaleString('es-CR', { weekday: 'short', hour: 'numeric', minute: '2-digit' })}. Lo que manden le llega cuando vuelva.`); };
let lU = '', cU = 0; async function cambio() {
  señal(); if (E.l && E.l !== lU) { lU = E.l; try { const l = await abreO(E.l); if (Array.isArray(l) && lU === E.l) { L = l; L.forEach(z => delete mias[z.id]); pinta(); if (APP) APP.cambio(); } } catch (e) { } }
  if (E.c && E.c !== cU) { cU = E.c; if (E.c < 0) { if (pideC) { pideC = false; dice('La tablet no pudo hacer la copia. Prueben más tarde.'); } } else if (!copia || E.c > copia.t) recibe(); else if (pideC) { pideC = false; pintaC(); } }
}
function abre() {
  if (es) es.close(); const e = es = new EventSource(`${BASE}/casa/${P.c}/e.json`), pon1 = (r, d) => { if (r === '/') E = d || {}; else { const k = r.split('/')[1]; if (d === null) delete E[k]; else E[k] = d; } };
  e.addEventListener('put', m => { const d = JSON.parse(m.data); pon1(d.path, d.data); cambio(); }); e.addEventListener('patch', m => { const d = JSON.parse(m.data); Object.keys(d.data || {}).forEach(k => pon1((d.path === '/' ? '' : d.path) + '/' + k, d.data[k])); cambio(); });
  const corte = () => { e.close(); if (es !== e) return; est('Sin conexión. Reintentando…'); clearTimeout(tCorte); tCorte = setTimeout(abre, 6000); }; e.onerror = corte; e.addEventListener('cancel', corte); e.addEventListener('auth_revoked', corte);
}
setInterval(() => { if (es && es.readyState === 1) señal(); if (P && ![...L, ...Object.values(mias)].every(viva)) pinta(); }, 60000);
/* Tocar un dibujo lo vuelve a formar, trazo por trazo */
function repite(i, T) {
  const c = document.createElement('canvas'), g = c.getContext('2d'), L = []; c.width = 720; c.height = 405; let r = 0, u = null; T.forEach(t => { for (let k = 0; k < t.length; k += 3) { if (u !== null) r += Math.min(k ? 120 : 350, Math.max(4, t[k + 2] - u)); u = t[k + 2]; L.push([t[k], t[k + 1], r, !k]); } });
  const f = Math.min(8000, Math.max(1500, r)) / (r || 1), t0 = performance.now(); let k = 0; g.lineCap = g.lineJoin = 'round'; g.strokeStyle = '#ecd08e'; g.lineWidth = 6; i.replaceWith(c); const va = () => { const e = performance.now() - t0; while (k < L.length && L[k][2] * f <= e) { const p = L[k], q = p[3] ? p : L[k - 1]; g.beginPath(); g.moveTo(q[0], q[1]); g.lineTo(p[0] + .1, p[1]); g.stroke(); k++; } if (k < L.length) requestAnimationFrame(va); else setTimeout(() => c.replaceWith(i), 1500); }; va();
}
function fila(x, estado) {
  const d = document.createElement('div'); d.className = 'nt'; if (/^data:image\/png;base64,/.test(x.img || '')) { const i = new Image(); i.src = x.img; i.alt = 'Dibujo'; d.append(i); if (x.tr) i.onclick = () => repite(i, x.tr); } else d.append(x.dib ? 'Un dibujo' : x.txt || '');
  const p = document.createElement('div'); p.append(`${x.de}, ${new Date(x.t).toLocaleString('es-CR', { weekday: 'short', hour: 'numeric', minute: '2-digit' })}${estado ? '. ' + estado : ''}`);
  if (!estado) { const b = document.createElement('button'); b.textContent = 'Quitar'; b.onclick = async () => { b.disabled = true; try { await manda({ q: 'quita', id: x.id }); } catch (e) { b.disabled = false; est(e.message); } }; p.append(b); } d.append(p); return d;
}
/* Duran 24 horas. Lo vencido se quita aquí aunque la tablet esté apagada */
const viva = x => Date.now() - x.t < 864e5;
function pinta() { L = L.filter(viva); Object.keys(mias).forEach(k => { if (!viva(mias[k])) delete mias[k]; }); const e = Object.values(mias); $('li').replaceChildren(...e.map(x => fila(x, 'Enviada')), ...L.map(x => fila(x))); if (!e.length && !L.length) { const p = document.createElement('p'); p.className = 'vac'; p.textContent = 'No hay notitas. Duran 24 horas y se borran solas.'; $('li').append(p); } }
/* Copia de seguridad: se guarda sola en este celular, como mucho una vez al día */
let copia = null, pideC = false; const bd = () => new Promise((ok, no) => { const r = indexedDB.open('casa', 1); r.onupgradeneeded = () => r.result.createObjectStore('c'); r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error); });
const bdUsa = async (modo, f) => { const b = await bd(); return new Promise((ok, no) => { const t = b.transaction('c', modo), q = f(t.objectStore('c')); t.oncomplete = () => { ok(q.result); b.close(); }; t.onerror = t.onabort = () => no(t.error); }); };
const dice = t => $('co').textContent = t, cuenta = d => `${(d.vinos || []).length} vinos, ${(d.discos || []).length} discos y ${((d.s || {}).bags || []).length} bolsas de café`;
const pintaC = () => { $('c-g').hidden = !copia; dice(copia ? `Última copia en este celular: ${new Date(copia.t).toLocaleString('es-CR', { day: 'numeric', month: 'long', hour: 'numeric', minute: '2-digit' })}. ${cuenta(copia)}.` : 'Este celular todavía no tiene una copia.'); };
async function pideCopia() { if (pideC) return; pideC = true; dice('Pidiendo la copia a la tablet…'); setTimeout(() => { if (pideC) { pideC = false; pintaC(); } }, 60000); try { await manda({ q: 'respalda' }); } catch (e) { pideC = false; pintaC(); } }
async function recibe() {
  try { const c = await nube('copia'), p = c && (Array.isArray(c.p) ? c.p : Object.values(c.p || {})); if (!p || p.length !== c.n) throw 0; const d = await abreO(p.join('')); if (d.casa !== 1) throw 0; delete d.notas; await bdUsa('readwrite', s => { if (copia) s.put(copia, 'antes'); return s.put(d, 'ultima'); }); copia = d; pideC = false; pintaC(); }
  catch (e) { pideC = false; cU = 0; dice('No se pudo guardar la copia en este celular. Prueben "Hacer ahora".'); }
}
async function mandaCopia(d) {
  delete d.notas;
  $('c-op').hidden = true; dice('Mandando la copia a la tablet…'); try { const x = await cifra(d), p = []; for (let i = 0; i < x.length; i += 2400000) p.push(x.slice(i, i + 2400000)); await nube('rest', 'PUT', { n: p.length, p }); await manda({ q: 'restaura' }); dice('Listo. Confirmen en la tablet.'); }
  catch (e) { dice('No se pudo mandar. Prueben de nuevo.'); }
}
$('am').onclick = async () => { const u = $('au').value.trim(); let b = false; try { const x = new URL(u); b = x.protocol === 'https:' && u.length < 900 && /(^|\.)(virtualsmarthome\.xyz|voicemonkey\.io)$/.test(x.hostname); } catch (e) { } if (!b) return est('Ese enlace no es de virtualsmarthome.xyz.'); try { await manda({ q: 'enlace', k: $('ak').value, u }); $('au').value = ''; est('Enviado: ' + $('ak').selectedOptions[0].text); if ($('ak').selectedIndex < $('ak').options.length - 1) $('ak').selectedIndex++; } catch (e) { est(e.message); } };
[['gk', 'gm', 'g'], ['yk', 'ym', 'y']].forEach(([i, b, c]) => $(b).onclick = async () => { const g = $(i).value.trim(); if (!/^[\w.-]{30,120}$/.test(g)) return est('Esa clave no parece completa.'); try { await manda({ q: 'clave', [c]: g }); $(i).value = ''; est('Clave enviada a la tablet.'); } catch (e) { est(e.message); } scrollTo(0, 0); });
$('lib').onclick = async () => { const b = $('lib'); b.disabled = true; try { await manda({ q: 'libera', de: P.n[quien] || '' }); b.textContent = 'Listo. Esperá 10 segundos y elegilo en Spotify'; } catch (e) { b.textContent = 'No se pudo. Probá otra vez'; } setTimeout(() => { b.disabled = false; b.textContent = 'Dejar libre el equipo'; }, 15000); }; $('c-h').onclick = pideCopia; $('c-r').onclick = () => $('c-op').hidden = !$('c-op').hidden; $('c-u').onclick = () => copia ? mandaCopia(copia) : dice('Este celular todavía no tiene una copia.'); $('c-a').onclick = () => $('c-f').click();
$('c-f').onchange = async () => { const f = $('c-f').files[0]; $('c-f').value = ''; if (!f) return; try { const d = JSON.parse(await f.text()); if (d.casa !== 1) throw 0; mandaCopia(d); } catch (e) { dice('Ese archivo no es una copia de Casa.'); } };
$('c-g').onclick = () => { const a = document.createElement('a'), u = URL.createObjectURL(new Blob([JSON.stringify(copia)], { type: 'application/json' })); a.href = u; a.download = `Casa copia ${new Date(copia.t).toLocaleDateString('sv')}.json`; a.click(); setTimeout(() => URL.revokeObjectURL(u), 20000); };
function modo(d) { dib = d; $('tx').hidden = d; $('cv').hidden = $('bo').hidden = !d; $('m-t').setAttribute('aria-pressed', !d); $('m-d').setAttribute('aria-pressed', d); }
$('m-t').onclick = () => modo(false); $('m-d').onclick = () => modo(true);
const x = $('cv').getContext('2d'); let a = null, T = [], t0 = 0; x.lineCap = x.lineJoin = 'round'; x.strokeStyle = '#ecd08e'; x.lineWidth = 7;
const at = e => { const r = $('cv').getBoundingClientRect(); return [(e.clientX - r.left) * 720 / r.width, (e.clientY - r.top) * 405 / r.height]; }, raya = b => { const k = T[T.length - 1], x1 = Math.round(b[0]), y1 = Math.round(b[1]), n = k.length; if (!n || Math.abs(k[n - 3] - x1) + Math.abs(k[n - 2] - y1) >= 3) k.push(Math.min(720, Math.max(0, x1)), Math.min(405, Math.max(0, y1)), Date.now() - t0); x.beginPath(); x.moveTo(a[0], a[1]); x.lineTo(b[0], b[1]); x.stroke(); a = b; };
$('cv').onpointerdown = e => { a = at(e); hay = true; if (!T.length) t0 = Date.now(); T.push([]); try { $('cv').setPointerCapture(e.pointerId); } catch (z) { } raya([a[0] + .1, a[1]]); }; $('cv').onpointermove = e => { if (a) raya(at(e)); }; $('cv').onpointerup = $('cv').onpointercancel = () => a = null; $('bo').onclick = () => { x.clearRect(0, 0, 720, 405); hay = false; T = []; };
/* Ritmo al escribir: cuándo entró cada letra que quedó. Lo que se borra no se guarda ni se manda */
function tecleo(e) {
  let v = e.value, T = [...Array(v.length)].map(() => 0);
  e.addEventListener('input', () => { const n = e.value, t = Date.now(); let a = 0, z = 0; while (a < v.length && a < n.length && v[a] === n[a]) a++; while (z < v.length - a && z < n.length - a && v[v.length - 1 - z] === n[n.length - 1 - z]) z++; T.splice(a, v.length - a - z, ...Array(n.length - a - z).fill(t)); v = n; });
  return () => { const i = v.length - v.trimStart().length, L = T.slice(i, i + v.trim().length); return L.map((t, k) => k ? Math.min(2000, Math.max(0, t - L[k - 1])) : 0); };
}
const rit = tecleo($('tx'));
$('en').onclick = async () => {
  const o = { id: 'n' + Date.now() + Math.random().toString(36).slice(2, 6), t: Date.now(), de: P.n[quien] || P.n[0] || 'Celular' };
  if (dib) { if (!hay) return est('Todavía no hay nada dibujado.'); const c = document.createElement('canvas'); c.width = 384; c.height = 216; c.getContext('2d').drawImage($('cv'), 0, 0, 384, 216); o.img = c.toDataURL('image/png'); if (T.length <= 500 && T.reduce((s, z) => s + z.length, 0) <= 18000) o.tr = T; } else { o.txt = $('tx').value.trim(); if (!o.txt) return est('Escriban algo primero.'); const te = rit(); if (te.length === o.txt.length) o.te = te; }
  $('en').disabled = true; try { mias[o.id] = o; await manda({ q: 'nota', o }); if (dib) $('bo').click(); else { $('tx').value = ''; $('tx').dispatchEvent(new Event('input')); } pinta(); if (RAP) APP.listo(); } catch (e) { delete mias[o.id]; est(e instanceof TypeError ? 'No hay conexión. La nota sigue escrita: prueben de nuevo.' : e.message); } $('en').disabled = false;
};
async function arranca() {
  const h = dato(location.hash.slice(1)); if (h) pon('casa-par', location.hash.slice(1)); P = h || dato(lee('casa-par') || '');
  if (!P) { est(APP ? 'Falta conectar. Escaneen el código de la tablet con la cámara; en la página que se abre, toquen "Pasar a la app Casa".' : 'Para conectar este celular, abran Casa en la tablet, toquen "Celular" y escaneen el código.'); return; }
  P.n = (P.n || []).filter(z => typeof z === 'string'); if (!location.hash) history.replaceState(null, '', location.search + '#' + lee('casa-par'));   // así el ícono de inicio guarda la conexión
  llave = await crypto.subtle.importKey('raw', de64(P.k), 'AES-GCM', false, ['encrypt', 'decrypt']); $('app').hidden = false; $('yo').hidden = P.n.length < 2;
  $('yo').replaceChildren(...P.n.map((n, i) => { const b = document.createElement('button'); b.textContent = 'Soy ' + n; b.setAttribute('aria-pressed', i === quien); b.onclick = () => { quien = i; pon('casa-yo', i); soy(); [...$('yo').children].forEach((c, j) => c.setAttribute('aria-pressed', j === i)); }; return b; })); pinta(); try { copia = await bdUsa('readonly', s => s.get('ultima')); for (const k of ['ultima', 'antes']) { const z = await bdUsa('readonly', s => s.get(k)); if (z && z.notas) { delete z.notas; await bdUsa('readwrite', s => s.put(z, k)); if (k === 'ultima') copia = z; } } if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(() => { }); } catch (e) { } pintaC(); abre(); soy();
  if (APP) { $('c-g').style.display = $('c-a').style.display = 'none'; if (RAP) { document.body.classList.add('rap'); $('yo').classList.toggle('ya', lee('casa-yo') !== null); $('en').textContent = 'Mandar'; modo(RAP === 'd'); if (RAP === 't') setTimeout(() => { $('tx').focus(); APP.teclado(); }, 350); } }
  else if (/Android/i.test(navigator.userAgent)) { $('ap').hidden = false; $('ap').onclick = () => { location.href = 'casa-celular://par' + location.hash; }; }
}
document.addEventListener('visibilitychange', () => { if (!document.hidden && P && llave) abre(); }); addEventListener('hashchange', () => location.reload());
arranca();
}
