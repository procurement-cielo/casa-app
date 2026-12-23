{
/* Notas desde el celular. La llave viaja solo en el QR (después del #) y nunca llega a ningún servidor.
   ntfy.sh reparte mensajes cifrados con AES-GCM; no puede leerlos. */
const $ = i => document.getElementById(i), BASE = new URLSearchParams(location.search).get('prueba') === '1' && location.hostname === 'localhost' ? 'http://localhost:8199' : 'https://ntfy.sh';
const b64 = u => { let s = ''; for (let i = 0; i < u.length; i += 8192) s += String.fromCharCode.apply(null, u.subarray(i, i + 8192)); return btoa(s); }, de64 = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
const lee = k => { try { return localStorage.getItem(k); } catch (e) { return null; } }, pon = (k, v) => { try { localStorage.setItem(k, v); } catch (e) { } };
let P = null, llave = null, es = null, L = [], mias = {}, quien = +(lee('casa-yo') || 0), dib = false, hay = false, contesto = false, tCorte = 0;
const dato = h => { try { const p = JSON.parse(decodeURIComponent(escape(atob(h.replace(/-/g, '+').replace(/_/g, '/'))))); return /^casa-[0-9a-f]{32}$/.test(p.c) && p.k ? p : null; } catch (e) { return null; } };
const est = t => $('est').textContent = t;

async function manda(o) {
  const iv = crypto.getRandomValues(new Uint8Array(12)), c = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, llave, new TextEncoder().encode(JSON.stringify({ ...o, por: 'C' })))), u = new Uint8Array(12 + c.length); u.set(iv); u.set(c, 12);
  const t = b64(u), id = Math.random().toString(36).slice(2, 10), n = Math.ceil(t.length / 3000);
  for (let i = 0; i < n; i++) { const r = await fetch(BASE + '/' + P.c, { method: 'POST', body: `${id}.${i}.${n}.${t.slice(i * 3000, i * 3000 + 3000)}` }); if (!r.ok) throw new Error(r.status === 429 ? 'Muchos mensajes seguidos. Prueben en un rato.' : 'No se pudo mandar.'); }
}
const partes = {};
async function llega(m) {
  const [id, i, n, d] = String(m).split('.'); if (!d || +n > 40) return; const p = partes[id] || (partes[id] = {}); p[i] = d; if (Object.keys(p).length < +n) return; delete partes[id];
  let o; try { const u = de64(Array.from({ length: +n }, (_, j) => p[j]).join('')); o = JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: u.subarray(0, 12) }, llave, u.subarray(12)))); } catch (e) { return; }
  if (o.por !== 'T') return; if (!contesto) { contesto = true; siToca(); } est('Conectado con la tablet.'); if (o.q === 'copia') return recibe(o.u); if (o.q === 'copiano') { pideC = false; return dice('La tablet no pudo hacer la copia. Prueben más tarde.'); } if (o.q === 'ok' && mias[o.id]) { mias[o.id].ya = true; pinta(); } if (o.q === 'lista' && Array.isArray(o.l)) { L = o.l; L.forEach(x => delete mias[x.id]); Object.keys(mias).forEach(k => { if (mias[k].ya) delete mias[k]; }); pinta(); }
}
function abre() {
  if (es) es.close(); es = new EventSource(`${BASE}/${P.c}/sse`); es.onopen = () => { contesto = false; manda({ q: 'pide' }).catch(() => { }); setTimeout(() => { if (!contesto) est('La tablet no contesta ahora. Lo que manden le llega cuando se conecte, hasta 12 horas después.'); }, 8000); };
  es.onmessage = e => { try { const d = JSON.parse(e.data); if (d.event === 'message') llega(d.message); } catch (x) { } }; es.onerror = () => { es.close(); est('Sin conexión. Reintentando…'); clearTimeout(tCorte); tCorte = setTimeout(abre, 6000); };
}
function fila(x, estado) {
  const d = document.createElement('div'); d.className = 'nt'; if (/^data:image\/png;base64,/.test(x.img || '')) { const i = new Image(); i.src = x.img; i.alt = 'Dibujo'; d.append(i); } else d.append(x.dib ? 'Un dibujo' : x.txt || '');
  const p = document.createElement('div'); p.append(`${x.de}, ${new Date(x.t).toLocaleString('es-CR', { weekday: 'short', hour: 'numeric', minute: '2-digit' })}${estado ? '. ' + estado : ''}`);
  if (!estado) { const b = document.createElement('button'); b.textContent = 'Quitar'; b.onclick = async () => { b.disabled = true; try { await manda({ q: 'quita', id: x.id }); } catch (e) { b.disabled = false; est(e.message); } }; p.append(b); } d.append(p); return d;
}
function pinta() { const e = Object.values(mias); $('li').replaceChildren(...e.map(x => fila(x, x.ya ? 'Ya está en la pared' : 'Enviada')), ...L.map(x => fila(x))); if (!e.length && !L.length) { const p = document.createElement('p'); p.className = 'vac'; p.textContent = 'No hay notitas.'; $('li').append(p); } }
/* Copia de seguridad: se guarda sola en este celular, como mucho una vez al día */
let copia = null, pideC = false; const bd = () => new Promise((ok, no) => { const r = indexedDB.open('casa', 1); r.onupgradeneeded = () => r.result.createObjectStore('c'); r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error); });
const bdUsa = async (modo, f) => { const b = await bd(); return new Promise((ok, no) => { const t = b.transaction('c', modo), q = f(t.objectStore('c')); t.oncomplete = () => { ok(q.result); b.close(); }; t.onerror = t.onabort = () => no(t.error); }); };
const dice = t => $('co').textContent = t, cuenta = d => `${(d.vinos || []).length} vinos, ${(d.discos || []).length} discos, ${(d.notas || []).length} notas y ${((d.s || {}).bags || []).length} bolsas de café`;
const pintaC = () => { $('c-g').hidden = !copia; dice(copia ? `Última copia en este celular: ${new Date(copia.t).toLocaleString('es-CR', { day: 'numeric', month: 'long', hour: 'numeric', minute: '2-digit' })}. ${cuenta(copia)}.` : 'Este celular todavía no tiene una copia.'); };
const siToca = () => { if (!copia || Date.now() - copia.t > 20 * 36e5) pideCopia(); };
async function pideCopia() { if (pideC) return; pideC = true; dice('Pidiendo la copia a la tablet…'); setTimeout(() => { if (pideC) { pideC = false; pintaC(); } }, 60000); try { await manda({ q: 'respalda' }); } catch (e) { pideC = false; pintaC(); } }
async function recibe(urls) {
  if (!Array.isArray(urls) || !urls.length || urls.length > 12 || !urls.every(z => String(z).startsWith(BASE + '/file/'))) return; try {
    const B = []; for (const z of urls) { const r = await fetch(z); if (!r.ok) throw 0; B.push(new Uint8Array(await r.arrayBuffer())); } const u = new Uint8Array(B.reduce((s, b) => s + b.length, 0)); let o = 0; B.forEach(b => { u.set(b, o); o += b.length; });
    const d = JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: u.subarray(0, 12) }, llave, u.subarray(12)))); if (d.casa !== 1) throw 0; await bdUsa('readwrite', s => { if (copia) s.put(copia, 'antes'); return s.put(d, 'ultima'); }); copia = d; pideC = false; pintaC(); manda({ q: 'respok' }).catch(() => { });
  } catch (e) { pideC = false; dice('No se pudo guardar la copia en este celular. Prueben "Hacer ahora".'); }
}
async function mandaCopia(d) {
  $('c-op').hidden = true; dice('Mandando la copia a la tablet…'); try {
    const iv = crypto.getRandomValues(new Uint8Array(12)), c = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, llave, new TextEncoder().encode(JSON.stringify(d)))), u = new Uint8Array(12 + c.length); u.set(iv); u.set(c, 12); const urls = [];
    for (let i = 0; i < u.length; i += 1900000) { const r = await fetch(`${BASE}/${P.c}?filename=copia.bin`, { method: 'POST', body: u.slice(i, i + 1900000) }), z = await r.json(); if (!r.ok || !z.attachment) throw 0; urls.push(z.attachment.url); } await manda({ q: 'restaura', u: urls }); dice('Listo. Confirmen en la tablet.');
  } catch (e) { dice('No se pudo mandar. Prueben de nuevo.'); }
}
$('c-h').onclick = pideCopia; $('c-r').onclick = () => $('c-op').hidden = !$('c-op').hidden; $('c-u').onclick = () => copia ? mandaCopia(copia) : dice('Este celular todavía no tiene una copia.'); $('c-a').onclick = () => $('c-f').click();
$('c-f').onchange = async () => { const f = $('c-f').files[0]; $('c-f').value = ''; if (!f) return; try { const d = JSON.parse(await f.text()); if (d.casa !== 1) throw 0; mandaCopia(d); } catch (e) { dice('Ese archivo no es una copia de Casa.'); } };
$('c-g').onclick = () => { const a = document.createElement('a'), u = URL.createObjectURL(new Blob([JSON.stringify(copia)], { type: 'application/json' })); a.href = u; a.download = `Casa copia ${new Date(copia.t).toLocaleDateString('sv')}.json`; a.click(); setTimeout(() => URL.revokeObjectURL(u), 20000); };
function modo(d) { dib = d; $('tx').hidden = d; $('cv').hidden = $('bo').hidden = !d; $('m-t').setAttribute('aria-pressed', !d); $('m-d').setAttribute('aria-pressed', d); }
$('m-t').onclick = () => modo(false); $('m-d').onclick = () => modo(true);
const x = $('cv').getContext('2d'); let a = null; x.lineCap = x.lineJoin = 'round'; x.strokeStyle = '#ecd08e'; x.lineWidth = 7;
const at = e => { const r = $('cv').getBoundingClientRect(); return [(e.clientX - r.left) * 720 / r.width, (e.clientY - r.top) * 405 / r.height]; }, raya = b => { x.beginPath(); x.moveTo(a[0], a[1]); x.lineTo(b[0], b[1]); x.stroke(); a = b; };
$('cv').onpointerdown = e => { a = at(e); hay = true; try { $('cv').setPointerCapture(e.pointerId); } catch (z) { } raya([a[0] + .1, a[1]]); }; $('cv').onpointermove = e => { if (a) raya(at(e)); }; $('cv').onpointerup = $('cv').onpointercancel = () => a = null; $('bo').onclick = () => { x.clearRect(0, 0, 720, 405); hay = false; };
$('en').onclick = async () => {
  const o = { id: 'n' + Date.now() + Math.random().toString(36).slice(2, 6), t: Date.now(), de: P.n[quien] || P.n[0] || 'Celular' };
  if (dib) { if (!hay) return est('Todavía no hay nada dibujado.'); const c = document.createElement('canvas'); c.width = 384; c.height = 216; c.getContext('2d').drawImage($('cv'), 0, 0, 384, 216); o.img = c.toDataURL('image/png'); } else { o.txt = $('tx').value.trim(); if (!o.txt) return est('Escriban algo primero.'); }
  $('en').disabled = true; try { mias[o.id] = o; await manda({ q: 'nota', o }); if (dib) $('bo').click(); else $('tx').value = ''; pinta(); } catch (e) { delete mias[o.id]; est(e instanceof TypeError ? (navigator.onLine === false ? 'No hay internet.' : 'Todavía no se puede mandar desde el celular: falta cambiar el servicio de mensajes. La nota sigue escrita.') : e.message); } $('en').disabled = false;
};
async function arranca() {
  const h = dato(location.hash.slice(1)); if (h) pon('casa-par', location.hash.slice(1)); P = h || dato(lee('casa-par') || '');
  if (!P) { est('Para conectar este celular, abran Casa en la tablet, toquen "Celular" y escaneen el código.'); return; }
  P.n = (P.n || []).filter(z => typeof z === 'string'); if (!location.hash) history.replaceState(null, '', location.search + '#' + lee('casa-par'));   // así el ícono de inicio guarda la conexión
  llave = await crypto.subtle.importKey('raw', de64(P.k), 'AES-GCM', false, ['encrypt', 'decrypt']); $('app').hidden = false; $('yo').hidden = P.n.length < 2;
  $('yo').replaceChildren(...P.n.map((n, i) => { const b = document.createElement('button'); b.textContent = 'Soy ' + n; b.setAttribute('aria-pressed', i === quien); b.onclick = () => { quien = i; pon('casa-yo', i); [...$('yo').children].forEach((c, j) => c.setAttribute('aria-pressed', j === i)); }; return b; })); pinta(); try { copia = await bdUsa('readonly', s => s.get('ultima')); if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(() => { }); } catch (e) { } pintaC(); abre();
}
document.addEventListener('visibilitychange', () => { if (!document.hidden && P) abre(); }); addEventListener('hashchange', () => location.reload());
arranca();
}
