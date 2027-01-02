// Pangolin.db: o motor de documentos. Lê um pedaço da linguagem do mongosh (find, aggregate, updateOne, createIndex…), sem eval,
// guarda as coleções na memória e conta o que cada pedido leu. Só o que o curso usa; o resto responde com um erro claro.
// As respostas foram comparadas com o MongoDB de verdade (docs/conferencia-bancos-reais.md).

// ---------- ler o código ----------
export class ErroBanco extends Error { constructor(msg, linha, nome = 'MongoServerError') { super(msg); this.linha = linha; this.nome = nome; } }
const SIM = /\s+|\/\/[^\n]*|\/\*[\s\S]*?\*\//y, NUM = /-?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?/y, NOME = /[A-Za-z_$À-ÿ][\w$À-ÿ]*/y;
// uma repetição dentro de outra, como (a+)+, ou muitas em fila, como a*a*a*a*, podem levar séculos para responder: ficam de fora
function trava(r) {
  const pilha = [], rep = i => /^(?:[*+]|\{\d+(?:,\d*)?\})/.exec(r.slice(i))?.[0]; let g = { solto: false, alt: [0] }, soltas = 0;
  const ambiguo = (a, fim) => a.length > 1 && (() => { const c = a.map(p => r.slice(p, p + 1)); return c.some(x => !/[\wÀ-ÿ]/.test(x)) || new Set(c).size < c.length || a.some(p => p >= fim); })();
  for (let i = 0; i < r.length; i++) {
    const c = r[i]; let fecha = null;
    if (c === '\\') i++; else if (c === '[') { for (i++; i < r.length && r[i] !== ']'; i++) if (r[i] === '\\') i++; }
    else if (c === '(') { pilha.push(g); const p = i + 1 + (/^\?(?:[:=!]|<[=!])/.exec(r.slice(i + 1))?.[0].length || 0); g = { solto: false, alt: [p] }; i = p - 1; continue; }
    else if (c === '|') { g.alt.push(i + 1); continue; } else if (c === ')') { fecha = { ...g, solto: g.solto || ambiguo(g.alt, i) }; g = pilha.pop() || g; }
    const q = rep(i + 1), livre = q && !/^\{\d+\}$/.test(q);
    if (fecha && q && fecha.solto) return true; if (fecha?.solto || livre || r[i + 1] === '?') g.solto = true;
    if (livre && ++soltas > 3) return true; if (q) i += q.length;
  }
  return false;
}
const regex = (r, f) => { const e = new RegExp(r, f); if (trava(r)) throw new ErroBanco('esta bancada não roda expressão com repetição dentro de repetição, nem com mais de três repetições abertas: ela pode travar o banco|this bench does not run a repetition inside a repetition, nor more than three open repetitions: it can freeze the database', undefined, 'SyntaxError'); return e; };
const bate = (r, v) => { const q = (r.source.match(/[*+]|\{\d+,/g) || []).length; if (v.length > (q > 2 ? 80 : q ? 400 : 1e6)) throw new ErroBanco('este texto é comprido demais para uma expressão com repetição nesta bancada|this text is too long for an expression with repetition on this bench', undefined, 'SyntaxError'); return r.test(v); };
export const TETO = 5000, CABE = () => { throw new ErroBanco(`esta bancada guarda até ${TETO} documentos por coleção|this bench holds up to ${TETO} documents per collection`, undefined, 'SyntaxError'); };
export class Id { constructor(v) { this.v = v; } }
function leitor(src) {
  let i = 0; const linha = (p = i) => src.slice(0, p).split('\n').length;
  const falha = (msg, p = i) => { throw new ErroBanco(msg, linha(p), 'SyntaxError'); };
  const pula = () => { for (;;) { SIM.lastIndex = i; const m = SIM.exec(src); if (!m) return; i = SIM.lastIndex; } };
  const ve = () => { pula(); return src[i]; };
  const quer = c => { if (ve() !== c) falha(i >= src.length ? `o código terminou e faltava ${c}|the code ended and ${c} was missing` : `esperava ${c} e encontrou ${src[i]}|expected ${c} but found ${src[i]}`); i++; };
  const nome = () => { pula(); NOME.lastIndex = i; const m = NOME.exec(src); if (!m) falha(i >= src.length ? 'o código terminou no meio|the code ends midway' : `não entendi “${src[i]}” aqui|I don't understand “${src[i]}” here`); i = NOME.lastIndex; return m[0]; };
  function texto() {
    const q = src[i], p = i; let s = ''; i++;
    while (src[i] !== q) { if (i >= src.length || src[i] === '\n') falha('falta fechar as aspas deste texto|a closing quote is missing', p); if (src[i] === '\\') { i++; s += { n: '\n', t: '\t' }[src[i]] ?? src[i]; } else s += src[i]; i++; }
    i++; return s;
  }
  function valor() {
    const c = ve();
    if (c === '{') { i++; const o = {}; while (ve() !== '}') { const k = /["'`]/.test(src[i]) ? texto() : (NUM.lastIndex = i, NUM.test(src)) ? src.slice(i, i = NUM.lastIndex) : nome(); quer(':'); o[k] = valor(); if (ve() === ',') i++; else if (ve() !== '}') falha(i >= src.length ? 'falta fechar uma chave }|a closing brace } is missing' : `falta uma vírgula ou } antes de “${src[i]}”|a comma or } is missing before “${src[i]}”`); } i++; return o; }
    if (c === '[') { i++; const a = []; while (ve() !== ']') { a.push(valor()); if (ve() === ',') i++; else if (ve() !== ']') falha(i >= src.length ? 'falta fechar um colchete ]|a closing bracket ] is missing' : `falta uma vírgula ou ] antes de “${src[i]}”|a comma or ] is missing before “${src[i]}”`); } i++; return a; }
    if (c === '"' || c === "'" || c === '`') return texto();
    if (c === '/') { const p = ++i; while (src[i] !== '/' && i < src.length) { if (src[i] === '\\') i++; i++; } const re = src.slice(p, i); i++; let f = ''; while (/[imsx]/.test(src[i] || '')) f += src[i++]; try { return regex(re, f.replace('x', '')); } catch (e) { if (e instanceof ErroBanco) { e.linha = linha(p); throw e; } falha('expressão regular inválida|invalid regular expression', p); } }
    NUM.lastIndex = i; const n = NUM.exec(src); if (n) { i = NUM.lastIndex; let v = +n[0]; for (;;) { const o = ve(); if (o !== '*') return v; i++; pula(); NUM.lastIndex = i; const m = NUM.exec(src); if (!m) falha('esperava um número|expected a number'); i = NUM.lastIndex; v *= +m[0]; } }
    const p = i; let w = nome(); if (w === 'new') w = nome();
    if (w === 'true') return true; if (w === 'false') return false; if (w === 'null') return null;
    if (ve() === '(') { const a = args(); if (w === 'ISODate' || w === 'Date') { const d = new Date(a[0] ?? AGORA()); if (isNaN(d)) falha('data inválida|invalid date', p); return d; } if (w === 'ObjectId') return new Id(a[0] || '0'.repeat(24)); if (['NumberInt', 'NumberLong', 'NumberDecimal', 'Double'].includes(w)) return +a[0]; }
    throw new ErroBanco(`${w} is not defined`, linha(p), 'ReferenceError');
  }
  function args() { quer('('); const a = []; while (ve() !== ')') { a.push(valor()); if (ve() === ',') i++; else if (ve() !== ')') falha(i >= src.length ? 'falta fechar um parêntese )|a closing bracket ) is missing' : `falta uma vírgula ou ) antes de “${src[i]}”|a comma or ) is missing before “${src[i]}”`); } i++; return a; }
  function comandos() {
    const L = [];
    for (;;) {
      pula(); while (src[i] === ';') { i++; pula(); } if (i >= src.length) return L;
      const p = i, l = linha();
      if (src[i] === '@') { const f = src.indexOf('\n', i); const t = src.slice(i + 1, f < 0 ? src.length : f).trim(); i = f < 0 ? src.length : f; L.push({ l, meta: t.split(/\s+/) }); continue; }
      const w = nome(); if (/^(const|let|var|function|for|if|async|await)$/.test(w)) falha('esta bancada roda só comandos que começam com db: sem variáveis nem funções|this bench only runs commands that start with db: no variables or functions', p); if (w !== 'db') throw new ErroBanco(ve() === '(' || ve() === '.' || i >= src.length || src[i - 1] ? `${w} is not defined` : 'db?', linha(p), 'ReferenceError');
      const passos = []; for (;;) { const c = ve(); if (c === '.') { i++; const n = nome(); passos.push(ve() === '(' ? { f: n, a: args(), l: linha(p) } : { n }); } else if (c === '[') { i++; passos.push({ n: valor() }); quer(']'); } else break; }
      if (!passos.length) falha('depois de db vem um ponto e o nome da coleção|after db comes a dot and the collection name', p);
      pula(); if (i < src.length && src[i] !== ';' && linha() === linha(Math.max(p, i - 1 - (src.slice(0, i).match(/\s*$/)[0].length - 1)))) falha(`não entendi “${src[i]}” aqui|I don't understand “${src[i]}” here`);
      L.push({ l, passos });
    }
  }
  return { comandos };
}
export const AGORA = () => '2027-03-10T12:00:00Z'; // o relógio do jogo é fixo: a mesma missão dá a mesma resposta em qualquer dia

// ---------- valores ----------
const obj = v => v !== null && typeof v === 'object' && !Array.isArray(v) && !(v instanceof Date) && !(v instanceof RegExp) && !(v instanceof Id);
export const tipoDe = v => (v === undefined ? 'missing' : v === null ? 'null' : Array.isArray(v) ? 'array' : v instanceof Date ? 'date' : v instanceof Id ? 'objectId' : v instanceof RegExp ? 'regex' : typeof v === 'number' ? (Number.isInteger(v) && Math.abs(v) < 2 ** 31 ? 'int' : 'double') : typeof v === 'boolean' ? 'bool' : typeof v === 'string' ? 'string' : 'object');
const ORD = { missing: 0, null: 1, int: 2, double: 2, string: 3, object: 4, array: 5, objectId: 7, bool: 8, date: 9, regex: 11 };
export function cmp(a, b) {
  const x = ORD[tipoDe(a)], y = ORD[tipoDe(b)]; if (x !== y) return x < y ? -1 : 1;
  if (x < 2) return 0; if (x === 2 || x === 8 || x === 9) return a < b ? -1 : a > b ? 1 : 0; if (x === 3) return a < b ? -1 : a > b ? 1 : 0; if (x === 7) return cmp(a.v, b.v);
  const ka = Object.entries(a), kb = Object.entries(b); for (let i = 0; i < Math.min(ka.length, kb.length); i++) { const t = ORD[tipoDe(ka[i][1])] - ORD[tipoDe(kb[i][1])]; if (t) return t < 0 ? -1 : 1; if (x === 4 && ka[i][0] !== kb[i][0]) return ka[i][0] < kb[i][0] ? -1 : 1; const c = cmp(ka[i][1], kb[i][1]); if (c) return c; } return Math.sign(ka.length - kb.length);
}
export const igual = (a, b) => cmp(a, b) === 0;
export const copia = v => (Array.isArray(v) ? v.map(copia) : obj(v) ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, copia(x)])) : v);
export const bytes = s => new TextEncoder().encode(s).length;
export function tamanho(v) { // o mesmo cálculo do formato BSON
  const t = tipoDe(v); if (t === 'object' || t === 'array') return 5 + Object.entries(v).reduce((s, [k, x]) => s + 2 + bytes(k) + tamanho(x), 0);
  return { string: 5 + (t === 'string' ? bytes(v) : 0), int: 4, double: 8, bool: 1, date: 8, objectId: 12, null: 0 }[t] ?? 0;
}
// todos os valores que um caminho com pontos alcança (atravessa listas, como no MongoDB)
function valores(d, p) {
  const ks = p.split('.'); let at = [[d, false]];
  for (const k of ks) { const nx = []; for (const [x] of at) { if (Array.isArray(x)) { if (/^\d+$/.test(k) && x[k] !== undefined) nx.push([x[k]]); x.forEach(y => { if (obj(y) && k in y) nx.push([y[k]]); }); } else if (obj(x) && k in x) nx.push([x[k]]); } at = nx; }
  return at.map(x => x[0]);
}
const abre = vs => vs.flatMap(v => (Array.isArray(v) ? [...v, v] : [v]));
const pega = (d, p) => { let x = d; for (const k of p.split('.')) { if (Array.isArray(x) && !/^\d+$/.test(k)) { x = x.map(y => (obj(y) ? y[k] : undefined)).filter(y => y !== undefined); continue; } if (x == null || typeof x !== 'object') return undefined; x = x[k]; } return x; };

// ---------- filtros ----------
const TIPOS = { string: ['string'], number: ['int', 'double'], int: ['int'], double: ['double', 'int'], bool: ['bool'], boolean: ['bool'], array: ['array'], object: ['object'], date: ['date'], null: ['null'], objectId: ['objectId'], long: ['int'], decimal: ['double'] };
const ehTipo = (v, ts) => [].concat(ts).some(t => { if (!TIPOS[t]) throw new ErroBanco(`Unknown type name alias: ${t}`); return t === 'double' ? typeof v === 'number' && !Number.isInteger(v) : TIPOS[t].includes(tipoDe(v)); });
const classe = v => ORD[tipoDe(v)];
function testa(vs, op, x, irmaos, d) {
  const um = abre(vs), c = f => um.some(v => classe(v) === classe(x) && f(cmp(v, x)));
  switch (op) {
    case '$eq': return x instanceof RegExp ? um.some(v => typeof v === 'string' && bate(new RegExp(x.source, x.flags), v)) : x === null ? !vs.length || um.some(v => v === null) : um.some(v => igual(v, x));
    case '$ne': return !testa(vs, '$eq', x); case '$gt': return c(r => r > 0); case '$gte': return x === null ? testa(vs, '$eq', null) : c(r => r >= 0); case '$lt': return c(r => r < 0); case '$lte': return c(r => r <= 0);
    case '$in': if (!Array.isArray(x)) throw new ErroBanco('$in needs an array'); return x.some(y => testa(vs, '$eq', y)); case '$nin': if (!Array.isArray(x)) throw new ErroBanco('$nin needs an array'); return !x.some(y => testa(vs, '$eq', y));
    case '$exists': return !!x === (vs.length > 0); case '$type': return um.some(v => ehTipo(v, x));
    case '$regex': { const r = x instanceof RegExp ? x : regex(x, irmaos.$options || ''); return um.some(v => typeof v === 'string' && bate(r, v)); } case '$options': return true;
    case '$size': return vs.some(v => Array.isArray(v) && v.length === x); case '$all': return x.every(y => testa(vs, '$eq', y));
    case '$elemMatch': return vs.some(v => Array.isArray(v) && v.some(y => (Object.keys(x)[0]?.startsWith('$') && !['$and', '$or'].includes(Object.keys(x)[0]) ? campo([y], x, d) : obj(y) && casa(y, x))));
    case '$not': return !campo(vs, x, d);
    default: throw new ErroBanco(`unknown operator: ${op}`);
  }
}
const campo = (vs, c, d) => (obj(c) && Object.keys(c)[0]?.startsWith('$') ? Object.entries(c).every(([op, x]) => testa(vs, op, x, c, d)) : testa(vs, '$eq', c));
export function casa(d, f) {
  return Object.entries(f).every(([k, c]) => {
    if (k === '$and') return c.every(x => casa(d, x)); if (k === '$or') return c.some(x => casa(d, x)); if (k === '$nor') return !c.some(x => casa(d, x));
    if (k === '$expr') return verdade(conta(c, d)); if (k === '$jsonSchema') return esquema(d, c); if (k === '$text') return palavras(c.$search).some(w => d.__txt?.includes(w));
    if (k.startsWith('$')) throw new ErroBanco(`unknown top level operator: ${k}. If you have a field name that starts with a '$' symbol, consider using $getField or $setField.`);
    return campo(valores(d, k), c, d);
  });
}
export const semAcento = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
export const palavras = s => semAcento(String(s)).match(/[a-z0-9]+/g) || [];
// $jsonSchema: o bastante para validar catálogos
function esquema(v, e, motivos, onde = '') {
  let ok = true; const ruim = m => { ok = false; motivos?.push(m); };
  if (e.bsonType && !(v === undefined) && ![].concat(e.bsonType).some(t => ehTipo(v, t) || (t === 'double' && typeof v === 'number'))) ruim({ campo: onde, esperado: e.bsonType, veio: tipoDe(v) });
  if (e.enum && !e.enum.some(x => igual(x, v))) ruim({ campo: onde, esperado: e.enum, veio: v });
  if (typeof v === 'number') { if (e.minimum != null && v < e.minimum) ruim({ campo: onde, esperado: `>= ${e.minimum}`, veio: v }); if (e.maximum != null && v > e.maximum) ruim({ campo: onde, esperado: `<= ${e.maximum}`, veio: v }); }
  if (typeof v === 'string' && e.minLength != null && v.length < e.minLength) ruim({ campo: onde, esperado: `minLength ${e.minLength}`, veio: v });
  if (Array.isArray(v)) { if (e.maxItems != null && v.length > e.maxItems) ruim({ campo: onde, esperado: `maxItems ${e.maxItems}`, veio: v.length }); if (e.items) v.forEach((x, i) => { if (!esquema(x, e.items, motivos, `${onde}.${i}`)) ok = false; }); }
  if (obj(v)) { for (const r of e.required || []) if (!(r in v)) ruim({ campo: onde ? `${onde}.${r}` : r, esperado: 'required', veio: undefined }); for (const [k, s] of Object.entries(e.properties || {})) if (k in v && !esquema(v[k], s, motivos, onde ? `${onde}.${k}` : k)) ok = false; if (e.additionalProperties === false) for (const k of Object.keys(v)) if (!(k in (e.properties || {}))) ruim({ campo: k, esperado: 'additionalProperties: false', veio: v[k] }); }
  return ok;
}

// ---------- contas (expressões de agregação) ----------
const verdade = v => !(v === false || v == null || v === 0);
const nulo = v => v === undefined || v === null;
const numeros = vs => vs.flat().filter(x => typeof x === 'number');
const soma = a => +a.reduce((s, x) => s + x, 0).toPrecision(15);
const arred = (v, n = 0) => { const f = 10 ** n, x = v * f, r = Math.floor(x), d = x - r; return (Math.abs(d - .5) < 1e-9 ? (r % 2 ? r + 1 : r) : Math.round(x)) / f; };
function converte(v, t) {
  if (nulo(v)) return null; const ruim = () => { throw new ErroBanco(typeof v === 'string' ? `Failed to parse number '${v}' in $convert with no onError value: ${v.trim() === '' ? 'Empty string' : 'Bad digit'}` : `Unsupported conversion from ${tipoDe(v)} to ${t} in $convert with no onError value`); };
  if (t === 'string') return v instanceof Date ? v.toISOString() : v instanceof Id ? v.v : typeof v === 'object' ? ruim() : String(v);
  if (t === 'bool') return typeof v === 'string' ? true : !!v; if (t === 'date') { const d = new Date(v); return isNaN(d) ? ruim() : d; }
  if (typeof v === 'boolean') return +v; if (typeof v === 'number') return t === 'int' || t === 'long' ? Math.trunc(v) : v;
  if (typeof v !== 'string' || !/^-?(\d+\.?\d*|\.\d+)(e[+-]?\d+)?$/i.test(v)) ruim(); if ((t === 'int' || t === 'long') && !/^-?\d+$/.test(v)) ruim(); return +v;
}
function conta(e, d, vars = {}) {
  const E = x => conta(x, d, vars), lista = x => (Array.isArray(x) ? x.map(E) : [E(x)]);
  if (typeof e === 'string' && e.startsWith('$$')) { const [v, ...r] = e.slice(2).split('.'); if (v === 'REMOVE') return undefined; const b = v === 'ROOT' || v === 'CURRENT' ? d : vars[v]; if (b === undefined && !(v in vars)) throw new ErroBanco(`Use of undefined variable: ${v}`); return r.length ? pega(b, r.join('.')) : b; }
  if (typeof e === 'string' && e.startsWith('$')) return pega(d, e.slice(1));
  if (Array.isArray(e)) return e.map(x => E(x) ?? null);
  if (!obj(e)) return e;
  const [op] = Object.keys(e), a = e[op];
  if (!op?.startsWith('$')) return Object.fromEntries(Object.entries(e).map(([k, x]) => [k, E(x)]).filter(x => x[1] !== undefined));
  const num2 = (f, nomeOp) => { const v = lista(a); if (v.some(nulo)) return null; const r = v.find(x => typeof x !== 'number' && !(x instanceof Date)); if (r !== undefined) throw new ErroBanco(`${nomeOp} only supports numeric${nomeOp === '$multiply' || nomeOp === '$divide' ? '' : ' or date'} types, not ${tipoDe(r)}`); return f(v); };
  switch (op) {
    case '$literal': return a;
    case '$add': return num2(v => soma(v), op); case '$multiply': return num2(v => +v.reduce((s, x) => s * x, 1).toPrecision(15), op); case '$subtract': return num2(([x, y]) => (x instanceof Date ? (y instanceof Date ? x - y : new Date(x - y)) : +(x - y).toPrecision(15)), op); case '$divide': return num2(([x, y]) => { if (y === 0) throw new ErroBanco("can't $divide by zero"); return x / y; }, op);
    case '$mod': return num2(([x, y]) => x % y, op); case '$abs': return num2(([x]) => Math.abs(x), op); case '$round': { const v = lista(a); return nulo(v[0]) ? null : arred(v[0], v[1] || 0); }
    case '$sum': return soma(numeros(lista(a))); case '$avg': { const v = numeros(lista(a)); return v.length ? soma(v) / v.length : null; } case '$min': case '$max': { const v = lista(a).flat().filter(x => !nulo(x)).sort(cmp); return v.length ? (op === '$min' ? v[0] : v.at(-1)) : null; }
    case '$toDouble': return converte(E(a), 'double'); case '$toInt': return converte(E(a), 'int'); case '$toString': return converte(E(a), 'string'); case '$toDate': return converte(E(a), 'date');
    case '$convert': { const v = E(a.input); if (nulo(v)) return 'onNull' in a ? E(a.onNull) : null; try { return converte(v, a.to); } catch (x) { if ('onError' in a) return E(a.onError); throw x; } }
    case '$type': return tipoDe(E(a)); case '$isNumber': return typeof E(a) === 'number'; case '$size': { const v = E(a); if (!Array.isArray(v)) throw new ErroBanco(`The argument to $size must be an array, but was of type: ${tipoDe(v)}`); return v.length; }
    case '$concat': { const v = lista(a); return v.some(nulo) ? null : v.map(x => { if (typeof x !== 'string') throw new ErroBanco(`$concat only supports strings, not ${tipoDe(x)}`); return x; }).join(''); }
    case '$toLower': return String(E(a) ?? '').toLowerCase(); case '$toUpper': return String(E(a) ?? '').toUpperCase(); case '$trim': return E(a.input)?.trim() ?? null;
    case '$replaceAll': case '$replaceOne': { const v = E(a.input); return nulo(v) ? null : op === '$replaceAll' ? v.replaceAll(a.find, a.replacement) : v.replace(a.find, a.replacement); } case '$substrCP': { const [s, i, n] = lista(a); return String(s ?? '').substr(i, n); } case '$split': { const [s, x] = lista(a); return nulo(s) ? null : s.split(x); }
    case '$cond': { const [c, s, n] = Array.isArray(a) ? a : [a.if, a.then, a.else]; return verdade(E(c)) ? E(s) : E(n); } case '$ifNull': { for (const x of a) { const v = E(x); if (!nulo(v)) return v; } return E(a.at(-1)); } case '$switch': { const b = a.branches.find(x => verdade(E(x.case))); return E(b ? b.then : a.default); }
    case '$eq': case '$ne': case '$gt': case '$gte': case '$lt': case '$lte': { const [x, y] = lista(a), c = cmp(x, y); return { $eq: c === 0, $ne: c !== 0, $gt: c > 0, $gte: c >= 0, $lt: c < 0, $lte: c <= 0 }[op]; }
    case '$and': return lista(a).every(verdade); case '$or': return lista(a).some(verdade); case '$not': return !verdade(lista(a)[0]); case '$in': { const [x, y] = lista(a); return y.some(z => igual(z, x)); }
    case '$arrayElemAt': { const [v, i] = lista(a); return v?.at(i); } case '$first': return E(a)?.[0]; case '$last': return E(a)?.at(-1); case '$slice': { const [v, x, y] = lista(a); return y == null ? (x < 0 ? v.slice(x) : v.slice(0, x)) : v.slice(x, x + y); } case '$concatArrays': return lista(a).flat();
    case '$filter': return (E(a.input) || []).filter(x => verdade(conta(a.cond, d, { ...vars, [a.as || 'this']: x }))); case '$map': return (E(a.input) || []).map(x => conta(a.in, d, { ...vars, [a.as || 'this']: x })); case '$mergeObjects': return Object.assign({}, ...lista(a).filter(obj)); case '$setUnion': return lista(a).flat().filter((x, i, v) => v.findIndex(y => igual(x, y)) === i).sort(cmp);
    case '$dateToString': { const v = E(a.date); return nulo(v) ? null : (a.format || '%Y-%m-%dT%H:%M:%S.%LZ').replace(/%([YmdHMSL])/g, (_, c) => ({ Y: v.getUTCFullYear(), m: p2(v.getUTCMonth() + 1), d: p2(v.getUTCDate()), H: p2(v.getUTCHours()), M: p2(v.getUTCMinutes()), S: p2(v.getUTCSeconds()), L: String(v.getUTCMilliseconds()).padStart(3, '0') })[c]); }
    case '$year': return E(a).getUTCFullYear(); case '$month': return E(a).getUTCMonth() + 1; case '$dayOfMonth': return E(a).getUTCDate(); case '$hour': return E(a).getUTCHours(); case '$bsonSize': return tamanho(E(a)); case '$meta': return d.__score;
    default: throw new ErroBanco(`Unrecognized expression '${op}'`);
  }
}
const p2 = n => String(n).padStart(2, '0');

// ---------- mudanças ----------
function poe(d, p, f, cria = true) {
  const ks = p.split('.'); let x = d;
  for (let i = 0; i < ks.length - 1; i++) { if (x[ks[i]] === undefined) { if (!cria) return; x[ks[i]] = {}; } x = x[ks[i]]; if (x === null || typeof x !== 'object') throw new ErroBanco(`Cannot create field '${ks[i + 1]}' in element {${ks[i]}: ${mostra(x)}}`); }
  const k = ks.at(-1); if (Array.isArray(x) && !/^\d+$/.test(k)) throw new ErroBanco(`Cannot create field '${k}' in element {${ks.at(-2)}: ${mostra(x)}}`); const v = f(x[k], k in x); if (v === undefined) { if (Array.isArray(x)) x[k] = null; else delete x[k]; } else x[k] = v;
}
function aplica(d, u, { filtro = {}, arrayFilters = [], inserindo } = {}) {
  if (Array.isArray(u)) { for (const e of u) { const [op] = Object.keys(e); if (!['$set', '$addFields', '$unset', '$project', '$replaceWith'].includes(op)) throw new ErroBanco(`${op} is not allowed to be used within an update`); d = ESTAGIOS[op]([d], e[op])[0]; } return d; }
  const ops = Object.keys(u); if (!ops.length || !ops[0].startsWith('$')) throw new ErroBanco('Update document requires atomic operators', null, 'MongoInvalidArgumentError');
  const original = copia(d);
  const alvos = p => { // posição: lista.$ (a que o filtro achou) e lista.$[x] (arrayFilters)
    if (!p.includes('$')) return [p]; const ks = p.split('.'), i = ks.findIndex(k => k.startsWith('$')), base = ks.slice(0, i).join('.'), resto = ks.slice(i + 1), l = pega(original, base); if (!Array.isArray(l)) throw new ErroBanco(`The path '${base}' must exist in the document in order to apply array updates.`);
    const serve = ks[i] === '$' ? (() => { const fs = Object.entries(filtro).filter(([k]) => k === base || k.startsWith(`${base}.`)); if (!fs.length) throw new ErroBanco('The positional operator did not find the match needed from the query.'); const j = l.findIndex(x => fs.every(([k, c]) => (k === base ? (obj(c) && c.$elemMatch ? casa(x, c.$elemMatch) : campo([x], c)) : campo(valores(x, k.slice(base.length + 1)), c)))); return (_, n) => n === j; })() : ks[i] === '$[]' ? () => true : (() => { const id = ks[i].slice(2, -1), af = arrayFilters.find(z => Object.keys(z)[0].split('.')[0] === id); if (!af) throw new ErroBanco(`No array filter found for identifier '${id}' in path '${p}'`); return x => Object.entries(af).every(([k, c]) => (k === id ? campo([x], c) : campo(valores(x, k.slice(id.length + 1)), c))); })();
    return l.map((x, n) => (serve(x, n) ? [base, n, ...resto].join('.') : null)).filter(Boolean);
  };
  for (const [op, cs] of Object.entries(u)) for (const [p0, v] of Object.entries(cs)) for (const p of alvos(p0)) {
    if (p === '_id' && !inserindo && !igual(d._id, v)) throw new ErroBanco(`Performing an update on the path '_id' would modify the immutable field '_id'`);
    const numero = x => { if (x !== undefined && typeof x !== 'number') throw new ErroBanco(`Cannot apply ${op} to a value of non-numeric type. {_id: ${mostra(d._id)}} has the field '${p.split('.').at(-1)}' of non-numeric type ${tipoDe(x)}`); return x; };
    const lista = x => { if (x !== undefined && !Array.isArray(x)) throw new ErroBanco(op === '$push' ? `The field '${p}' must be an array but is of type ${tipoDe(x)} in document {_id: ${mostra(d._id)}}` : `Cannot apply ${op} to a non-array field. Field named '${p.split('.').at(-1)}' has non-array type ${tipoDe(x)}`); return x || []; };
    switch (op) {
      case '$set': poe(d, p, () => copia(v)); break; case '$setOnInsert': if (inserindo) poe(d, p, () => copia(v)); break; case '$unset': poe(d, p, () => undefined, false); break;
      case '$inc': poe(d, p, x => +((numero(x) ?? 0) + v).toPrecision(15)); break; case '$mul': poe(d, p, x => +((numero(x) ?? 0) * v).toPrecision(15)); break; case '$min': poe(d, p, x => (x === undefined || cmp(v, x) < 0 ? v : x)); break; case '$max': poe(d, p, x => (x === undefined || cmp(v, x) > 0 ? v : x)); break;
      case '$push': poe(d, p, x => { const e = obj(v) && v.$each ? v.$each : [v]; let l = [...lista(x), ...copia(e)]; if (obj(v) && v.$sort) l = ordena(l, v.$sort); if (obj(v) && v.$slice != null) l = v.$slice < 0 ? l.slice(v.$slice) : l.slice(0, v.$slice); return l; }); break;
      case '$addToSet': poe(d, p, x => { const l = [...lista(x)]; for (const y of obj(v) && v.$each ? v.$each : [v]) if (!l.some(z => igual(z, y))) l.push(copia(y)); return l; }); break;
      case '$pullAll': poe(d, p, x => (x === undefined ? undefined : lista(x).filter(y => !lista(v).some(z => igual(y, z)))), false); break;
      case '$pull': poe(d, p, x => (x === undefined ? undefined : lista(x).filter(y => !(obj(v) ? (Object.keys(v)[0]?.startsWith('$') ? campo([y], v) : obj(y) && casa(y, v)) : igual(y, v)))), false); break; case '$pop': poe(d, p, x => (v > 0 ? lista(x).slice(0, -1) : lista(x).slice(1)), false); break;
      case '$rename': { const x = pega(d, p); if (x !== undefined) { poe(d, p, () => undefined, false); poe(d, v, () => x); } break; }
      case '$currentDate': poe(d, p, () => new Date(AGORA())); break; default: throw new ErroBanco(`Unknown modifier: ${op}. Expected a valid update modifier or pipeline-style update specified as an array`);
    }
  }
  return d;
}
function ordena(l, s) { if (typeof s === 'number') return [...l].sort((a, b) => cmp(a, b) * s); const ks = Object.entries(s), ch = (d, k, dir) => { const v = valores(d, k); if (!v.length) return undefined; const e = v.flatMap(x => (Array.isArray(x) && x.length ? x : [x])).sort(cmp); return dir > 0 ? e[0] : e.at(-1); }; return l.map((d, i) => [d, i]).sort((a, b) => { for (const [k, dir] of ks) { const c = obj(dir) ? (b[0].__score ?? 0) - (a[0].__score ?? 0) : cmp(ch(a[0], k, dir), ch(b[0], k, dir)) * dir; if (c) return c; } return a[1] - b[1]; }).map(x => x[0]); }
function projeta(d, p) {
  const es = Object.entries(p), inc = es.some(([k, v]) => k !== '_id' && !(v === 0 || v === false));
  if (es.some(([k, v]) => k !== '_id' && (v === 0 || v === false)) && inc) throw new ErroBanco(`Invalid $project :: caused by :: Cannot do ${es[0][1] ? 'exclusion' : 'inclusion'} on field ${es.find(([k, v]) => k !== '_id' && !!v !== !!es.find(([k2]) => k2 !== '_id')[1])?.[0]} in ${es[0][1] ? 'inclusion' : 'exclusion'} projection`);
  if (!inc && es.some(([k]) => k !== '_id' || es.length === 1) && !(es.length === 1 && es[0][0] === '_id' && es[0][1])) { const r = copia(d); es.forEach(([k, v]) => { if (!v) poeEm(r, k.split('.'), x => undefined); }); return r; }
  const r = {}; if (p._id !== 0 && p._id !== false && '_id' in d && (p._id === undefined || p._id === 1 || p._id === true)) r._id = d._id;
  const so = (x, ks) => { if (Array.isArray(x)) return x.map(y => so(y, ks)).filter(y => y !== undefined); if (!obj(x) || !(ks[0] in x)) return ks.length && obj(x) ? {} : undefined; return { [ks[0]]: ks.length === 1 ? copia(x[ks[0]]) : so(x[ks[0]], ks.slice(1)) ?? {} }; };
  const junta = (a, b) => { if (Array.isArray(a) && Array.isArray(b)) return a.map((x, i) => junta(x, b[i])); if (obj(a) && obj(b)) { const o = { ...a }; for (const k in b) o[k] = k in o ? junta(o[k], b[k]) : b[k]; return o; } return b === undefined ? a : b; };
  const simples = es.filter(([k, v]) => k !== '_id' && (v === 1 || v === true)), novos = es.filter(([k, v]) => !(v === 1 || v === true || v === 0 || v === false));
  let base = {}; for (const [k] of simples) { const x = so(d, k.split('.')); if (x && Object.keys(x).length) base = junta(base, x); } for (const k of Object.keys(d)) if (k in base && k !== '_id') r[k] = base[k]; // mantém a ordem do documento, como o MongoDB
  for (const [k, v] of novos) { const x = obj(v) && v.$slice != null ? (v.$slice < 0 ? d[k]?.slice(v.$slice) : d[k]?.slice(0, v.$slice)) : obj(v) && v.$elemMatch ? d[k]?.filter(y => casa(y, v.$elemMatch)).slice(0, 1) : conta(v, d); if (x !== undefined) poe(r, k, () => x); } return r;
}
function poeEm(d, ks, f) { if (Array.isArray(d)) { d.forEach(x => poeEm(x, ks, f)); return; } if (!obj(d) || !(ks[0] in d)) return; if (ks.length === 1) { const v = f(d[ks[0]]); if (v === undefined) delete d[ks[0]]; else d[ks[0]] = v; } else poeEm(d[ks[0]], ks.slice(1), f); }

// ---------- agregação ----------
const ESTAGIOS = {
  $match: (ds, a) => ds.filter(d => casa(d, a)), $project: (ds, a) => ds.map(d => projeta(d, a)), $limit: (ds, a) => ds.slice(0, a), $skip: (ds, a) => ds.slice(a), $count: (ds, a) => (ds.length ? [{ [a]: ds.length }] : []),
  $sort: (ds, a) => ordena(ds, a), $set: (ds, a) => ds.map(d => { const r = copia(d); for (const [k, e] of Object.entries(a)) { const v = conta(e, d); if (v === undefined) poe(r, k, () => undefined); else poe(r, k, () => v); } return r; }),
  $addFields: (ds, a) => ESTAGIOS.$set(ds, a), $unset: (ds, a) => ds.map(d => projeta(d, Object.fromEntries([].concat(a).map(k => [k, 0])))), $replaceRoot: (ds, a) => ds.map(d => conta(a.newRoot, d)), $replaceWith: (ds, a) => ds.map(d => conta(a, d)),
  $unwind: (ds, a) => { const p = (a.path || a).slice(1); return ds.flatMap(d => { const v = pega(d, p); if (!Array.isArray(v)) return v === undefined || v === null ? (a.preserveNullAndEmptyArrays ? [d] : []) : [d]; if (!v.length && a.preserveNullAndEmptyArrays) return [d]; return v.map(x => { const r = copia(d); poe(r, p, () => x); return r; }); }); },
  $group: (ds, a) => { const g = new Map(); if (!('_id' in a)) throw new ErroBanco('a group specification must include an _id'); for (const d of ds) { const id = conta(a._id, d) ?? null, k = chave(id); if (!g.has(k)) g.set(k, [id, []]); g.get(k)[1].push(d); }
    return [...g.values()].map(([id, l]) => { const r = { _id: id }; for (const [k, e] of Object.entries(a)) { if (k === '_id') continue; const [op] = Object.keys(obj(e) ? e : {}); if (!op?.startsWith('$')) throw new ErroBanco(`The field '${k}' must be an accumulator object`); const vs = l.map(d => (op === '$count' ? 1 : conta(e[op], d))), ns = vs.filter(x => typeof x === 'number'), ok = vs.filter(x => !nulo(x));
      r[k] = op === '$sum' ? soma(ns) : op === '$count' ? l.length : op === '$avg' ? (ns.length ? soma(ns) / ns.length : null) : op === '$min' ? [...ok].sort(cmp)[0] ?? null : op === '$max' ? [...ok].sort(cmp).at(-1) ?? null : op === '$push' ? vs.filter(x => x !== undefined) : op === '$addToSet' ? vs.filter((x, i) => x !== undefined && vs.findIndex(y => igual(x, y)) === i) : op === '$first' ? vs[0] ?? null : op === '$last' ? vs.at(-1) ?? null : (() => { throw new ErroBanco(`unknown group operator '${op}'`); })(); } return r; }); },
  $sortByCount: (ds, a) => ordena(ESTAGIOS.$group(ds, { _id: a, count: { $sum: 1 } }), { count: -1 }),
};
export const chave = v => JSON.stringify(pura(v));
// do valor para JSON simples (datas e ids viram { $date } e { $oid }) e de volta
// a nota do MongoDB: em cada campo, cada palavra achada vale de 0,5 a 1, mais quando o campo é curto; repetida, soma cada vez menos
const notaTexto = (d, campos, q) => campos.reduce((s, k) => { const ps = palavras(valores(d, k).flat().join(' ')); return s + q.reduce((r, w) => { const n = ps.filter(x => x === w).length; return n ? r + (2 - 2 ** (1 - n)) * (0.5 * n / ps.length + 0.5) * (ps.length === 1 ? 1.1 : 1) : r; }, 0); }, 0);
export const pura = v => (v instanceof Date ? { $date: v.toISOString() } : v instanceof Id ? { $oid: v.v } : v instanceof RegExp ? { $regex: v.source } : Array.isArray(v) ? v.map(pura) : obj(v) ? Object.fromEntries(Object.entries(v).filter(([k, x]) => x !== undefined && !k.startsWith('__')).map(([k, x]) => [k, pura(x)])) : v);
// como o mongosh escreve
export function mostra(v, n = 0) {
  if (v === undefined) return 'undefined'; if (v === null) return 'null'; if (typeof v === 'string') return v.includes("'") ? JSON.stringify(v) : `'${v}'`; if (v instanceof Date || v?.$date) return `ISODate('${v.$date || v.toISOString()}')`; if (v instanceof Id || v?.$oid) return `ObjectId('${v.$oid || v.v}')`; if (typeof v !== 'object') return String(v);
  const ps = Array.isArray(v) ? v.map(x => mostra(x, n + 2)) : Object.entries(v).map(([k, x]) => `${/^[A-Za-z_$][\w$]*$/.test(k) ? k : `'${k}'`}: ${mostra(x, n + 2)}`), [a, b] = Array.isArray(v) ? '[]' : '{}'; if (!ps.length) return a + b;
  const um = `${a} ${ps.join(', ')} ${b}`; if (um.length + n <= 72 && !um.includes('\n')) return um; const r = ' '.repeat(n + 2); return `${a}\n${r}${ps.join(`,\n${r}`)}\n${' '.repeat(n)}${b}`;
}

const soEq = v => (obj(v) && Object.keys(v).join() === '$eq' ? v.$eq : v); // { $eq: x } é o mesmo que x
// ---------- o banco ----------
const cos = (a, b) => { let p = 0, x = 0, y = 0; for (let i = 0; i < a.length; i++) { p += a[i] * b[i]; x += a[i] ** 2; y += b[i] ** 2; } return x && y ? p / Math.sqrt(x * y) : 0; };
export function criarDoc({ sementes } = {}) {
  const cols = {}; let serie = 1, agora = Date.parse(AGORA());
  const nova = n => (cols[n] ||= { docs: [], ix: { _id_: { key: { _id: 1 }, unique: true } } });
  const so = n => cols[n] || { docs: [], ix: {} };
  const entradas = (c, ix) => c.docs.flatMap((d, pos) => { let es = [[]]; for (const k of Object.keys(ix.key)) { const v = valores(d, k), l = v.flatMap(x => (Array.isArray(x) ? (x.length ? x : [undefined]) : [x])); const u = (l.length ? l : [null]).filter((x, i, a) => a.findIndex(y => igual(x ?? null, y ?? null)) === i); es = es.flatMap(e => u.map(x => [...e, x ?? null])); } return es.map(e => ({ e, pos })); }).sort((a, b) => { const ds = Object.values(ix.key); for (let i = 0; i < ds.length; i++) { const r = cmp(a.e[i], b.e[i]) * ds[i]; if (r) return r; } return a.pos - b.pos; });
  // que parte de um filtro cada campo do índice resolve: igualdade, faixa ou nada
  const resolve = (f, k) => { let c = f[k]; if (c === undefined) c = (f.$and || []).map(x => x[k]).find(x => x !== undefined); if (c === undefined) return null; if (!obj(c)) return c instanceof RegExp ? (c.source.startsWith('^') && !c.flags ? 'faixa' : 'filtro') : 'igual'; const o = Object.keys(c); if (!o[0]?.startsWith('$')) return 'igual'; if (o.every(x => x === '$eq')) return 'igual'; if (o.includes('$in')) return 'lista'; if (o.some(x => ['$gt', '$gte', '$lt', '$lte'].includes(x))) return 'faixa'; if (c.$regex) return String(c.$regex.source ?? c.$regex).startsWith('^') ? 'faixa' : 'filtro'; if ('$ne' in c || '$nin' in c || '$exists' in c) return 'filtro'; return null; };
  function plano(c, f, sort, limite, proj, pula = 0, dica) {
    const ns = Object.keys(sort || {}), N = c.docs.length;
    if (f.$text) { const t = Object.entries(c.ix).find(([, x]) => x.texto); if (!t) throw new ErroBanco('text index required for $text query'); const q = palavras(f.$text.$search); c.docs.forEach(d => { Object.defineProperty(d, '__txt', { value: t[1].campos.flatMap(k => valores(d, k).flatMap(x => palavras([].concat(x).join(' ')))), configurable: true, writable: true }); }); const pos = c.docs.map((d, i) => i).filter(i => q.some(w => c.docs[i].__txt.includes(w))); const achou = pos.filter(i => casa(c.docs[i], f)).map(i => { const d = copia(c.docs[i]); const n = notaTexto(c.docs[i], t[1].campos, q); Object.defineProperty(d, '__score', { value: n, enumerable: false }); return [d, i]; }); let l = achou; if (sort) { const o = ordena(l.map(x => x[0]), sort); l = o.map(d => l.find(x => x[0] === d)); } return { nome: t[0], estagio: 'TEXT_MATCH', chaves: q.reduce((s, w) => s + c.docs.filter(d => d.__txt.includes(w)).length, 0), lidos: pos, sai: l.slice(pula, limite ? pula + limite : undefined), ordenou: !!sort }; }
    const todos = () => { let lidos = [], sai = []; if (sort) { lidos = c.docs.map((_, i) => i); sai = ordena(c.docs.map((d, i) => Object.assign(Object.create({ __i: i }), d)).filter(d => casa(d, f)), sort).map(d => [c.docs[Object.getPrototypeOf(d).__i], Object.getPrototypeOf(d).__i]); if (limite) sai = sai.slice(0, pula + limite); } else for (let i = 0; i < N; i++) { lidos.push(i); if (casa(c.docs[i], f)) sai.push([c.docs[i], i]); if (limite && sai.length >= pula + limite) break; } return { nome: null, estagio: 'COLLSCAN', chaves: 0, lidos, sai: sai.slice(pula), ordenou: !!sort }; };
    const ps = []; for (const [nome, ix] of Object.entries(c.ix)) {
      if (ix.texto) continue; const ks = Object.keys(ix.key), rs = ks.map(k => resolve(f, k)); if (ix.partialFilterExpression && !Object.entries(ix.partialFilterExpression).every(([k, v]) => k in f && chave(soEq(f[k])) === chave(soEq(v)))) continue; if (nome === '_id_' && !rs[0]) { if (!(ns[0] === '_id')) continue; }
      let n = 0; while (rs[n] === 'igual') n++; const pre = n; const ordSort = ns.length && ns.every((k, i) => { const j = pre + i; return ks[j] === k; }) && [1, -1].some(s => ns.every((k, i) => ix.key[k] * s === sort[k])); const soSort = ns.length && !ordSort && ns.filter(k => !(ks.slice(0, pre).includes(k))).every((k, i) => ks[pre + i] === k) && [1, -1].some(s => ns.filter(k => !ks.slice(0, pre).includes(k)).every(k => ix.key[k] * s === sort[k]));
      const serveSort = ordSort || soSort; if (!rs[0] && !serveSort && nome !== dica) continue; if (ix.sparse && !rs[0]) continue;
      let es = ix.partialFilterExpression ? entradas({ docs: c.docs }, ix).filter(x => casa(c.docs[x.pos], ix.partialFilterExpression)) : entradas(c, ix); const inv = serveSort && sort[ns.find(k => !ks.slice(0, pre).includes(k)) ?? ns[0]] !== ix.key[ns.find(k => !ks.slice(0, pre).includes(k)) ?? ns[0]] && ns.some(k => !ks.slice(0, pre).includes(k)); if (inv) es = es.reverse();
      const dentro = (e, i) => { const k = ks[i], g = f[k] ?? (f.$and || []).map(x => x[k]).find(x => x !== undefined); return campo(e[i] === undefined ? [] : [e[i]], g); };
      const limiteChave = e => { for (let i = 0; i < ks.length; i++) { if (rs[i] === 'igual' || rs[i] === 'lista' || rs[i] === 'faixa') { if (!dentro(e, i)) return false; } else return true; if (rs[i] !== 'igual') return true; } return true; };
      const faixa = es.filter(x => limiteChave(x.e)); const lidos = [], sai = [], visto = new Set(); let chaves = 0; const cob = proj && coberta(proj, ks) && !es.some(x => valores(c.docs[x.pos], ks[0]).some(Array.isArray)) && Object.keys(f).every(k => ks.includes(k));
      for (const x of faixa) { chaves++; const okChave = ks.every((k, i) => !(rs[i] && rs[i] !== null) || dentro(x.e, i)); if (!okChave || visto.has(x.pos)) continue; visto.add(x.pos); if (!cob) lidos.push(x.pos); if (casa(c.docs[x.pos], f)) { sai.push([c.docs[x.pos], x.pos]); if (limite && serveSort && sai.length >= pula + limite) break; if (limite && !sort && sai.length >= pula + limite) break; } }
      let l = sai; if (sort && !serveSort) { const m = new Map(sai.map(x => [x[0], x])); l = ordena(sai.map(x => x[0]), sort).map(d => m.get(d)); } if (limite) l = l.slice(0, pula + limite); ps.push({ nome, estagio: 'IXSCAN', chaves, lidos, sai: l.slice(pula), ordenou: !!(sort && !serveSort), coberta: !!cob, custo: chaves + lidos.length + (sort && !serveSort ? sai.length * 2 : 0), util: rs[0] ? 0 : 1 });
    }
    if (dica) { const p = ps.find(x => x.nome === dica); if (!p) throw new ErroBanco('error processing query: planner returned error :: caused by :: hint provided does not correspond to an existing index'); return p; }
    const t = todos(); t.custo = 2 * t.lidos.length + (sort ? t.sai.length : 0); const comFiltro = ps.filter(p => !p.util || sort); if (!comFiltro.length) return t; comFiltro.sort((a, b) => a.custo - b.custo); return comFiltro[0];
  }
  const coberta = (p, ks) => p._id === 0 && Object.entries(p).every(([k, v]) => (k === '_id' ? !v || ks.includes('_id') : v === 1 && ks.includes(k)));
  const leu = (nome, c, p, extra = {}) => ({ tipo: 'doc', col: nome, total: c.docs.length, docs: p.lidos.length, chaves: p.chaves, lidos: p.lidos, achados: p.sai.map(x => x[1]), indice: p.nome, ordenou: p.ordenou, coberta: !!p.coberta, devolvidos: p.sai.length, ...extra });
  const valida = (c, d) => { if (!c.valid || c.valid.acao === 'warn') return; const mot = []; const ok = c.valid.regra.$jsonSchema ? esquema(d, c.valid.regra.$jsonSchema, mot) && casa(d, Object.fromEntries(Object.entries(c.valid.regra).filter(([k]) => k !== '$jsonSchema'))) : casa(d, c.valid.regra); if (!ok) { const e = new ErroBanco('Document failed validation'); e.motivos = mot; throw e; } };
  const unico = (nome, c, d, pos = -1) => { for (const [n, ix] of Object.entries(c.ix)) { if (!ix.unique) continue; if (ix.partialFilterExpression && !casa(d, ix.partialFilterExpression)) continue; const k = Object.keys(ix.key); if (ix.sparse && k.every(x => pega(d, x) === undefined)) continue; if (c.docs.some((x, i) => i !== pos && k.every(z => igual(pega(x, z) ?? null, pega(d, z) ?? null)))) throw new ErroBanco(`E11000 duplicate key error collection: mercado.${nome} index: ${n} dup key: { ${k.map(z => `${z}: ${typeof pega(d, z) === 'string' ? JSON.stringify(pega(d, z)) : mostra(pega(d, z))}`).join(', ')} }`); } };
  const novoId = () => new Id((0x67f00000 + serie).toString(16) + 'a1b2c3d4e5' + String(serie++).padStart(6, '0'));
  function insere(nome, d0) { const c = nova(nome); if (!obj(d0)) throw new ErroBanco('Argument "doc" must be an object', null, 'MongoInvalidArgumentError'); const d = '_id' in d0 ? copia(d0) : { _id: novoId(), ...copia(d0) }; if (c.docs.length >= TETO) CABE(); valida(c, d); unico(nome, c, d); c.docs.push(d); return d._id; }
  // índice com prazo: some quem tem uma data vencida no campo (o MongoDB faz esta faxina mais ou menos a cada minuto)
  const vence = () => { for (const c of Object.values(cols)) for (const ix of Object.values(c.ix)) { const ks = Object.keys(ix.key); if (ix.expireAfterSeconds == null || ks.length > 1) continue; c.docs = c.docs.filter(d => { const v = [].concat(pega(d, ks[0]) ?? []).filter(x => x instanceof Date); return !v.length || Math.min(...v) + ix.expireAfterSeconds * 1000 > agora; }); } };
  const custoIx = c => Object.keys(c.ix).length;
  // busca por vetor: exata compara com todos; aproximada caminha por vizinhos já ligados e pode perder alguém
  function vetor(nome, a) {
    const c = so(nome), q = a.queryVector; if (!Array.isArray(q)) throw new ErroBanco('"queryVector" is required'); if (!a.limit) throw new ErroBanco('"limit" is required'); if (!a.exact && !a.numCandidates) throw new ErroBanco('"numCandidates" is required'); if (!a.exact && a.numCandidates < a.limit) throw new ErroBanco('"numCandidates" must be greater than or equal to "limit"');
    const V = c.docs.map(d => pega(d, a.path)); V.forEach(v => { if (v && v.length !== q.length) throw new ErroBanco(`vector field is indexed with ${v.length} dimensions but queried with ${q.length}`); }); const passa = i => !a.filter || casa(c.docs[i], a.filter), nota = i => (1 + cos(V[i], q)) / 2; let vis;
    if (a.exact) vis = V.map((v, i) => i).filter(i => V[i] && passa(i)); else {
      const viz = V.map((v, i) => (v ? V.map((w, j) => j).filter(j => j !== i && V[j]).sort((x, y) => cos(V[y], v) - cos(V[x], v)).slice(0, 5) : [])); viz.forEach((l, i) => l.forEach(j => { if (viz[j].length < 8 && !viz[j].includes(i)) viz[j].push(i); }));
      const visto = new Set([0]), fila = [0]; let top = [0]; while (fila.length) { fila.sort((x, y) => nota(y) - nota(x)); const x = fila.shift(); if (top.length >= a.numCandidates && nota(x) < nota(top.at(-1))) break; for (const y of viz[x]) if (!visto.has(y)) { visto.add(y); if (top.length < a.numCandidates || nota(y) > nota(top.at(-1))) { fila.push(y); top.push(y); top.sort((m, n) => nota(n) - nota(m)); top = top.slice(0, a.numCandidates); } } } vis = [...visto]; var cand = top.filter(passa);
    }
    const ord = (cand || vis).slice().sort((x, y) => nota(y) - nota(x) || x - y).slice(0, a.limit); const ds = ord.map(i => { const d = copia(c.docs[i]); Object.defineProperty(d, '__score', { value: +nota(i).toFixed(6), enumerable: false }); return d; });
    return { ds, leit: { tipo: 'doc', col: nome, total: c.docs.length, docs: vis.length, chaves: 0, lidos: vis, achados: ord, indice: a.exact ? null : a.index, devolvidos: ds.length, vetor: true } };
  }
  function agrega(nome, pl) {
    if (!Array.isArray(pl)) pl = [pl]; let ds, leit, resto = pl; const c = so(nome);
    for (const e of pl) { const ks = Object.keys(e); if (ks.length !== 1) throw new ErroBanco('A pipeline stage specification object must contain exactly one field.'); }
    if (pl[0]?.$vectorSearch) { const r = vetor(nome, pl[0].$vectorSearch); ds = r.ds; leit = r.leit; resto = pl.slice(1); } else { let f = {}, s = null, lim = 0, k = 0; if (pl[k]?.$match) f = pl[k++].$match; if (pl[k]?.$sort) s = pl[k++].$sort; if (s && pl[k]?.$limit) lim = pl[k++].$limit; else if (!s && pl[k]?.$limit) lim = pl[k++].$limit; const p = plano(c, f, s, lim); ds = p.sai.map(x => { const d = copia(x[0]); if (x[0].__score != null) Object.defineProperty(d, '__score', { value: x[0].__score, enumerable: false }); return d; }); leit = leu(nome, c, p); resto = pl.slice(k); }
    const manter = (a, b) => b; for (const e of resto) { const [op] = Object.keys(e), a = e[op];
      if (op === '$lookup') { const o = so(a.from); if (ds.length * o.docs.length > 3e6) throw new ErroBanco('esta junção é grande demais para a bancada: filtre antes|this join is too big for the bench: filter first', undefined, 'SyntaxError'); let n = 0; const porId = a.foreignField === '_id' || Object.values(o.ix).some(x => Object.keys(x.key)[0] === a.foreignField), outros = new Set(); ds = ds.map(d => { const v = pega(d, a.localField), vs = Array.isArray(v) ? v : [v ?? null], l = o.docs.filter((x, i) => { const ok = vs.some(y => testa(valores(x, a.foreignField), '$eq', y)); if (ok || !porId) outros.add(i); return ok; }); n += porId ? l.length : o.docs.length; const r = copia(d); poe(r, a.as, () => copia(l)); return r; }); leit = { ...leit, docs: leit.docs + n, juncao: { col: a.from, docs: n, total: o.docs.length, lidos: [...outros] } }; continue; }
      if (op === '$merge' || op === '$out') { const t = op === '$out' ? a : a.into || a, al = nova(t); if (op === '$out') al.docs = []; ds.forEach(d => { const i = al.docs.findIndex(x => igual(x._id, d._id)); if (i < 0) { if (a.whenNotMatched === 'fail') throw new ErroBanco('$merge could not find a matching document in the target collection for at least one document in the source collection'); if (a.whenNotMatched !== 'discard') al.docs.push(copia(d)); } else if (a.whenMatched === 'keepExisting') { /* fica como está */ } else if (a.whenMatched === 'fail') throw new ErroBanco(`E11000 duplicate key error collection: mercado.${t} index: _id_ dup key: { _id: ${mostra(d._id)} }`); else if (a.whenMatched === 'replace') al.docs[i] = copia(d); else Object.assign(al.docs[i], copia(d)); }); leit.escritas = ds.length; ds = []; continue; }
      if (op === '$indexStats') { ds = Object.entries(c.ix).map(([name, x]) => ({ name, key: x.key, accesses: { ops: x.usos || 0 } })); continue; } if (!ESTAGIOS[op]) throw new ErroBanco(`Unrecognized pipeline stage name: '${op}'`);
      if (ds.length > 40000 || (op === '$unwind' && ds.reduce((s, d) => { const v = pega(d, String(a?.path ?? a).replace(/^\$/, '')); return s + (Array.isArray(v) ? v.length * (JSON.stringify(d).length + 1) : 0); }, 0) > 4e7)) throw new ErroBanco('esta etapa multiplicou demais os documentos para a bancada|this stage multiplied the documents too much for the bench', undefined, 'SyntaxError'); const notas = ds.map(d => d.__score); const r = ESTAGIOS[op](ds, a); if (notas.some(x => x != null) && ['$project', '$set', '$addFields', '$unset'].includes(op)) r.forEach((d, i) => Object.defineProperty(d, '__score', { value: notas[i], enumerable: false, configurable: true })); ds = manter(ds, r); }
    if (resto.length) leit.saida = ds.length; return { ds, leit };
  }
  const METODOS = {
    insertOne: (n, d) => ({ txt: { acknowledged: true, insertedId: insere(n, d) }, esc: [1, custoIx(so(n))] }),
    insertMany: (n, l, o) => { if (!Array.isArray(l)) throw new ErroBanco('Argument "docs" must be an array of documents', null, 'MongoInvalidArgumentError'); const ids = {}; let er = null; l.forEach((d, i) => { if (er && o?.ordered !== false) return; try { ids[i] = insere(n, d); } catch (x) { er ||= x; } }); if (er) { er.nome = 'MongoBulkWriteError'; er.inseridos = Object.keys(ids).length; throw er; } return { txt: { acknowledged: true, insertedIds: ids }, esc: [l.length, custoIx(so(n))] }; },
    countDocuments: (n, f = {}) => { const c = so(n), p = plano(c, f); return { valor: p.sai.length, leit: leu(n, c, p) }; }, estimatedDocumentCount: n => ({ valor: so(n).docs.length }),
    distinct: (n, k, f = {}) => { const c = so(n), p = plano(c, f); return { valor: abre(p.sai.flatMap(x => valores(x[0], k))).filter(x => !Array.isArray(x)).filter((x, i, a) => a.findIndex(y => igual(x, y)) === i).sort(cmp), leit: leu(n, c, p) }; },
    updateOne: (n, f, u, o) => muda(n, f, u, o, true), updateMany: (n, f, u, o) => muda(n, f, u, o, false),
    replaceOne: (n, f, d, o = {}) => { const c = nova(n), i = c.docs.findIndex(x => casa(x, f)); if (Object.keys(d)[0]?.startsWith('$')) throw new ErroBanco('Replacement document must not contain atomic operators', null, 'MongoInvalidArgumentError'); if (i < 0) { if (o.upsert) { insere(n, d); return { txt: { acknowledged: true, insertedId: null, matchedCount: 0, modifiedCount: 0, upsertedCount: 1 } }; } return { txt: { acknowledged: true, insertedId: null, matchedCount: 0, modifiedCount: 0, upsertedCount: 0 } }; } const r = { _id: c.docs[i]._id, ...copia(d) }; valida(c, r); unico(n, c, r, i); c.docs[i] = r; return { txt: { acknowledged: true, insertedId: null, matchedCount: 1, modifiedCount: 1, upsertedCount: 0 }, esc: [1, custoIx(c)] }; },
    deleteOne: (n, f) => apaga(n, f, true), deleteMany: (n, f) => apaga(n, f, false),
    findOneAndUpdate: (n, f, u, o = {}) => { const c = nova(n), p = plano(c, f, o.sort, 1), x = p.sai[0]; if (!x) { if (o.upsert) { muda(n, f, u, o, true); return { valor: o.returnDocument === 'after' ? c.docs.at(-1) : null }; } return { valor: null }; } const antes = copia(x[0]); muda(n, { _id: x[0]._id, ...f }, u, o, true); return { valor: copia(o.returnDocument === 'after' || o.returnNewDocument ? c.docs[x[1]] : antes), leit: leu(n, c, p), esc: [1, custoIx(c)] }; },
    createIndex: (n, k, o = {}) => { const c = nova(n), nome = o.name || Object.entries(k).map(([a, b]) => `${a}_${b}`).join('_'); if (Object.values(k).some(v => ['hashed', '2dsphere', '2d'].includes(v))) throw new ErroBanco('o MongoDB tem este tipo de índice, mas esta bancada só faz os de ordem (1 e -1) e o de texto|MongoDB has this kind of index, but this bench only builds ordered ones (1 and -1) and text', undefined, 'SyntaxError'); for (const v of Object.values(k)) if (v !== 1 && v !== -1 && v !== 'text') throw new ErroBanco(`Values in v:2 index key pattern cannot be of type ${tipoDe(v)}. Only numbers > 0, numbers < 0, and strings are allowed.`); const ix = { key: k, ...o }; if (Object.values(k).includes('text')) { ix.texto = true; ix.campos = Object.keys(k); } if (c.ix[nome]) { if (chave(c.ix[nome].key) !== chave(k)) throw new ErroBanco(`An existing index has the same name as the requested index.`); } if (o.unique) { const vs = new Set(); for (const d of c.docs) { if (o.partialFilterExpression && !casa(d, o.partialFilterExpression)) continue; const z = chave(Object.keys(k).map(x => pega(d, x) ?? null)); if (vs.has(z)) throw new ErroBanco(`Index build failed: E11000 duplicate key error collection: mercado.${n} index: ${nome} dup key: { ${Object.keys(k).map(x => `${x}: ${typeof pega(d, x) === 'string' ? JSON.stringify(pega(d, x)) : mostra(pega(d, x))}`).join(', ')} }`); vs.add(z); } } c.ix[nome] = ix; return { valor: nome }; },
    createIndexes: (n, ks, o) => { if (!Array.isArray(ks)) throw new ErroBanco('Argument "keyPatterns" must be an array', null, 'MongoshInvalidInputError'); return { valor: ks.map(k => METODOS.createIndex(n, k, o).valor) }; },
    dropIndexes: n => { const c = nova(n), q = Object.keys(c.ix).length; for (const k of Object.keys(c.ix)) if (k !== '_id_') delete c.ix[k]; return { valor: { nIndexesWas: q, msg: 'non-_id indexes dropped for collection', ok: 1 } }; },
    bulkWrite: (n, l) => { if (!Array.isArray(l)) throw new ErroBanco('Argument "operations" must be an array', null, 'MongoshInvalidInputError'); const t = { acknowledged: true, insertedCount: 0, matchedCount: 0, modifiedCount: 0, deletedCount: 0, upsertedCount: 0 }; let e = 0, leit; for (const o of l) { if (!obj(o) || !obj(Object.values(o)[0])) throw new ErroBanco('cada item do bulkWrite é um objeto como { updateOne: { filter: …, update: … } }|each bulkWrite item is an object like { updateOne: { filter: …, update: … } }', undefined, 'SyntaxError'); const [k] = Object.keys(o), a = o[k]; if (!['insertOne', 'updateOne', 'updateMany', 'replaceOne', 'deleteOne', 'deleteMany'].includes(k)) throw new ErroBanco(`Unknown bulkWrite operation: ${k}`, null, 'MongoInvalidArgumentError'); const r = METODOS[k](n, ...(k === 'insertOne' ? [a.document] : k.startsWith('delete') ? [a.filter] : [a.filter, k === 'replaceOne' ? a.replacement : a.update, a])); if (k === 'insertOne') t.insertedCount++; for (const c of ['matchedCount', 'modifiedCount', 'deletedCount', 'upsertedCount']) t[c] += r.txt[c] || 0; if (r.esc) e += r.esc[0] * r.esc[1]; if (r.leit) leit = r.leit; } return { txt: t, leit, esc: [e, 1] }; },
    dropIndex: (n, x) => { const c = nova(n), nome = typeof x === 'string' ? x : Object.entries(c.ix).find(([, i]) => chave(i.key) === chave(x))?.[0]; if (nome === '_id_') throw new ErroBanco('cannot drop _id index'); if (!c.ix[nome]) throw new ErroBanco(typeof x === 'string' ? `index not found with name [${x}]` : `can't find index with key: ${mostra(x)}`); const q = Object.keys(c.ix).length; delete c.ix[nome]; return { valor: { nIndexesWas: q, ok: 1 } }; },
    getIndexes: n => ({ valor: Object.entries(so(n).ix).map(([name, x]) => ({ v: 2, key: x.key, name, ...(x.unique && name !== '_id_' ? { unique: true } : {}), ...(x.expireAfterSeconds != null ? { expireAfterSeconds: x.expireAfterSeconds } : {}), ...(x.partialFilterExpression ? { partialFilterExpression: x.partialFilterExpression } : {}) })) }),
    drop: n => { const t = n in cols; delete cols[n]; return { valor: t }; }, aggregate: (n, pl, ...m) => { const { ds, leit } = agrega(n, m.length && !Array.isArray(pl) ? [pl, ...m] : pl); return { ds, leit }; },
    validate: n => ({ valor: { ns: `mercado.${n}`, nNonCompliantDocuments: so(n).valid ? so(n).docs.filter(d => { try { valida(so(n), d); return false; } catch { return true; } }).length : 0 } }),
  };
  function muda(n, f, u, o = {}, um) {
    if (u === undefined) throw new ErroBanco('Update document requires atomic operators', null, 'MongoInvalidArgumentError'); const c = nova(n), p = plano(c, f, null, um ? 1 : 0); const pos = p.sai.map(x => x[1]); let mod = 0;
    if (!pos.length && o.upsert) { const b = {}; for (const [k, v] of Object.entries(f)) if (!k.startsWith('$') && !(obj(v) && Object.keys(v)[0]?.startsWith('$'))) poe(b, k, () => copia(v)); const d = aplica(b, u, { filtro: f, inserindo: true }); const id = insere(n, d); return { txt: { acknowledged: true, insertedId: id, matchedCount: 0, modifiedCount: 0, upsertedCount: 1 }, leit: leu(n, c, p), esc: [1, custoIx(c)] }; }
    for (const i of pos) { const a = c.docs[i], d = aplica(copia(a), u, { filtro: f, arrayFilters: o.arrayFilters }); if (chave(a) === chave(d)) continue; valida(c, d); unico(n, c, d, i); c.docs[i] = d; mod++; }
    return { txt: { acknowledged: true, insertedId: null, matchedCount: pos.length, modifiedCount: mod, upsertedCount: 0 }, leit: leu(n, c, p), esc: [mod, custoIx(c)] };
  }
  function apaga(n, f, um) { if (f === undefined) throw new ErroBanco('Missing required argument at position 0', null, 'MongoshInvalidInputError'); const c = so(n), p = plano(c, f, null, um ? 1 : 0), fora = new Set(p.sai.map(x => x[1])); const leit = leu(n, c, p); if (c.docs.length) c.docs = c.docs.filter((_, i) => !fora.has(i)); return { txt: { acknowledged: true, deletedCount: fora.size }, leit: { ...leit, apagou: true } }; }
  function busca(n, f = {}, proj, mods, l) {
    const c = so(n); let sort = null, lim = 0, pula = 0, exp = null, conta_ = false, dica = null, array = false;
    for (const m of mods) { const a = m.a[0]; if (m.f === 'sort') sort = Object.keys(a || {}).length ? a : null; else if (m.f === 'limit') lim = a; else if (m.f === 'skip') pula = a; else if (m.f === 'projection') proj = a; else if (m.f === 'explain') exp = a || 'queryPlanner'; else if (m.f === 'count') conta_ = true; else if (m.f === 'hint') dica = typeof a === 'string' ? a : Object.entries(c.ix).find(([, x]) => chave(x.key) === chave(a))?.[0] || '?'; else if (m.f === 'toArray' || m.f === 'pretty' || m.f === 'allowDiskUse' || m.f === 'batchSize' || m.f === 'maxTimeMS' || m.f === 'comment') array = true; else if (m.f === 'project') throw new ErroBanco('no mongosh este método se chama projection|in mongosh this method is called projection', l, 'SyntaxError'); else if (CURSOR.has(m.f)) foraDaqui(m.f, l); else throw new ErroBanco(`db.${n}.find(...).${m.f} is not a function`, l, 'TypeError'); }
    const p = plano(c, f, sort, lim, proj, pula, dica), leit = leu(n, c, p); if (p.nome && c.ix[p.nome]) c.ix[p.nome].usos = (c.ix[p.nome].usos || 0) + 1; if (conta_) return { valor: p.sai.length, leit };
    if (exp) { const ent = p.estagio === 'IXSCAN' ? { stage: 'IXSCAN', keyPattern: c.ix[p.nome].key, indexName: p.nome } : { stage: p.estagio }; let w = p.estagio === 'IXSCAN' && !p.coberta ? { stage: 'FETCH', inputStage: ent } : ent; if (p.ordenou) w = { stage: 'SORT', sortPattern: sort, inputStage: w }; if (proj) w = { stage: p.coberta ? 'PROJECTION_COVERED' : 'PROJECTION_SIMPLE', inputStage: w }; if (lim && !p.ordenou) w = { stage: 'LIMIT', limitAmount: lim, inputStage: w }; return { plano: { winningPlan: w, ...(exp === 'queryPlanner' ? {} : { executionStats: { nReturned: p.sai.length, totalKeysExamined: p.chaves, totalDocsExamined: p.lidos.length } }) }, leit }; }
    return { ds: p.sai.map(x => { if (!proj) return copia(x[0]); const s = x[0].__score, d = s != null ? Object.defineProperty(copia(x[0]), '__score', { value: s }) : x[0]; return projeta(d, proj); }), leit };
  }
  function faz(cmd) {
    if (cmd.meta) { const [m, ...a] = cmd.meta; if (m === 'clock' && /^\+\d+$/.test(a[0] || '')) { agora += a[0] * 1000; vence(); return { passou: +a[0] }; } if (m === 'gera' && sementes) { for (const [n, ds] of Object.entries(sementes(...a))) { const c = nova(n); if (c.docs.length + ds.length > TETO) CABE(); ds.forEach(d => c.docs.push(copia(d))); } return {}; } throw new ErroBanco(`@${m}?`, cmd.l, 'SyntaxError'); }
    const [p, m, ...mods] = cmd.passos;
    if (p.f) { // direto no banco
      if (p.f === 'createCollection') { if (cols[p.a[0]]?.criada || cols[p.a[0]]) throw new ErroBanco(`Collection mercado.${p.a[0]} already exists.`); const c = nova(p.a[0]), o = p.a[1] || {}; if (o.validator) c.valid = { regra: o.validator, acao: o.validationAction || 'error' }; return { valor: { ok: 1 } }; }
      if (p.f === 'runCommand') { const a = p.a[0]; if (a.collMod) { const c = nova(a.collMod); if (a.validator) c.valid = Object.keys(a.validator).length ? { regra: a.validator, acao: a.validationAction || 'error' } : null; else if (a.validationAction && c.valid) c.valid.acao = a.validationAction; return { valor: { ok: 1 } }; } throw new ErroBanco(`no such command: '${Object.keys(a)[0]}'`); }
      if (p.f === 'getCollectionNames') return { valor: Object.keys(cols).sort() }; if (p.f === 'getCollection') { p.n = p.a[0]; } else throw new ErroBanco(`db.${p.f} is not a function`, cmd.l, 'TypeError');
    }
    if (!m) { return { valor: `mercado.${p.n}` }; } if (!m.f) throw new ErroBanco(`${m.n} ?`, cmd.l, 'TypeError');
    if (m.f === 'find') return busca(p.n, m.a[0], m.a[1], mods, cmd.l); if (m.f === 'findOne') { const r = busca(p.n, m.a[0], m.a[1], [{ f: 'limit', a: [1] }], cmd.l); return { valor: r.ds[0] ?? null, leit: r.leit, um: true }; }
    if (m.f === 'explain') { const k = mods[0]; if (k?.f === 'find') return busca(p.n, k.a[0], k.a[1], [...mods.slice(1), { f: 'explain', a: m.a }], cmd.l); if (k?.f === 'aggregate') { const { leit } = agrega(p.n, k.a[0]); return { plano: { executionStats: { nReturned: leit.devolvidos, totalKeysExamined: leit.chaves, totalDocsExamined: leit.docs } }, leit }; } }
    if (!METODOS[m.f] && COLECAO.has(m.f)) foraDaqui(m.f, cmd.l); if (!METODOS[m.f]) throw new ErroBanco(`db.${p.n}.${m.f} is not a function`, cmd.l, 'TypeError'); const extra = mods.filter(x => x.f !== 'toArray'); if (extra.length) { if (m.f === 'aggregate' && extra[0].f === 'explain') { const { leit } = agrega(p.n, m.a[0]); return { plano: { executionStats: { nReturned: leit.devolvidos, totalKeysExamined: leit.chaves, totalDocsExamined: leit.docs } }, leit }; } throw new ErroBanco(`db.${p.n}.${m.f}(...).${extra[0].f} is not a function`, cmd.l, 'TypeError'); } return METODOS[m.f](p.n, ...m.a);
  }
  return {
    cols,
    rodar(src) {
      const sai = []; let leit = null, esc = 0, cs; try { cs = leitor(src).comandos(); } catch (e) { return { sai: [erro(e)], erro: true, leit: null, esc: 0 }; }
      for (const c of cs) { try { const r = faz(c); if (r.passou) { sai.push({ t: 'relogio', s: r.passou }); continue; } if (r.leit) leit = r.leit; if (r.esc) esc += r.esc[0] * r.esc[1]; if (r.ds) sai.push({ t: 'docs', docs: r.ds.map(pura) }); else if (r.plano) sai.push({ t: 'plano', v: pura(r.plano) }); else if (r.txt) sai.push({ t: 'ok', v: pura(r.txt) }); else if ('valor' in r) sai.push(r.um && r.valor ? { t: 'docs', docs: [pura(r.valor)], um: true } : { t: 'valor', v: pura(r.valor ?? null) }); } catch (e) { if (!(e instanceof ErroBanco)) { if (e instanceof RangeError || e instanceof TypeError) { sai.push({ t: 'erro', msg: 'algum valor não é do tipo que este comando espera|one of the values is not the type this command expects', nome: 'TypeError', linha: c.l }); return { sai, erro: true, leit, esc }; } throw e; } e.linha ??= c.l; sai.push(erro(e)); return { sai, erro: true, leit, esc }; } }
      return { sai, erro: false, leit, esc, indices: Object.fromEntries(Object.entries(cols).map(([n, c]) => [n, Object.keys(c.ix)])) };
    },
  };
}
// métodos que o mongosh tem e esta bancada não
const CURSOR = new Set('forEach map next hasNext collation min max itcount size close tryNext readPref readConcern returnKey noCursorTimeout tailable objsLeftInBatch'.split(' ')), COLECAO = new Set('mapReduce watch stats totalSize dataSize storageSize findOneAndDelete findOneAndReplace findAndModify renameCollection hideIndex unhideIndex isCapped latencyStats getPlanCache getShardDistribution initializeOrderedBulkOp initializeUnorderedBulkOp insert update remove save count createSearchIndex getSearchIndexes'.split(' '));
const foraDaqui = (f, l) => { throw new ErroBanco(`${f} existe no MongoDB de verdade, mas não nesta bancada|${f} exists in the real MongoDB, but not on this bench`, l, 'SyntaxError'); };
const erro = e => { if (!(e instanceof ErroBanco)) throw e; return { t: 'erro', msg: e.message, nome: e.nome, linha: e.linha, ...(e.motivos?.length ? { motivos: e.motivos.map(m => ({ ...m, veio: pura(m.veio) })) } : {}), ...(e.inseridos != null ? { inseridos: e.inseridos } : {}) }; };
