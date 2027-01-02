// Pangolin.db: a bancada. A pessoa prevê, escolhe, roda e compara. A conta é feita na hora, no aparelho: por um dos simuladores
// (js/motor/sims.js: cidades, festival, cópias…) ou pelo próprio motor do banco. Mesmas escolhas, mesmo resultado.
import { tx, L, getLang } from './i18n.js';
import { h, s, rico, limpar, anunciar } from './ui.js';
import { trecho } from './editor.js';
import { lingua, medidor, mosaico } from './resultado.js';
import { executar, lidas } from '../motor/rodar.js';
import { SIMS } from '../motor/sims.js';

const la = o => (o && typeof o === 'object' ? o[getLang()] ?? o.pt : o);
const nf = n => (+n).toLocaleString(L('pt-BR', 'en-GB'));
const CIDADE = () => [L('praça', 'plaza'), L('vale', 'valley'), L('costa', 'coast'), L('serra', 'ridge'), L('ilha', 'island')];

// ---------- o que se vê ----------
// as placas da praça: a altura da pilha é a carga, a linha é o limite de cada uma
// uma fiada de pedras empilhadas: larguras e cantos mudam, e as juntas de uma fiada não caem sobre as da outra
function fiada(x, y, larg, alt, k) {
  const r = i => { const q = Math.sin((k + i) * 78.233 + 3.1) * 43758.5453; return q - Math.floor(q); }, n = Math.max(2, Math.round(larg / 26)), c = [0]; for (let i = 1; i < n; i++) c.push((i + (k % 2 ? .22 : -.22) + (r(i) - .5) * .3) / n); c.push(1);
  return c.slice(1).map((b, i) => { const a = x + c[i] * larg + .8, z = x + b * larg - .8, t = y + .8 + r(i + 9) * 1.6, f = y + alt - .8, m = 2.6; return s('path', { class: `vp-c t${Math.floor(r(i + 20) * 3)}`, d: `M${a + m} ${t}L${z - m} ${t + r(i + 30) * 1.2}Q${z} ${t} ${z} ${t + m}L${z - r(i + 40)} ${f - m}Q${z} ${f} ${z - m} ${f}L${a + m} ${f}Q${a} ${f} ${a} ${f - m}L${a + r(i + 50)} ${t + m}Q${a} ${t} ${a + m} ${t}Z` }); });
}
// no celular, mais de cinco placas viram duas ou mais fileiras, para os números continuarem legíveis
function verPlacas(v) {
  const P = estreita() ? 5 : 99, partes = []; for (let i = 0; i < v.q.length; i += P) partes.push([i, v.q.slice(i, i + P)]);
  if (partes.length > 1 && partes.at(-1)[1].length < 3) { const [, u] = partes.pop(), a = partes.at(-1); const j = [...a[1], ...u], m = Math.ceil(j.length / 2); partes.splice(-1, 1, [a[0], j.slice(0, m)], [a[0] + m, j.slice(m)]); }
  const des = partes.map(([de, q]) => fileira(v, q, de)), lim = v.limite;
  return h('figure', { class: 'quadro vs' }, h('figcaption', {}, v.unid ? L('Chaves em cada placa', 'Keys on each slab') : L('Pedidos por minuto em cada placa', 'Orders per minute on each slab')), des,
    h('p', { class: 'visualmente-oculto' }, v.q.map((q, i) => `${L('placa', 'slab')} ${i + 1}: ${nf(q)}`).join('; '), '.'), h('p', { class: 'small' }, lim ? L(`A linha marca o limite de ${nf(lim)}. ◆ é onde a pergunta procura.`, `The line marks the limit of ${nf(lim)}. ◆ is where the question looks.`) : ''));
}
function fileira(v, Q, de) {
  const cel = estreita(), n = Q.length, lim = v.limite, max = Math.max(...v.q, lim || 0, 1), A = cel && v.q.length > 5 ? 100 : 150, larg = cel ? Math.min(86, 286 / n - 12) : Math.min(86, 560 / n), W = n * (larg + 14) + 14, alvo = new Set(v.alvo || []), y = x => 24 + A - x / max * A;
  const svg = s('svg', { class: 'vs-placas', viewBox: `0 0 ${W} ${A + 62}`, 'aria-hidden': 'true', style: `max-width:${Math.round(W * 1.25)}px` }, Q.map((q, i) => { const x = 14 + i * (larg + 14), cheio = lim && q > lim, k = q ? Math.max(1, Math.round(q / max * 10)) : 0;
    return s('g', { class: cheio ? 'cheia' : q ? '' : 'parada' }, Array.from({ length: k }, (_, j) => fiada(x + 3, y(0) - (j + 1) * (A / 10), larg - 6, A / 10, (i + de) * 31 + j * 7)), s('path', { class: 'vp-laje', d: `M${x} ${A + 26}h${larg}l-4 11h${-larg + 8}z` }), s('text', { x: x + larg / 2, y: y(0) - k * (A / 10) - 6, 'text-anchor': 'middle', class: 'vp-n' }, `${nf(q)}${cheio ? ' ✕' : ''}`), s('text', { x: x + larg / 2, y: A + 53, 'text-anchor': 'middle' }, `${n > 6 || cel && n > 4 ? '' : L('placa ', 'slab ')}${i + de + 1}${alvo.has(i + de) ? ' ◆' : ''}`)); }),
    lim ? s('path', { class: 'vp-lim', d: `M4 ${y(lim)}H${W - 4}` }) : null);
  return svg;
}
const estreita = () => matchMedia('(max-width: 620px)').matches;
// as cidades: uma faixa de tempo por cidade, com a gravação, os avisos viajando e as leituras
function verCidades(v) {
  const { s: S, n } = v, cel = estreita(), nomes = CIDADE(), T = Math.max(1, Math.min(S.fim, 2200)), X0 = cel ? 62 : 70, LX = cel ? 212 : 400, W = X0 + LX + 18, H = 34 + n * 58, x = t => X0 + Math.min(1, t / T) * LX, y = i => 34 + i * 58, el = [];
  if (v.corte) v.corte.lado.forEach(i => el.push(s('rect', { class: 'ct-corte', x: x(v.corte.de), y: y(i) - 21, width: x(v.corte.ate) - x(v.corte.de), height: 42 })));
  if (v.fora) el.push(s('rect', { class: 'ct-fora', x: x(v.fora.de), y: y(v.fora.i) - 21, width: x(v.fora.ate) - x(v.fora.de), height: 42 }));
  for (let i = 0; i < n; i++) el.push(s('path', { class: 'ct-faixa', d: `M${X0} ${y(i)}H${W - 10}` }), s('text', { x: 2, y: y(i) + 5, class: 'ct-nome' }, nomes[i]));
  S.recados.filter(r => r.tipo !== 'le' && r.de !== r.para).forEach(r => el.push(s('path', { class: `ct-aviso${r.ok ? '' : ' perdido'}`, d: r.ok ? `M${x(r.sai).toFixed(1)} ${y(r.de)}L${x(r.chega).toFixed(1)} ${y(r.para)}` : `M${x(r.sai).toFixed(1)} ${y(r.de)}L${((x(r.sai) + x(r.chega)) / 2).toFixed(1)} ${(y(r.de) + y(r.para)) / 2}` })));
  const ult = {}; S.hist.forEach(e => { const px = x(e.em), py = y(e.por), perto = e.q !== 'grava' && px - (ult[e.por] ?? -99) < 26; if (e.q !== 'grava') ult[e.por] = perto ? -99 : px; if (e.q === 'grava') el.push(s('path', { class: `ct-g${e.ok ? '' : ' nao'}`, d: `M${px - 8} ${py - 8}h16v16h-16z` }), s('text', { x: px, y: py - 13, 'text-anchor': 'middle', class: 'ct-v' }, e.ok ? String(e.v) : `${e.v} ✕`)); else el.push(s('path', { class: `ct-l${!e.ok ? ' nao' : e.velha ? ' velha' : ''}`, d: `M${px} ${py - 8}l8 8l-8 8l-8 -8z` }), s('text', { x: perto ? px + 15 : px, y: perto ? py - 13 : py + 24, 'text-anchor': 'middle', class: 'ct-v' }, !e.ok ? '✕' : `${e.v}${e.velha ? ' !' : ''}`)); });
  const conta = e => `${nf(e.em)} ms, ${nomes[e.por]}: ${e.q === 'grava' ? L(`grava ${e.v}`, `writes ${e.v}`) : L('lê', 'reads')}${!e.ok ? L(', recusado', ', refused') : e.q === 'le' ? ` ${e.v}${e.velha ? L(' (velho)', ' (stale)') : ''}` : ''}`;
  return h('figure', { class: 'quadro vs' }, h('figcaption', {}, L('Os recados entre as cidades', 'The messages between the cities')), s('svg', { class: 'vs-cidades', viewBox: `0 0 ${W} ${H}`, 'aria-hidden': 'true' }, el),
    h('p', { class: 'small ct-leg' }, L('■ gravação, ◇ leitura, ! valor velho, ✕ recusado. As linhas são os avisos viajando.', '■ write, ◇ read, ! stale value, ✕ refused. The lines are the messages travelling.'), v.corte ? L(' A faixa marcada é o tempo sem ponte.', ' The marked band is the time without a bridge.') : v.fora ? L(' A faixa marcada é a cidade fora do ar.', ' The marked band is the city being down.') : ''),
    h('details', { class: 'gf-lista' }, h('summary', {}, L('Ver como texto', 'See as text')), h('ol', {}, S.hist.map(e => h('li', {}, conta(e))))));
}
const BARRA = () => ({ banco: L('foram ao banco', 'went to the database'), bolso: L('saíram do bolso', 'came from the pocket'), velhas: L('viram preço velho', 'saw an old price'), lidos: L('comparados', 'compared'), resto: L('nem olhados', 'not looked at') });
function verBarra(v) {
  const C = { banco: 'lida', bolso: 'boa', velhas: 'ruim', lidos: 'lida', resto: 'fria' }, N = 240, n = v.itens.map(([, q]) => (q ? Math.max(1, Math.round(q / v.total * N)) : 0)), ruim = [], lid = [], boa = []; let k = 0; v.itens.forEach(([id], i) => { for (let j = 0; j < n[i]; j++, k++) ({ lida: lid, boa, ruim, fria: [] })[C[id]].push(k); });
  const M = mosaico(k, [...lid, ...ruim], boa), R = BARRA(); if (ruim.length) M.el.classList.add('com-velhas'); // as velhas têm nome e número embaixo
  return h('figure', { class: 'quadro vs' }, M.el, h('ul', { class: 'vb-leg' }, v.itens.map(([id, q]) => h('li', {}, h('b', {}, nf(q)), ` ${R[id]}`))));
}
function verEngorda(v) { const f = Math.min(1, v.mb / v.max), c = 34, k = Math.round(f * c), txt = v.mb < .01 ? L('menos de 0,01', 'under 0.01') : nf(+v.mb.toFixed(2)); return h('figure', { class: 'quadro vs' }, h('figcaption', {}, L('Tamanho do documento da peça', 'Size of the piece\'s document')), mosaico(c, v.mb > v.max ? [...Array(c).keys()] : [], v.mb > v.max ? [] : [...Array(Math.max(1, k)).keys()]).el, h('p', { class: 'small' }, L(`${txt} MB de um limite de ${v.max} MB.${v.mb > v.max ? ' Passou: o banco recusa a gravação.' : ''}`, `${txt} MB out of a limit of ${v.max} MB.${v.mb > v.max ? ' Over it: the database refuses the write.' : ''}`))); }
const VER = { placas: verPlacas, cidades: verCidades, barra: verBarra, engorda: verEngorda };
const MEDE = { lidas, escritas: r => r.esc, placas: r => r.leit?.placas?.length ?? 0, parts: r => r.leit?.parts?.length ?? 0, total: r => r.leit?.total ?? 0, chaves: r => r.leit?.chaves ?? 0, devolvidos: r => r.leit?.devolvidos ?? r.leit?.devolvidas ?? 0 };

