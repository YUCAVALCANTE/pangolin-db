// Pangolin.db: o editor de consultas. Um <textarea> comum (teclado, leitor de tela e celular funcionam como em qualquer campo),
// com as cores por baixo e números de linha. A tecla Tab continua saindo do campo; o recuo tem botão próprio e o Enter o mantém.
import { L } from './i18n.js';
import { h, limpar } from './ui.js';

// as quatro línguas do jogo: consulta do MongoDB (js), Redis (kv), Cassandra (cql) e Cypher (cy)
const PAL = { js: 'true false null new', kv: '', cql: 'select from where and insert into values update set delete create table primary key with clustering order by asc desc limit allow filtering in using ttl if not exists int text date timestamp counter uuid count sum drop alter group distinct is null token', cy: 'match where return order by desc asc limit create merge set delete detach with as distinct optional any shortest all none size count collect reduce nodes relationships length and or not in is null on unwind exists remove skip' };
const COM = { js: '\\/\\/.*', kv: '^#.*', cql: '--.*', cy: '\\/\\/.*' };
const feitas = {}; for (const k in PAL) feitas[k] = { re: new RegExp(`(${COM[k]})|("(?:[^"\\\\\\n]|\\\\.)*"|'(?:[^'\\\\\\n]|\\\\.)*')|(___)|(\\b\\d+(?:\\.\\d+)?\\b)|(\\$\\$?[A-Za-z]\\w*|^@\\w+.*)|([A-Za-zÀ-ÿ_][\\wÀ-ÿ]*)(?=(\\s*\\()?)`, 'gm'), pal: new Set(PAL[k].split(' ')) };
export function colorir(cod, ling = 'js') {
  const fr = document.createDocumentFragment(), { re, pal } = feitas[ling] || feitas.js; let u = 0;
  for (const m of cod.matchAll(re)) {
    if (m.index > u) fr.append(cod.slice(u, m.index));
    const ini = m.index === 0 || cod[m.index - 1] === '\n' || /^[A-Z]> $/.test(cod.slice(cod.lastIndexOf('\n', m.index - 1) + 1, m.index)); // no Redis, o comando abre a linha
    const c = m[1] ? 'com' : m[2] ? 'txt' : m[3] ? 'lac' : m[4] ? 'num' : m[5] ? 'op' : pal.has(ling === 'js' ? m[6] : m[6].toLowerCase()) || (ling === 'kv' && ini && m[6].length > 1) ? 'pal' : m[7] ? 'fun' : '';
    fr.append(c ? h('span', { class: `r-${c}` }, m[0]) : m[0]); u = m.index + m[0].length;
  }
  fr.append(cod.slice(u)); return fr;
}
// Trecho de código só para ler
export const trecho = (cod, rotulo, ling) => h('pre', { class: 'trecho', tabindex: '0', role: 'region', 'aria-label': rotulo || L('Trecho de código', 'Code snippet') }, h('code', {}, colorir(cod.replace(/\n$/, ''), ling)));

// os sinais que o celular esconde em outra página do teclado
const SIMB = { js: [['{  }', '{ }'], ['[]', '[ ]'], ['()', '( )'], ["''", "' '"], ['$', '$'], [': ', ':'], [', ', ',']], kv: [[':', ':'], ['*', '*'], [' NX', 'NX'], [' EX ', 'EX']], cql: [['()', '( )'], ["''", "' '"], [' = ', '='], [', ', ','], [';', ';']], cy: [['()', '( )'], ['-[:', '-[:'], [']->', ']->'], ['{  }', '{ }'], ["''", "' '"], ['.', '.']] };

export function criarEditor({ codigo, lingua: ling = 'js', rotulo, aoMudar, extra, comLacuna, aoRodar }) {
  const area = h('textarea', { class: 'ed-area', spellcheck: 'false', autocapitalize: 'off', autocomplete: 'off', autocorrect: 'off', wrap: 'off', 'aria-label': rotulo || L('Consulta', 'Query') });
  const cores = h('pre', { class: 'ed-cores', 'aria-hidden': 'true' }), linhas = h('div', { class: 'ed-linhas', 'aria-hidden': 'true' });
  const pilha = h('div', { class: 'ed-pilha' }, cores, area);
  const sobra = () => { pilha.classList.toggle('tem-mais', area.scrollLeft + area.clientWidth < area.scrollWidth - 4); };
  const pintar = () => {
    limpar(cores).append(colorir(area.value + '\n', ling));
    const n = area.value.split('\n').length;
    linhas.textContent = Array.from({ length: n }, (_, i) => i + 1).join('\n');
    area.rows = Math.max(4, n); sobra();
  };
  const mudou = () => { pintar(); aoMudar?.(area.value); };
  area.value = codigo;
  area.addEventListener('input', mudou);
  area.addEventListener('scroll', () => { cores.scrollLeft = area.scrollLeft; sobra(); });
  new ResizeObserver(sobra).observe(area);
  area.addEventListener('blur', () => { area.scrollLeft = 0; });
  area.addEventListener('keydown', e => {
    if (area.readOnly) return;
    if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); aoRodar?.(); return; }
    if (e.key === 'Enter' && !e.ctrlKey && !e.metaKey && !e.shiftKey) { // mantém o recuo da linha de cima
      const l = area.value.slice(0, area.selectionStart).split('\n').pop(), r = (l.match(/^ */) || [''])[0] + (/[([{]\s*$/.test(l) ? '  ' : '');
      if (r) { e.preventDefault(); area.setRangeText('\n' + r, area.selectionStart, area.selectionEnd, 'end'); mudou(); }
    }
    if (e.key === 'Backspace' && area.selectionStart === area.selectionEnd) { // apaga o recuo de dois em dois
      const i = area.selectionStart, l = area.value.slice(0, i).split('\n').pop();
      if (l.length && /^ +$/.test(l) && l.length % 2 === 0) { e.preventDefault(); area.setRangeText('', i - 2, i, 'end'); mudou(); }
    }
  });
  // vai para a próxima lacuna ___ e deixa selecionada, pronta para digitar por cima
  const lacuna = () => {
    const de = area.value.indexOf('___', area.selectionEnd), i = de >= 0 ? de : area.value.indexOf('___');
    area.focus();
    if (i >= 0) area.setSelectionRange(i, i + 3);
  };
  const barra = h('div', { class: 'ed-simbolos', role: 'group', 'aria-label': L('Atalhos do editor', 'Editor shortcuts') },
    !comLacuna ? null : h('button', { type: 'button', class: 'simb', onclick: lacuna }, L('próxima ', 'next '), h('span', { 'aria-hidden': 'true' }, '___'), h('span', { class: 'visualmente-oculto' }, L('lacuna', 'blank'))),
    (SIMB[ling] || SIMB.js).map(([v, r]) => h('button', { type: 'button', class: 'simb', onclick: () => {
      if (area.readOnly) return;
      area.setRangeText(v, area.selectionStart, area.selectionEnd, 'end'); if (/^(\(\)|\{ {2}\}|\[\]|'')$/.test(v)) area.selectionStart = area.selectionEnd = area.selectionEnd - (v.length === 4 ? 2 : 1); mudou(); area.focus(); } }, r)), extra);
  const el = h('div', { class: 'editor' }, h('div', { class: 'ed-folha' }, linhas, pilha), barra);
  pintar();
  return { el, area, get valor() { return area.value; }, set valor(v) { area.value = v; mudou(); },
    travar() { area.readOnly = true; el.classList.add('travado'); barra.querySelectorAll('button').forEach(b => { b.disabled = true; }); } };
}
