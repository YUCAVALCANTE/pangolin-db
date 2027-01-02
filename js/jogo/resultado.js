// Pangolin.db: como o resultado do banco aparece. Documentos, linhas, respostas do Redis, plano e erro; e embaixo o MEDIDOR em mosaico:
// uma pedra por documento, acesa quando o banco a leu e dourada quando ela serviu. A conta vai sempre escrita ao lado.
import { tx, L } from './i18n.js';
import { h, s, rico, junto } from './ui.js';
import { colorir } from './editor.js';
import { mostra } from '../motor/doc.js';
import { mostraG } from '../motor/grafo.js';
import { mostraKv } from '../motor/kv.js';
import { criarGrafo } from '../motor/grafo.js';
import { sementesGrafo } from '../motor/sementes.js';

const LING = { doc: 'js', kv: 'kv', col: 'cql', grafo: 'cy' };
export const lingua = m => LING[m] || 'js';
const regiao = (rot, ...k) => h('div', { class: 'tab-rolagem', tabindex: '0', role: 'region', 'aria-label': rot }, ...k);
const pl = (n, um, dois) => `${n.toLocaleString(L('pt-BR', 'en-GB'))} ${n === 1 ? um : dois}`;
const sorteio = i => { let a = (i * 2654435761) >>> 0; a ^= a >>> 15; a = Math.imul(a, 0x2c1b3c6d); a ^= a >>> 12; return (a >>> 0) / 4294967296; };

// ---------- pedras ----------
// uma pedra torta, sempre a mesma para o mesmo lugar
function pedra(x, y, l, i) { const j = k => (sorteio(i * 7 + k) - .5) * l * .2; return `M${(x + j(1)).toFixed(1)} ${(y + j(2)).toFixed(1)}L${(x + l + j(3)).toFixed(1)} ${(y + j(4)).toFixed(1)}L${(x + l + j(5)).toFixed(1)} ${(y + l + j(6)).toFixed(1)}L${(x + j(7)).toFixed(1)} ${(y + l + j(8)).toFixed(1)}Z`; }
export function mosaico(total, lidas, serviram, { larg = 40 } = {}) {
  const por = Math.max(1, Math.ceil(total / 480)), n = Math.ceil(total / por), c = Math.min(larg, Math.max(12, n)), lado = 14, passo = 17, lin = Math.max(1, Math.ceil(n / c));
  const est = new Uint8Array(n); lidas.forEach(i => { est[Math.floor(i / por)] |= 1; }); serviram.forEach(i => { est[Math.floor(i / por)] |= 2; });
  const d = ['', '', '', '', '', '']; for (let i = 0; i < n; i++) { const x = 2 + (i % c) * passo, y = 2 + Math.floor(i / c) * passo; d[est[i] & 2 ? 4 + (i % 2) : est[i] & 1 ? 2 + (i % 2) : i % 2] += pedra(x, y, lado, i); }
  const el = s('svg', { class: 'md-pedras', viewBox: `0 0 ${c * passo + 2} ${lin * passo + 2}`, 'aria-hidden': 'true', style: `max-width:${Math.max(180, c * 19)}px` }, d.map((p, k) => (p ? s('path', { d: p, class: `pd-${['fria', 'fria b', 'lida', 'lida b', 'boa', 'boa b'][k]}` }) : null)));
  return { el, por };
}
const legenda = itens => h('ul', { class: 'md-leg', 'aria-hidden': 'true' }, itens.map(([c, r]) => h('li', {}, s('svg', { viewBox: '0 0 18 18', width: 18, height: 18 }, s('path', { d: pedra(2, 2, 13, 3), class: `pd-${c}` })), r)));

