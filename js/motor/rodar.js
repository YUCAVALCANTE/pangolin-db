// Pangolin.db: abre o motor certo, roda o preparo e o código da pessoa, e confere o resultado comparando com o da solução.
// Cada conferência: { nome, antes?, sonda?, olha, op?, x?, solta? }
//   sem    tira do código as linhas que casam, para medir o que havia antes delas
//   antes  troca o preparo (outros dados: resposta decorada não passa)      sonda  roda depois do código da pessoa
//   olha   saida | erro | lidas | usa | placas | escritas | indices | prazo | tem    solta  a ordem da resposta não importa
import { criarDoc } from './doc.js';
import { criarKv } from './kv.js';
import { criarCol } from './col.js';
import { criarGrafo } from './grafo.js';
import { sementesDoc, sementesCol, sementesGrafo } from './sementes.js';
// nada do que a pessoa escreve pode derrubar a tela: código comprido demais, aninhado demais ou um defeito nosso viram mensagem
const MAXC = 20000, falhou = msg => ({ sai: [{ t: 'erro', nome: 'SyntaxError', msg }], erro: true, leit: null, esc: 0 });
function protege(b) {
  const roda = b.rodar; b.rodar = src => {
    if (src.length > MAXC) return falhou(`são ${src.length} letras, e esta bancada lê até ${MAXC}|that is ${src.length} characters, and this bench reads up to ${MAXC}`);
    try { return roda.call(b, src); } catch (e) { return falhou(e instanceof RangeError ? 'há coisa demais aninhada, uma dentro da outra, para esta bancada|too many things nested one inside another for this bench' : 'esta bancada não conseguiu rodar este comando: confira a grafia e o que falta|this bench could not run this command: check the spelling and what is missing'); }
  }; return b;
}
export const abrir = m => protege(m === 'doc' ? criarDoc({ sementes: sementesDoc }) : m === 'kv' ? criarKv() : m === 'col' ? criarCol({ sementes: sementesCol }) : criarGrafo({ sementes: sementesGrafo }));
export function executar({ motor, antes, codigo }) {
  const b = abrir(motor); let p = null; if (antes?.trim()) p = b.rodar(antes);
  const r = b.rodar(codigo); return { ...r, antesErro: p?.erro && motor !== 'kv' ? p.sai.at(-1) : null, banco: b };
}
// no Redis, a ordem dos campos de um hash não faz parte da resposta
const respKv = s => { const c = s.cmd.split(/\s/)[0].toUpperCase(); if (c === 'HGETALL' && s.r.a) { const p = []; for (let i = 0; i < s.r.a.length; i += 2) p.push(JSON.stringify([s.r.a[i], s.r.a[i + 1]])); return p.sort().join(); } if (c === 'HKEYS' && s.r.a) return s.r.a.map(x => JSON.stringify(x)).sort().join(); return JSON.stringify(s.r); };
// no chave-valor vale qualquer caminho que dê as respostas pedidas, na ordem: um TTL ou um GET a mais não atrapalha
function contem(meu, certo) { const m = meu.sai.filter(s => s.t === 'kv').map(respKv), q = certo.sai.filter(s => s.t === 'kv').map(respKv); let i = 0; for (const x of m) if (i < q.length && x === q[i]) i++; return i === q.length; }
const gira = x => (Array.isArray(x) ? x.map(gira) : x && typeof x === 'object' ? (x.__n || x.__r ? { id: x.id } : x.__p ? { n: x.nos.map(n => n.id) } : Object.fromEntries(Object.keys(x).sort().map(k => [k, gira(x[k])]))) : x);
// o que interessa comparar: a última resposta com dados (documentos, valores, linhas) ou, no chave-valor, todas as respostas
export function essencia(r, motor, solta) {
  if (motor === 'kv') return JSON.stringify(r.sai.filter(s => s.t === 'kv').map(s => s.r));
  const u = [...r.sai].reverse().find(s => s.t === 'docs' || s.t === 'valor' || s.t === 'linhas' || s.t === 'plano'); if (!u) return r.sai.at(-1)?.t === 'erro' ? 'erro' : 'nada';
  if (u.t === 'valor' && u.v === null) return ''; // findOne que não achou é o mesmo que find vazio
  const l = u.t === 'docs' ? u.docs.map(d => JSON.stringify(gira(d))) : u.t === 'linhas' ? u.linhas.map(d => JSON.stringify(gira(d))) : [JSON.stringify(gira(u.v))]; if (solta) l.sort(); return l.join('\n');
}
const todasAs = r => JSON.stringify(r.sai.filter(s => s.t === 'docs' || s.t === 'linhas').map(s => JSON.stringify(gira(s.docs || s.linhas))).sort()); // duas perguntas, em qualquer ordem
const quantos = r => { const u = [...r.sai].reverse().find(s => s.t === 'docs' || s.t === 'linhas'); return u ? (u.docs || u.linhas).length : null; };
export const lidas = r => (!r.leit ? null : r.leit.tipo === 'doc' ? r.leit.docs : r.leit.tipo === 'col' ? r.leit.lidas : r.leit.tipo === 'grafo' ? r.leit.nos : r.leit.toques);
const cmpOp = (a, op, b) => (a == null ? false : op === '<=' ? a <= b : op === '>=' ? a >= b : op === '==' ? a === b : a !== b);
export function conferir({ motor, antes, solucao, casos }, codigo) {
  return casos.map(c => {
    const prep = c.antes ?? antes; const roda = cod0 => { const cod = c.sem ? cod0.split('\n').filter(l => !new RegExp(c.sem, 'i').test(l)).join('\n') : cod0, r = executar({ motor, antes: prep, codigo: cod }); return c.sonda && !(r.erro && motor !== 'kv') ? { ...r.banco.rodar(c.sonda), banco: r.banco, cod } : r; };
    const meu = roda(codigo), x = { nome: c.nome, ok: false };
    if (c.olha === 'tem') { x.ok = new RegExp(c.x, 'i').test(codigo.replace(/^\s*(\/\/|#|--).*$/gm, '').replace(/\s+/g, ' ')); return x; }
    if (c.olha === 'erro') { const e = meu.sai.at(-1); x.ok = motor === 'kv' ? !!e?.r?.e : e?.t === 'erro' && (!c.x || new RegExp(c.x).test(e.msg)); if (!x.ok) x.falta = meu.erro ? { erro: e } : { passou: 1 }; return x; }
    if (meu.erro && motor !== 'kv') { x.falta = { erro: meu.sai.at(-1) }; return x; }
    if (c.olha === 'lidas' || c.olha === 'placas' || c.olha === 'escritas' || c.olha === 'usa' || c.olha === 'parts') { const todos = c.cada ? meu.sai.filter(s => s.leit?.parts).map(s => s.leit.parts.length) : null, v = todos ? (todos.length ? Math.max(...todos) : null) : c.olha === 'lidas' ? lidas(meu) : c.olha === 'placas' ? meu.leit?.placas?.length ?? null : c.olha === 'parts' ? meu.leit?.parts?.length ?? null : c.olha === 'escritas' ? meu.esc : meu.leit?.indice || 'COLLSCAN'; x.ok = cmpOp(v, c.op || '<=', c.x); if (!x.ok) x.falta = { v, x: c.x, op: c.op || '<=', olha: c.olha }; return x; }
    if (c.olha === 'sobra' || c.olha === 'ordenou') { const l = meu.leit || {}, v = c.olha === 'ordenou' ? +!!l.ordenou : (l.docs ?? l.lidas ?? 0) - (l.devolvidos ?? l.devolvidas ?? 0); x.ok = v <= (c.x || 0); if (!x.ok) x.falta = { v, olha: c.olha }; return x; }
    if (c.olha === 'prazo') { const p = Object.values(meu.banco?.cols || {}).flatMap(k => Object.values(k.ix)).map(i => i.expireAfterSeconds).filter(v => v != null); x.ok = p.length > 0 && p.every(v => v === c.x); if (!x.ok) x.falta = { v: p.find(v => v !== c.x) ?? null, x: c.x, olha: 'prazo' }; return x; }
    if (c.olha === 'indices') { const n = Object.values(meu.indices || {}).reduce((s, l) => s + l.length, 0); x.ok = cmpOp(n, c.op || '<=', c.x); if (!x.ok) x.falta = { v: n, x: c.x, op: c.op || '<=', olha: 'indices' }; return x; }
    const certo = roda(solucao); x.ok = motor === 'kv' ? (c.sonda ? essencia(meu, motor) === essencia(certo, motor) || contem(meu, certo) : contem(meu, certo) && (certo.erro || !meu.erro)) : c.todas ? todasAs(meu) === todasAs(certo) : essencia(meu, motor, c.solta) === essencia(certo, motor, c.solta);
    if (!x.ok) { const a = quantos(meu), b = quantos(certo); x.falta = { a, b }; if (a != null && a === b && !c.solta && essencia(meu, motor, true) === essencia(certo, motor, true)) x.falta.ordem = 1; if (motor === 'kv') { const ma = meu.sai.filter(s => s.t === 'kv'), mb = certo.sai.filter(s => s.t === 'kv'), i = mb.findIndex((s, k) => JSON.stringify(s.r) !== JSON.stringify(ma[k]?.r)); if (i >= 0) x.falta.kv = { cmd: mb[i].cmd, quer: mb[i].r, veio: ma[i]?.r ?? null, longe: !c.sonda }; } }
    return x;
  });
}