let serie = 0;
const cumpre = (r, m) => r[m.m] != null && (m.op === '>=' ? r[m.m] >= m.x - 1e-9 : m.op === '==' ? Math.abs(r[m.m] - m.x) < 1e-9 : r[m.m] <= m.x + 1e-9);
export function bancada(ex) {
  const n = ++serie, v = Object.fromEntries(ex.campos.map(c => [c.id, c.ini ?? null])), rodadas = []; let previu = null, travado = false, sujo = true;
  const fmt = (m, x) => (x == null ? '—' : m.id === 'perde' && x > 99999 ? L('tudo', 'everything') : `${(+x).toLocaleString(L('pt-BR', 'en-GB'), { minimumFractionDigits: m.casas ?? 0, maximumFractionDigits: m.casas ?? 0 })}${(m.suf || '').replace(/^ /, '\u00a0')}`);
  const volta = h('div', { class: 'ms-volta' }), entradas = [], estado = h('p', { class: 'cd-estado', role: 'status' }), cod = h('div', { class: 'bc-cod' });
  const aviso = h('p', { class: 'ms-aviso', hidden: true }, L('Você mudou a escolha. Rode de novo.', 'You changed your choice. Run it again.'));
  const opcoes = (nome, ops, marcado, aoMudar) => ops.map((o, i) => { const id = `${nome}-${i}`, inp = h('input', { type: 'radio', name: nome, id, value: String(i), onchange: () => aoMudar(i) }); if (marcado === i) inp.checked = true; return h('div', { class: 'ms-op' }, inp, h('label', { for: id }, rico(o, 'span'))); });
  const monta = () => { let c = la(ex.codigo); for (const k of ex.campos) { const o = k.ops.find(z => z.v === v[k.id]); c = c.replaceAll(`{${k.id}}`, o ? tx(o.c ?? o.t).replace(/`/g, '') : '___'); } return c; };
  const pintaCod = () => { if (ex.codigo) limpar(cod).append(trecho(monta().replace(/: (?=[^\n])|\{ | (?=\})/g, x => x.replace(' ', '\u00a0')), L('O que vai rodar', 'What will run'), lingua(ex.motor))); };
  const calcula = () => { if (ex.sim) return SIMS[ex.sim]({ ...(ex.fixos || {}), ...v }); const r = executar({ motor: ex.motor, antes: la(ex.antes) || '', codigo: monta() }); return { m: Object.fromEntries(Object.entries(ex.mede).map(([k, q]) => [k, MEDE[q](r)])), leit: r.leit }; };
  const prever = ex.prever ? h('fieldset', { class: 'ms-campo um prever' }, h('legend', {}, L('Antes de rodar: ', 'Before running: '), rico(ex.prever.q, 'span')), opcoes(`pv${n}`, ex.prever.ops, null, i => { if (rodadas.length) return; previu = i; })) : null;
  const campos = ex.campos.map((c, ci) => { const f = h('fieldset', { class: 'ms-campo um' }, h('legend', {}, rico(c.rot, 'span')), c.nota ? rico(c.nota, 'p', { class: 'small' }) : null, h('div', { class: 'ms-ops' }, opcoes(`bc${n}-${ci}`, c.ops.map(o => o.t), c.ops.findIndex(o => o.v === v[c.id]), i => { v[c.id] = c.ops[i].v; pintaCod(); if (rodadas.length) { sujo = true; aviso.hidden = false; volta.classList.add('velha'); } }))); entradas.push([c, f]); return f; });
  const rot = (id, x) => tx(ex.campos.find(c => c.id === id).ops.find(o => o.v === x).t).replace(/[*`]/g, '').replace(/([:{]) | (?=\})/g, (_, c) => `${c || ''}\u00a0`), metas = h('ul', { class: 'bc-metas' });
  const cobre = () => Math.max(0, (ex.cobrir || 0) - rodadas.length);
  function pintarMetas() {
    const u = sujo ? null : rodadas.at(-1), li = (ok, x) => h('li', { class: ok ? 'passou' : '' }, h('span', { 'aria-hidden': 'true' }, ok ? '✓ ' : '○ '), h('span', { class: 'visualmente-oculto' }, ok ? L('Cumprido: ', 'Met: ') : L('Falta: ', 'To do: ')), rico(x, 'span'));
    limpar(metas).append((ex.metas || []).map(m => li(u && cumpre(u.r.m, m), m.t)), ex.cobrir ? li(!cobre(), ex.cobrirTx) : null);
  }
  function mostrar() {
    const u = rodadas.at(-1).r, M = ex.medidas;
    limpar(volta).append(u.v ? VER[u.v.tipo](u.v) : u.leit ? medidor(u.leit) : null,
      M.length ? h('div', { class: 'tab-rolagem', tabindex: '0', role: 'region', 'aria-label': L('O que você já rodou', 'What you\'ve run so far') }, h('table', { class: 'tab-papel bc-tab' }, h('caption', {}, L('O que você já rodou', 'What you\'ve run so far')), h('thead', {}, h('tr', {}, h('th', { scope: 'col' }, '#'), ex.campos.map(c => h('th', { scope: 'col' }, rico(c.curto || c.rot, 'span'))), M.map(k => h('th', { scope: 'col', class: 'num' }, tx(k.rot))))),
        h('tbody', {}, rodadas.map((r, i) => h('tr', { class: i === rodadas.length - 1 ? 'ultima' : null }, h('th', { scope: 'row' }, String(i + 1)), ex.campos.map(c => h('td', { 'data-rot': tx(c.curto || c.rot).replace(/`/g, '') }, rot(c.id, r.v[c.id]))), M.map(k => h('td', { class: 'num', 'data-rot': tx(k.rot) }, fmt(k, r.r.m[k.id])))))))) : null,
      ex.prever && previu != null ? h('p', { class: 'bc-previu' }, h('b', {}, previu === ex.prever.certa ? L('Sua previsão bateu. ', 'Your prediction held. ') : L('Não foi o que você previu. ', 'Not what you predicted. ')), rico(ex.prever.fim, 'span')) : null);
  }
  function executa() {
    if (travado) return; const f = ex.campos.filter(c => v[c.id] == null);
    if (f.length) { estado.textContent = L(`Falta escolher: ${f.map(c => tx(c.rot).replace(/`/g, '')).join(', ')}.`, `Still to choose: ${f.map(c => tx(c.rot).replace(/`/g, '')).join(', ')}.`); return; }
    if (ex.prever && previu == null) { estado.textContent = L('Primeiro marque a sua previsão. Errar aqui não conta contra você.', 'Mark your prediction first. Getting it wrong costs nothing.'); return; }
    const r = calcula(), igual = rodadas.findIndex(x => JSON.stringify(x.v) === JSON.stringify(v)); if (igual >= 0) rodadas.splice(igual, 1); rodadas.push({ v: { ...v }, r }); if (rodadas.length > 9) rodadas.shift();
    sujo = false; aviso.hidden = true; volta.classList.remove('velha'); estado.textContent = ''; prever?.querySelectorAll('input').forEach(i => { i.disabled = true; });
    mostrar(); pintarMetas(); anunciar(ex.medidas.map(k => `${tx(k.rot)}: ${fmt(k, r.m[k.id])}`).join('; ') || L('Rodou.', 'Done.'));
  }
  const bt = h('button', { type: 'button', class: 'btn azul ms-soltar', onclick: executa }, L('Rodar', 'Run'));
  const vazia = () => limpar(volta).append(h('div', { class: 'ms-vazia' }, h('img', { class: 'cena', src: 'img/mesa/bancada.webp', alt: '', width: 760, height: 520 }), h('p', {}, L('A mesa está limpa. Escolha e rode.', 'The table is clear. Choose and run.'))));
  vazia(); pintarMetas(); pintaCod();
  const por = nv => { for (const [c, f] of entradas) { v[c.id] = nv[c.id] ?? null; f.querySelectorAll('input').forEach((i, k) => { i.checked = c.ops[k].v === v[c.id]; }); } pintaCod(); };
  return {
    el: h('div', { class: 'mesa' }, h('div', { class: 'ms-bilhete' }, h('div', { class: 'ms-pedido' }, h('p', { class: 'q-tit' }, L('O que se pede', 'The goal')), metas), prever, campos, ex.codigo ? cod : null, bt, estado), h('div', { class: 'ms-lado' }, aviso, volta)), focar: () => bt, valores: () => ({ ...v }),
    recomecar: h('button', { type: 'button', class: 'btn vazado', onclick: () => { if (travado) return; por(Object.fromEntries(ex.campos.map(c => [c.id, c.ini ?? null]))); rodadas.length = 0; sujo = true; aviso.hidden = true; vazia(); pintarMetas(); } }, L('Recomeçar', 'Start over')),
    conferir() {
      if (!rodadas.length || sujo) return { vazio: L('Rode o que você escolheu antes de verificar.', 'Run your choice before checking.') };
      const u = rodadas.at(-1), fm = (ex.metas || []).filter(m => !cumpre(u.r.m, m)), fc = cobre(); if (!fm.length && !fc) return { ok: true, detalhe: `rodadas ${rodadas.length}` };
      return { ok: false, quase: fm.length + fc === 1 && rodadas.length > 1, detalhe: `metas ${fm.length}`, porque: fm[0]?.porque, msg: fm.length ? L('A última rodada ainda não cumpre tudo o que se pede. Veja a lista com ○.', 'The last run doesn\'t meet everything yet. See the list with ○.') : L(`Falta${fc > 1 ? 'm' : ''} ${fc} ${fc > 1 ? 'combinações' : 'combinação'} para rodar.`, `${fc} ${fc > 1 ? 'combinations' : 'combination'} still to run.`) };
    },
    travar() { travado = true; bt.disabled = true; entradas.forEach(([, f]) => f.querySelectorAll('input').forEach(i => { i.disabled = true; })); },
  };
}