function medidorDoc(l) {
  const M = mosaico(l.total, l.lidos || [], l.achados || []), ix = l.indice;
  const frase = l.total === 0 ? L('A coleção está vazia.', 'The collection is empty.')
    : l.coberta ? L(`Abriu **nenhum** dos ${pl(l.total, 'documento', 'documentos')}: o índice \`${ix}\` já tinha a resposta inteira.`, `Opened **none** of the ${pl(l.total, 'document', 'documents')}: index \`${ix}\` already had the whole answer.`)
    : L(`Leu **${l.docs.toLocaleString('pt-BR')}** de ${pl(l.total, 'documento', 'documentos')}${l.saida != null ? ` e, no fim das etapas, devolveu **${l.saida.toLocaleString('pt-BR')}**` : l.devolvidos != null ? ` e devolveu **${l.devolvidos.toLocaleString('pt-BR')}**` : ''}. ${ix ? `Entrou pelo índice \`${ix}\`, olhando ${pl(l.chaves, 'chave', 'chaves')}.` : 'Nenhum índice ajudou.'}${l.ordenou ? ' Ordenou tudo na memória.' : ''}`, `Read **${l.docs.toLocaleString('en-GB')}** of ${pl(l.total, 'document', 'documents')}${l.saida != null ? ` and, after all the stages, returned **${l.saida.toLocaleString('en-GB')}**` : l.devolvidos != null ? ` and returned **${l.devolvidos.toLocaleString('en-GB')}**` : ''}. ${ix ? `It went in through index \`${ix}\`, looking at ${pl(l.chaves, 'key', 'keys')}.` : 'No index helped.'}${l.ordenou ? ' It sorted everything in memory.' : ''}`);
  return h('div', { class: 'medidor' }, h('p', { class: 'md-tit' }, L('Medidor', 'Meter')), rico(frase, 'p', { class: 'md-frase' }), l.total ? M.el : null,
    l.total ? legenda([['fria', L('nem olhou', 'not looked at')], ['lida', L('leu à toa', 'read for nothing')], ['boa', L('serviu', 'useful')]]) : null, M.por > 1 ? h('p', { class: 'small' }, L(`Cada pedra vale ${M.por} documentos.`, `Each stone stands for ${M.por} documents.`)) : null);
}
const TIPOKV = () => ({ s: L('texto', 'string'), h: 'hash', l: L('lista', 'list'), z: L('conjunto em ordem', 'sorted set'), set: L('conjunto', 'set') });
function valorKv(c) { const v = c.v; if (c.t === 's') return String(v); if (Array.isArray(v)) return v.map(x => (Array.isArray(x) ? `${x[0]} ${x[1]}` : String(x))).join(' · '); return Object.entries(v || {}).map(([k, x]) => `${k}: ${x}`).join(' · '); }
function prateleiraKv(l) {
  const ks = l.chaves.slice(0, 14);
  return h('div', { class: 'medidor' }, h('p', { class: 'md-tit' }, L('O bolso agora', 'The pocket now')), ks.length ? h('ul', { class: 'bolsos' }, ks.map(c => h('li', { class: c.ttl != null ? 'com-prazo' : '' }, h('code', {}, c.k), h('span', { class: 'bl-v' }, valorKv(c)), h('small', {}, TIPOKV()[c.t] || c.t, ' · ', c.ttl == null ? L('sem prazo', 'no deadline') : L(`some em ${c.ttl.toLocaleString('pt-BR')} s`, `gone in ${c.ttl.toLocaleString('en-GB')} s`))))) : h('p', { class: 'small' }, L('Vazio: nenhuma chave guardada.', 'Empty: no keys stored.')),
    l.chaves.length > 14 ? h('p', { class: 'small' }, L(`e mais ${l.chaves.length - 14} chaves`, `and ${l.chaves.length - 14} more keys`)) : null);
}
const limpaK = k => String(k).replace(/T00:00:00\.000Z/g, '').split('|').join(' · ');
function prateleiraCol(l) {
  const lida = new Map((l.parts || []).map(p => [p.k, p])), todas = [...(l.todas || [])].sort((a, b) => lida.has(b.k) - lida.has(a.k) || b.linhas - a.linhas), mostraN = todas.slice(0, 10), max = Math.max(1, ...todas.map(p => p.linhas));
  const frase = L(`Abriu **${l.parts.length}** de ${pl(l.nparts, 'prateleira', 'prateleiras')} e leu **${l.lidas.toLocaleString('pt-BR')}** de ${pl(l.total, 'linha', 'linhas')}, em ${pl(l.placas?.length || 0, 'servidor', 'servidores')}.`, `Opened **${l.parts.length}** of ${pl(l.nparts, 'shelf', 'shelves')} and read **${l.lidas.toLocaleString('en-GB')}** of ${pl(l.total, 'row', 'rows')}, on ${pl(l.placas?.length || 0, 'server', 'servers')}.`);
  return h('div', { class: 'medidor' }, h('p', { class: 'md-tit' }, L('Medidor', 'Meter')), rico(frase, 'p', { class: 'md-frase' }), h('ul', { class: 'estantes' }, mostraN.map(p => { const q = lida.get(p.k), n = Math.max(1, Math.min(26, Math.round(p.linhas / max * 26))), on = q ? Math.max(q.lidas ? 1 : 0, Math.round((q.lidas ?? p.linhas) / p.linhas * n)) : 0;
    const a = Array.from({ length: n }, (_, i) => i); return h('li', { class: q ? 'aberta' : '' }, h('code', {}, limpaK(p.k)), s('svg', { class: 'es-pedras', viewBox: `0 0 ${26 * 15} 16`, 'aria-hidden': 'true' }, a.map(i => s('path', { d: pedra(1 + i * 15, 2, 12, i + 31), class: `pd-${i < on ? 'boa' : 'fria'}` }))), h('small', {}, q ? L(`${q.lidas ?? p.linhas} de ${p.linhas} lidas`, `${q.lidas ?? p.linhas} of ${p.linhas} read`) : L(`${p.linhas} ${p.linhas === 1 ? 'linha' : 'linhas'}, fechada`, `${p.linhas} ${p.linhas === 1 ? 'row' : 'rows'}, closed`))); })),
    todas.length > 10 ? h('p', { class: 'small' }, L(`e mais ${todas.length - 10} prateleiras`, `and ${todas.length - 10} more shelves`)) : null);
}
export function medidor(l, extra) {
  if (!l) return null;
  if (l.tipo === 'doc') return medidorDoc(l);
  if (l.tipo === 'kv') return prateleiraKv(l);
  if (l.tipo === 'col') return l.nparts ? prateleiraCol(l) : null;
  if (l.tipo === 'grafo') return h('div', { class: 'medidor' }, h('p', { class: 'md-tit' }, L('Medidor', 'Meter')), rico(L(`Passou por **${l.nos}** de ${pl(l.totalN, 'nó', 'nós')} e **${l.rels}** de ${pl(l.totalR, 'relação', 'relações')}.`, `Went through **${l.nos}** of ${pl(l.totalN, 'node', 'nodes')} and **${l.rels}** of ${pl(l.totalR, 'relationship', 'relationships')}.`), 'p', { class: 'md-frase' }), extra || null);
  return null;
}

// ---------- grafo ----------
const nomeNo = n => String(n.p.nome ?? n.p.name ?? n.p.numero ?? n.p.number ?? n.p.titulo ?? n.p.title ?? n.id);
export function fotoDe(antes) { const g = criarGrafo({ sementes: sementesGrafo }); g.rodar(antes); return g.foto(); }
const arranjos = new Map();
function arranjar(F) { // molas, com partida fixa: o mesmo grafo cai sempre no mesmo desenho; no celular, ele fica em pé
  const cel = matchMedia('(max-width: 620px)').matches, k = JSON.stringify([cel, F.nos.map(n => nomeNo(n)), F.rels.map(r => [r.a, r.b])]); if (arranjos.has(k)) return arranjos.get(k);
  const n = F.nos.length, ix = new Map(F.nos.map((x, i) => [x.id, i])), P = F.nos.map((_, i) => ({ x: Math.cos(i / n * 6.283) * 200 + sorteio(i) * 20, y: Math.sin(i / n * 6.283) * 130 + sorteio(i + 99) * 20 })), E = F.rels.map(r => [ix.get(r.a), ix.get(r.b)]);
  for (let t = 0; t < 500; t++) { const f = 1 - t / 500, V = P.map(() => [0, 0]); for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) { const dx = P[i].x - P[j].x || .1, dy = (P[i].y - P[j].y) * 1.35 || .1, d2 = dx * dx + dy * dy, q = 15000 / d2, d = Math.sqrt(d2); V[i][0] += dx / d * q; V[i][1] += dy / d * q; V[j][0] -= dx / d * q; V[j][1] -= dy / d * q; } for (const [a, b] of E) { const dx = P[b].x - P[a].x, dy = P[b].y - P[a].y, d = Math.hypot(dx, dy) || 1, q = (d - 130) * .09; V[a][0] += dx / d * q; V[a][1] += dy / d * q; V[b][0] -= dx / d * q; V[b][1] -= dy / d * q; } P.forEach((p, i) => { p.x += Math.max(-14, Math.min(14, V[i][0] - p.x * .012)) * f; p.y += Math.max(-14, Math.min(14, V[i][1] - p.y * .02)) * f; }); }
  const x0 = Math.min(...P.map(p => p.x)), x1 = Math.max(...P.map(p => p.x)), y0 = Math.min(...P.map(p => p.y)), y1 = Math.max(...P.map(p => p.y)), ex = Math.min(1.35, 580 / Math.max(1, x1 - x0)), ey = Math.min(1.35, 310 / Math.max(1, y1 - y0)); if (cel) return emPe(k, F, P); const W = Math.max(360, (x1 - x0) * ex + 130), H = (y1 - y0) * ey + 84, mx = (W - (x1 - x0) * ex) / 2; const R = { P: P.map(p => ({ x: mx + (p.x - x0) * ex, y: 42 + (p.y - y0) * ey })), W, H }; arranjos.set(k, R); return R;
}
// em pé: deita o desenho de lado (x vira y), encaixa em 300 de largura e afasta as placas que se tocam
function emPe(k, F, P) {
  const W = 300, lg = F.nos.map(n => Math.max(54, nomeNo(n).length * 9.4 + 26) / 2 + 4), px = P.map(p => p.y), py = P.map(p => -p.x), nx = Math.min(...px), xx = Math.max(...px), ny = Math.min(...py), xy = Math.max(...py), H0 = Math.min(460, Math.max(150, F.nos.length * 62));
  const Q = P.map((_, i) => ({ x: lg[i] + (px[i] - nx) / Math.max(1, xx - nx) * (W - 2 * lg[i]), y: 26 + (py[i] - ny) / Math.max(1, xy - ny) * H0 }));
  for (let t = 0; t < 200; t++) for (let i = 0; i < Q.length; i++) for (let j = i + 1; j < Q.length; j++) { const a = Q[i], b = Q[j], dy = b.y - a.y; if (Math.abs(b.x - a.x) < lg[i] + lg[j] + 8 && Math.abs(dy) < 58) { const e = (58 - Math.abs(dy)) / 2 + .1, sg = dy >= 0 ? 1 : -1; a.y -= e * sg; b.y += e * sg; } }
  const y0 = Math.min(...Q.map(q => q.y)) - 26; Q.forEach(q => { q.y -= y0; }); const R = { P: Q, W, H: Math.max(...Q.map(q => q.y)) + 26 }; arranjos.set(k, R); return R;
}
const CORES = 5;
export function quadroGrafo(F, { legenda: lg, acesos, tocar } = {}) {
  const { P, W, H } = arranjar(F), ix = new Map(F.nos.map((x, i) => [x.id, i])), rot = [...new Set(F.nos.map(n => n.r[0]))], on = new Set(acesos?.n || []), botoes = new Map(), larg = n => Math.max(54, nomeNo(n).length * 9.4 + 26), pares = new Map();
  const caixa = F.nos.map((n, i) => [P[i].x, P[i].y, larg(n) / 2 + 7, 25]);
  // a linha que passaria por trás de uma placa que não é dela faz uma curva em volta
  const curva = (a, b, ia, ib) => { const dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy) || 1, px = -dy / d, py = dx / d, mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2; for (const k of [0, 30, -30, 50, -50, 75, -75, 100, -100, 130, -130, 165, -165, 200, -200]) { const cx = mx + px * k, cy = my + py * k; if (k && (mx + px * k / 2 < 6 || mx + px * k / 2 > W - 6 || my + py * k / 2 < 6 || my + py * k / 2 > H - 6)) continue; let bate = false; for (let t = .04; t < 1 && !bate; t += .04) { const x = (1 - t) ** 2 * a.x + 2 * t * (1 - t) * cx + t * t * b.x, y = (1 - t) ** 2 * a.y + 2 * t * (1 - t) * cy + t * t * b.y; bate = caixa.some(([u, v, l, h], i) => i !== ia && i !== ib && Math.abs(x - u) < l && Math.abs(y - v) < h); } if (!bate) return { k, cx, cy }; } return { k: 0, cx: mx, cy: my }; };
  const arestas = F.rels.map(r => { const a = P[ix.get(r.a)], b = P[ix.get(r.b)], Q = curva(a, b, ix.get(r.a), ix.get(r.b)); if (Q.k) { const fim = larg(F.nos[ix.get(r.b)]) / 2 + 5, ini = larg(F.nos[ix.get(r.a)]) / 2, dir = (p, l, al) => { const x = Q.cx - p.x, y = Q.cy - p.y, d = Math.hypot(x, y) || 1, u = x / d, v = y / d, f = Math.min(Math.abs(l / (u || 1e-6)), Math.abs(al / (v || 1e-6))); return [p.x + u * f, p.y + v * f, -u, -v]; }, [x1, y1] = dir(a, ini, 20), [x2, y2, ux, uy] = dir(b, fim, 24), ps = Object.entries(r.p), tx0 = ps.length ? String(ps[0][1]) + (/^(horas|hours)$/.test(ps[0][0]) ? ' h' : '') : '', n = v => v.toFixed(1); return s('g', { class: 'gf-rel' }, s('path', { d: `M${n(x1)} ${n(y1)}Q${n(Q.cx)} ${n(Q.cy)} ${n(x2)} ${n(y2)}` }), s('path', { class: 'gf-seta', d: `M${n(x2)} ${n(y2)}l${n(-ux * 11 - uy * 6)} ${n(-uy * 11 + ux * 6)}l${n(uy * 12)} ${n(-ux * 12)}z` }), tx0 ? s('text', { x: n((x1 + x2) / 4 + Q.cx / 2), y: n((y1 + y2) / 4 + Q.cy / 2 + 4), 'text-anchor': 'middle' }, tx0) : null); }
    const lb = larg(F.nos[ix.get(r.b)]) / 2 + 5, la = larg(F.nos[ix.get(r.a)]) / 2, dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy) || 1, ux = dx / d, uy = dy / d; const corta = (l, al) => Math.min(Math.abs(l / (ux || 1e-6)), Math.abs(al / (uy || 1e-6))), fb = corta(lb, 24), fa = corta(la, 20), x1 = a.x + ux * fa, y1 = a.y + uy * fa, x2 = b.x - ux * fb, y2 = b.y - uy * fb; const ps = Object.entries(r.p), tx0 = ps.length ? String(ps[0][1]) + (/^(horas|hours)$/.test(ps[0][0]) ? ' h' : '') : ''; const k = [r.a, r.b].sort().join('-'), q = pares.get(k) || 0; pares.set(k, q + 1);
    return s('g', { class: 'gf-rel' }, s('path', { d: `M${x1.toFixed(1)} ${y1.toFixed(1)}L${x2.toFixed(1)} ${y2.toFixed(1)}` }), s('path', { class: 'gf-seta', d: `M${x2.toFixed(1)} ${y2.toFixed(1)}l${(-ux * 11 - uy * 6).toFixed(1)} ${(-uy * 11 + ux * 6).toFixed(1)}l${(uy * 12).toFixed(1)} ${(-ux * 12).toFixed(1)}z` }), tx0 ? s('text', { x: ((x1 + x2) / 2 - uy * 13).toFixed(1), y: ((y1 + y2) / 2 + ux * 13 + 4 + q * 14).toFixed(1), 'text-anchor': 'middle' }, tx0) : null); });
  const nos = F.nos.map((n, i) => { const w = larg(n), p = P[i], c = rot.indexOf(n.r[0]) % CORES, g = s('g', { class: `gf-no c${c}${on.has(n.id) ? ' aceso' : ''}`, transform: `translate(${p.x.toFixed(1)} ${p.y.toFixed(1)})` }, s('path', { d: placa(w, 36, i, c) }), s('text', { 'text-anchor': 'middle', y: 5.5 }, nomeNo(n)), tocar ? s('g', { class: 'gf-x', transform: `translate(${(w / 2 - 1).toFixed(1)} -19)`, 'aria-hidden': 'true' }, s('circle', { r: 10 }), s('path', { d: 'M-4 -4L4 4M4 -4L-4 4' })) : null); if (tocar) { const ativar = () => tocar(n, g); g.setAttribute('role', 'button'); g.setAttribute('tabindex', '0'); g.setAttribute('aria-pressed', 'false'); g.setAttribute('aria-label', `${nomeNo(n)}, ${n.r[0]}`); g.addEventListener('click', ativar); g.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); ativar(); } }); } botoes.set(n.id, g); return g; });
  const tipos = [...new Set(F.rels.map(r => r.t))], svg = s('svg', { class: 'gf', viewBox: `0 0 ${W.toFixed(0)} ${H.toFixed(0)}`, style: `max-width:${Math.round(W * 1.15)}px`, ...(tocar ? { role: 'group', 'aria-label': L('Grafo: toque nos nós', 'Graph: tap the nodes') } : { 'aria-hidden': 'true' }) }, arestas, nos);
  const el = h('figure', { class: 'quadro q-grafo' }, h('figcaption', {}, lg ? tx(lg) : L('O grafo', 'The graph')), regiao(L('Desenho do grafo', 'Graph drawing'), svg), h('ul', { class: 'gf-leg' }, rot.map((r, i) => h('li', {}, s('svg', { viewBox: '-14 -10 28 20', width: 28, height: 20, 'aria-hidden': 'true', class: `gf-no c${i % CORES}` }, s('path', { d: placa(24, 16, i, i % CORES) })), h('code', {}, `:${r}`))), h('li', {}, L(tipos.length === 1 ? 'seta: ' : 'setas: ', tipos.length === 1 ? 'arrow: ' : 'arrows: '), h('code', {}, tipos.join(', ')))),
    h('details', { class: 'gf-lista' }, h('summary', {}, L('Ver como lista', 'See as a list')), h('ul', {}, F.rels.map(r => { const a = F.nos[ix.get(r.a)], b = F.nos[ix.get(r.b)], ps = Object.entries(r.p).map(([k, v]) => `${k}: ${v}`).join(', '); return h('li', {}, `${nomeNo(a)} → ${nomeNo(b)} (${r.t}${ps ? `, ${ps}` : ''})`); }))));
  return { el, botoes, nomeNo };
}
// cada tipo de nó tem uma forma de placa, além da cor: reta, chanfrada, sextavada, losango largo, recortada
function placa(w, a, i, c) { const x = w / 2, y = a / 2, j = k => (sorteio(i * 5 + k) - .5) * 3, q = c === 1 ? a * .32 : c === 2 ? a * .5 : c === 3 ? a * .18 : 0; if (c === 1 || c === 3) return `M${-x + q} ${-y}H${x - q}L${x} ${-y + q}V${y - q}L${x - q} ${y}H${-x + q}L${-x} ${y - q}V${-y + q}Z`; if (c === 2) return `M${-x + q * .6} ${-y}H${x - q * .6}L${x + 4} 0L${x - q * .6} ${y}H${-x + q * .6}L${-x - 4} 0Z`; return `M${-x + j(1)} ${-y + j(2)}L${x + j(3)} ${-y + j(4)}L${x + j(5)} ${y + j(6)}L${-x + j(7)} ${y + j(8)}Z`; }

// ---------- respostas ----------
const MAXD = 12;
let quadro = 0;
const docs = ds => { const ds1 = ds.slice(0, MAXD); return h('div', { class: 'docs', tabindex: '0', role: 'region', 'aria-label': L(`Documentos, quadro ${++quadro}`, `Documents, panel ${quadro}`) }, ds1.map(d => h('pre', { class: 'doc' }, h('code', {}, colorir(curto(d), 'js')))), ds.length > MAXD ? h('p', { class: 'small' }, L(`e mais ${pl(ds.length - MAXD, 'documento', 'documentos')}`, `and ${pl(ds.length - MAXD, 'more document', 'more documents')}`)) : null, ds.length ? null : h('p', { class: 'small' }, L('Nenhum documento.', 'No documents.'))); };
// documento que cabe numa linha fica numa linha: dá para comparar um com o outro
function curto(d) { const t = mostra(d), u = t.replace(/\n\s*/g, ' '); return u.length <= 74 ? junto(u) : t; }
const celula = v => (v === null || v === undefined ? h('span', { class: 'na' }, 'null') : typeof v === 'object' ? mostraG(v) : String(v));
const linhas = x => regiao(L('Linhas devolvidas', 'Rows returned'), h('table', { class: 'tab-papel tab-r' }, h('caption', {}, h('span', { class: 'tab-tam' }, pl(x.linhas.length, L('linha', 'row'), L('linhas', 'rows')))), h('thead', {}, h('tr', {}, x.nomes.map((n, j) => h('th', { scope: 'col', class: x.linhas.length && x.linhas.every(l => typeof l[j] === 'number' || l[j] == null) && x.linhas.some(l => typeof l[j] === 'number') ? 'num' : null }, n)))), h('tbody', {}, x.linhas.slice(0, 20).map(l => h('tr', {}, l.map(v => h('td', { class: typeof v === 'number' ? 'num' : null }, celula(v))))), x.linhas.length > 20 ? h('tr', { class: 'mais' }, h('td', { colspan: x.nomes.length }, L(`e mais ${pl(x.linhas.length - 20, 'linha', 'linhas')}`, `and ${pl(x.linhas.length - 20, 'more row', 'more rows')}`))) : null)));
const AJUDA = [
  [/E11000/, () => L('Já existe um documento com este valor num campo que não aceita repetido.', 'A document with this value already exists in a field that takes no repeats.')],
  [/is not a function/, () => L('Este comando não existe com este nome. Confira as letras maiúsculas: `insertOne`, `updateMany`.', 'No command goes by that name. Check the capital letters: `insertOne`, `updateMany`.')],
  [/is not defined/, () => L('O nome foi lido como uma variável. Texto precisa de aspas: `\'vaso\'`.', 'The name was read as a variable. Text needs quotes: `\'vaso\'`.')],
  [/ALLOW FILTERING/, () => L('A pergunta não traz a chave de partição inteira. O Cassandra teria de olhar prateleira por prateleira, e por isso se recusa.', 'The question doesn\'t carry the whole partition key. Cassandra would have to look shelf by shelf, so it refuses.')],
  [/WRONGTYPE/, () => L('Esta chave guarda outro tipo de valor. Cada tipo tem os seus comandos.', 'This key holds another type of value. Each type has its own commands.')],
  [/but not on this bench/, () => L('Este comando existe no banco de verdade, mas não nesta bancada.', 'This command exists in the real database, but not on this bench.')],
  [/unknown command/, () => L('O Redis não conhece este comando. Confira a grafia.', 'Redis doesn\'t know this command. Check the spelling.')],
  [/wrong number of arguments/, () => L('Falta ou sobra alguma coisa neste comando.', 'Something is missing from this command, or there\'s too much.')],
  [/failed validation/, () => L('A regra da coleção recusou este documento.', 'The collection\'s rule refused this document.')],
  [/unknown operator/, () => L('Este operador não existe. Todos começam com `$`, e a grafia conta.', 'There\'s no such operator. They all start with `$`, and spelling counts.')],
  [/esperava|expected|Unexpected|unexpected|no viable|Invalid input|SyntaxException/i, () => L('O banco não conseguiu ler esta parte. Procure vírgula, chave, parêntese ou aspas faltando.', 'The database couldn\'t read this part. Look for a missing comma, brace, bracket or quote.')],
  [/___/, () => L('Ainda há uma lacuna `___` para preencher.', 'There\'s still a `___` blank to fill in.')],
];
export const msgErro = m => (/^[^|\n]+\|[^|\n]+$/.test(m) ? L(...m.split('|')) : m);
function erro(e, cod) {
  const falta = /___/.test(cod || ''), aj = falta ? AJUDA.at(-1)[1]() : /[“”‘’]/.test(cod || '') ? L('Há aspas curvas (“ ”) no código. O banco só entende as retas: `\'` ou `"`. O teclado do celular às vezes troca sozinho.', 'There are curly quotes (“ ”) in the code. The database only understands straight ones: `\'` or `"`. Phone keyboards sometimes swap them.') : AJUDA.find(([r]) => r.test(e.msg))?.[1]();
  return h('div', { class: 'quadro q-erro' }, h('p', { class: 'q-tit' }, h('span', { 'aria-hidden': 'true' }, '✕ '), e.linha ? L(`Parou na linha ${e.linha}`, `Stopped at line ${e.linha}`) : L('O banco recusou', 'The database refused')), aj ? rico(aj) : null, h('pre', { class: 'saida', tabindex: '0', role: 'region', 'aria-label': L('Mensagem do banco', 'Database message') }, (e.nome && e.nome !== 'SyntaxError' ? `${e.nome}: ` : '') + msgErro(e.msg)));
}
function feito(v) {
  if (v.n != null) return L(`Pronto: ${pl(v.n, 'gravação', 'gravações')}.`, `Done: ${pl(v.n, 'write', 'writes')}.`);
  const o = v.v || {}; if (o.matchedCount != null) return L(`Achou ${o.matchedCount} e mudou ${o.modifiedCount}.`, `Matched ${o.matchedCount} and changed ${o.modifiedCount}.`) + (o.upsertedCount ? L(' Criou 1.', ' Created 1.') : '');
  if (o.deletedCount != null) return L(`Apagou ${o.deletedCount}.`, `Deleted ${o.deletedCount}.`); if (o.insertedIds) return L(`Gravou ${Object.keys(o.insertedIds).length}.`, `Saved ${Object.keys(o.insertedIds).length}.`); if (o.insertedId !== undefined) return L('Gravou 1.', 'Saved 1.');
  return typeof v.v === 'string' ? v.v : v.v ? mostra(v.v).replace(/\n\s*/g, ' ') : L('Pronto.', 'Done.');
}
const titulo = x => h('p', { class: 'q-tit' }, x);
export function mostraSaida(r, cod) {
  const out = []; let kv = null;
  for (const x of r.sai) {
    if (x.t === 'relogio' && !r.sai.some(y => y.t === 'kv')) { const d = x.s / 86400; out.push(h('p', { class: 'feito' }, Number.isInteger(d) ? L(`… ${d === 1 ? 'passa 1 dia' : `passam ${d} dias`} …`, `… ${d === 1 ? '1 day goes' : `${d} days go`} by …`) : L(`… passam ${x.s} segundos …`, `… ${x.s} seconds go by …`))); continue; }
    if (x.t === 'kv' || x.t === 'relogio') { if (!kv) { kv = h('pre', { class: 'saida kv', tabindex: '0', role: 'region', 'aria-label': L('Conversa com o Redis', 'Redis session') }); out.push(h('div', { class: 'quadro q-saida' }, titulo(L('Resposta', 'Reply')), kv)); } if (x.t === 'relogio') { kv.append(h('span', { class: 'kv-rel' }, L(`… passam ${x.s ?? x.v ?? ''} segundos …\n`, `… ${x.s ?? x.v ?? ''} seconds go by …\n`))); continue; } kv.append(h('span', { class: 'kv-c' }, `${x.quem ? `${x.quem}` : ''}> ${x.cmd}\n`), h('span', { class: x.r.e ? 'kv-e' : 'kv-r' }, `${mostraKv(x.r)}\n`)); continue; }
    kv = null;
    if (x.t === 'docs') out.push(h('div', { class: 'quadro q-docs' }, titulo(pl(x.docs.length, L('documento', 'document'), L('documentos', 'documents'))), docs(x.docs)));
    else if (x.t === 'linhas') out.push(h('div', { class: 'quadro q-docs' }, linhas(x)));
    else if (x.t === 'erro') out.push(erro(x, cod));
    else if (x.t === 'ok') out.push(h('p', { class: 'feito' }, h('span', { 'aria-hidden': 'true' }, '✓ '), feito(x)));
    else if (x.t === 'plano') out.push(h('div', { class: 'quadro q-saida' }, titulo(L('O plano do banco', 'The database\'s plan')), h('pre', { class: 'saida', tabindex: '0', role: 'region', 'aria-label': L('Plano', 'Plan') }, mostra(x.v))));
    else out.push(h('div', { class: 'quadro q-saida' }, titulo(L('Resposta', 'Reply')), h('pre', { class: 'saida' }, typeof x.v === 'string' ? x.v : mostra(x.v))));
  }
  const e = r.sai.find(x => x.t === 'kv' && x.r.e), aj = e && AJUDA.find(([q]) => q.test(e.r.e))?.[1](); if (aj) out.push(h('div', { class: 'quadro q-erro' }, rico(aj)));
  return out;
}
