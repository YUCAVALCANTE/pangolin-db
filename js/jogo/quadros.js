// Pangolin.db: os quadros da oficina do mosaico. Código e respostas para ler, e os exercícios próprios do jogo:
//   codigo    escrever a consulta de verdade; roda no aparelho (js/motor) e é conferida também com outros dados
//   montar    montar um documento com peças soltas
//   esteira   prever quantos documentos saem de cada etapa da agregação
//   tracar    tocar os nós do grafo, em ordem ou em grupo
//   marcar    marcar linhas, colunas ou células de uma tabela
//   cacar     marcar no texto as linhas que respondem à pergunta
// Nada depende só de cor: certo tem ✓, errado tem ✕, e a palavra vem junto.
import { tx, L, getLang } from './i18n.js';
import { h, rico, limpar, anunciar, junto } from './ui.js';
import { trecho, colorir, criarEditor } from './editor.js';
import { executar, conferir as confereMotor } from '../motor/rodar.js';
import { mostraSaida, medidor, quadroGrafo, fotoDe, lingua, msgErro } from './resultado.js';
import { mostraKv } from '../motor/kv.js';

let serie = 0;
const oculto = s => h('span', { class: 'visualmente-oculto' }, s);
const la = o => (o && typeof o === 'object' ? o[getLang()] ?? o.pt : o);
export const quadroSaida = (txt, titulo) => h('div', { class: 'quadro q-saida' }, h('p', { class: 'q-tit' }, titulo ? tx(titulo) : L('Resposta', 'Reply')), h('pre', { class: 'saida', tabindex: '0', role: 'region', 'aria-label': L('Resposta', 'Reply') }, tx(txt)));
export const quadroCodigo = c => h('figure', { class: 'quadro q-codigo' }, h('figcaption', {}, h('code', {}, tx(c.arquivo))), trecho(tx(c.codigo), L(`Código: ${tx(c.arquivo)}`, `Code: ${tx(c.arquivo)}`), /cqlsh/.test(tx(c.arquivo)) ? 'cql' : /redis/.test(tx(c.arquivo)) ? 'kv' : /cypher/.test(tx(c.arquivo)) ? 'cy' : 'js'));
const TIT = { doc: 'mongosh', kv: 'redis-cli', col: 'cqlsh', grafo: 'cypher-shell' };
// quando o quadro mostra só o começo de uma coleção grande, diz de quantos documentos ela é
function amostra(c, cod, antes) {
  const [, col, n] = /^db\.(\w+)\.find\(\)\.limit\((\d+)\)$/.exec(cod) || []; if (!col || c.motor !== 'doc') return null;
  const total = executar({ motor: 'doc', antes, codigo: `db.${col}.find()` }).sai.at(-1)?.docs?.length || 0;
  return total > +n ? h('span', {}, L(` (amostra: ${n} de ${total.toLocaleString('pt-BR')})`, ` (sample: ${n} of ${total.toLocaleString('en-GB')})`)) : null;
}
// um resultado de verdade: o motor roda na hora, com os dados da missão
export function quadroRodado(c) {
  const cod = la(c.codigo), antes = la(c.antes) || '', r = executar({ motor: c.motor, antes, codigo: cod });
  const g = c.motor === 'grafo' && !c.semMedidor ? quadroGrafo(r.banco.foto?.() || fotoDe(antes), { acesos: r.leit?.acesos }).el : null, tit = c.titulo ? tx(c.titulo) : TIT[c.motor];
  if (c.so) return h('div', { class: 'rodado so' }, h('p', { class: 'q-tit' }, L('Os dados: ', 'The data: '), h('code', {}, tit), amostra(c, cod, antes)), mostraSaida(r, cod));
  return h('div', { class: 'rodado' }, h('figure', { class: 'quadro q-codigo' }, h('figcaption', {}, h('code', {}, tit)), trecho(cod, L('Consulta', 'Query'), lingua(c.motor))), mostraSaida(r, cod), c.semMedidor ? null : medidor(r.leit, g));
}
export const quadroDesenho = c => quadroGrafo(fotoDe(la(c.antes)), { legenda: c.legenda }).el;

// tabela mais larga que a tela avisa que tem mais coluna ao lado, para ninguém ler um número cortado
const olho = 'ResizeObserver' in window ? new ResizeObserver(l => l.forEach(({ target: t }) => t.classList.toggle('tem-mais', t.scrollWidth > t.clientWidth + 2))) : null;
export const vigiar = el => { olho?.observe(el); return el; };
const varal = itens => h('div', { class: 'quadro q-varal' }, h('p', { class: 'q-tit' }, L('A conferência', 'The checks')), h('ul', { class: 'varal' }, itens.map(([x, ok, extra]) => h('li', { class: ok ? 'passou' : 'nao' }, h('span', { class: 'vr-m', 'aria-hidden': 'true' }, ok ? '✓' : '✕'), h('span', {}, oculto(ok ? L('Certo: ', 'OK: ') : L('Problema: ', 'Problem: ')), rico(x, 'span'), extra ? rico(extra, 'small') : null)))));

// ---------- caçar no texto ----------
export function cacar(ex) {
  const n = ++serie, caixas = {}, arq = tx(ex.arquivo), certo = new Set(ex.alvos);
  const caixa = h('div', { class: 'df df-cacar', role: 'group', 'aria-label': L(`Linhas de ${arq}: marque`, `Lines of ${arq}: mark`) }, ex.linhas.map((o, i) => {
    const l = tx(o), corpo = h('code', {}, /\.txt$/.test(arq) ? l : colorir(l || ' ', 'js'));
    if (!l.trim()) return h('div', { class: 'df-l' }, h('span', { class: 'df-c' }), corpo);
    const id = `dl${n}-${i}`, c = h('input', { type: 'checkbox', id, onchange: () => caixa.querySelectorAll('.certa,.errada').forEach(x => x.classList.remove('certa', 'errada')) }); caixas[i] = c;
    corpo.style.setProperty('--recuo', `${l.search(/\S/) + (/\.txt$/.test(arq) ? 0 : 4)}ch`); // a linha que quebra no celular continua para dentro, não parece comando novo
    return h('div', { class: 'df-l df-m' }, h('span', { class: 'df-c' }, c), h('label', { for: id }, corpo));
  }));
  return {
    el: h('div', { class: 'cacar' }, h('p', { class: 'instrucao' }, ex.alvos.length === 1 ? L('Marque uma linha.', 'Mark one line.') : L(`Marque ${ex.alvos.length} linhas.`, `Mark ${ex.alvos.length} lines.`)), h('figure', { class: 'quadro q-codigo' }, h('figcaption', {}, h('code', {}, arq)), caixa)),
    focar: () => Object.values(caixas)[0],
    conferir() {
      const m = Object.keys(caixas).map(Number).filter(i => caixas[i].checked); if (!m.length) return { vazio: L('Marque pelo menos uma linha.', 'Mark at least one line.') };
      const sobra = m.filter(i => !certo.has(i)), falta = ex.alvos.filter(i => !caixas[i].checked);
      m.forEach(i => caixas[i].closest('.df-l').classList.add(certo.has(i) ? 'certa' : 'errada'));
      if (!sobra.length && !falta.length) return { ok: true, detalhe: 'linhas' };
      return { ok: false, quase: sobra.length + falta.length === 1, porque: sobra.length ? ex.porques?.[sobra[0]] : null, detalhe: `sobra ${sobra.length} falta ${falta.length}`, msg: contaErro(sobra.length, falta.length) };
    },
    travar() { Object.values(caixas).forEach(c => { c.disabled = true; }); },
  };
}
const contaErro = (s, f) => [s ? L(`${s === 1 ? 'Uma marcada não é' : `${s} marcadas não são`} o que se procura (com ✕).`, `${s === 1 ? 'One marked isn\'t' : `${s} marked aren't`} what you're after (with ✕).`) : '', f ? L(`Falta marcar ${f}.`, `${f} still to mark.`) : ''].join(' ').trim();

// ---------- marcar na tabela ----------
export function marcar(ex) {
  const sel = new Map(), certo = new Set(ex.alvos.map(String)), cols = ex.colunas.map(c => tx(c)); let travado = false;
  const botao = (x, chave, rotulo) => { const k = String(chave), b = h('button', { type: 'button', class: 'mk', 'data-k': k, 'aria-pressed': 'false', 'aria-label': rotulo, onclick: () => { if (travado) return; el.querySelectorAll('.certa,.errada').forEach(z => z.classList.remove('certa', 'errada')); if (sel.has(k)) sel.delete(k); else sel.set(k, b); b.setAttribute('aria-pressed', String(sel.has(k))); if (ex.modo === 'linha') b.closest('tr')?.classList.toggle('mk-linha', sel.has(k)); } }, h('span', { class: 'mk-c', 'aria-hidden': 'true' }), x); return b; };
  const n = ex.alvos.length, q = { linha: [L('uma linha', 'one row'), L(`${n} linhas`, `${n} rows`)], coluna: [L('uma coluna', 'one column'), L(`${n} colunas`, `${n} columns`)], celula: [L('uma célula', 'one cell'), L(`${n} células`, `${n} cells`)] }[ex.modo][n === 1 ? 0 : 1];
  const el = h('div', { class: 'marcar' }, h('p', { class: 'instrucao' }, L(`Marque ${q}.`, `Mark ${q}.`)), vigiar(h('div', { class: 'tab-rolagem', tabindex: '0', role: 'region', 'aria-label': tx(ex.nome) }, h('table', { class: 'tab-papel tab-r' }, h('caption', {}, h('code', {}, tx(ex.nome)), h('span', { class: 'tab-mais', 'aria-hidden': 'true' }, L('Há mais colunas: role para o lado ›', 'More columns: scroll sideways ›'))),
    h('thead', {}, h('tr', {}, cols.map((c, j) => h('th', { scope: 'col' }, ex.modo === 'coluna' ? botao(c, j, c) : c)))),
    h('tbody', {}, ex.linhas.map((l, i) => h('tr', {}, l.map((v, j) => { const x = tx(v); return h('td', {}, ex.modo === 'celula' && j > 0 ? botao(x, `${i}-${j}`, `${tx(l[0])}, ${cols[j]}: ${x}`) : ex.modo === 'linha' && j === 0 ? botao(x, i, l.map(z => tx(z)).join(', ')) : x); }))))))));
  return { el, focar: () => el.querySelector('.mk'),
    conferir() {
      if (!sel.size) return { vazio: L('Marque alguma coisa na tabela antes de verificar.', 'Mark something in the table before checking.') };
      const sobra = [...sel.keys()].filter(k => !certo.has(k)), falta = [...certo].filter(k => !sel.has(k)); sel.forEach((b, k) => b.classList.add(certo.has(k) ? 'certa' : 'errada'));
      if (!sobra.length && !falta.length) return { ok: true, detalhe: 'tabela' };
      return { ok: false, quase: sobra.length + falta.length === 1, porque: sobra.length ? ex.porques?.[sobra[0]] : null, detalhe: `sobra ${sobra.length} falta ${falta.length}`, msg: contaErro(sobra.length, falta.length) };
    }, travar() { travado = true; el.querySelectorAll('.mk').forEach(b => { b.disabled = true; }); } };
}

// ---------- montar o documento ----------
export function montar(ex) {
  // as peças ficam espalhadas numa ordem fixa, misturando as que servem e as que sobram
  const n = ex.pecas.length, ordem = ex.pecas.map((_, i) => i).sort((a, b) => ((a * 7 + 3) % n) - ((b * 7 + 3) % n) || a - b), dentro = []; let travado = false;
  const doc = h('pre', { class: 'saida', tabindex: '0', role: 'region', 'aria-label': L('O documento que você está montando', 'The document you\'re building') }), vez = h('p', { class: 'small', role: 'status' });
  const linha = p => { const v = tx(p.v), l = `  ${tx(p.c)}: ${v}`; return l.length > 30 && /^\{ [^{}[\]]+ \}$/.test(v) ? `  ${tx(p.c)}: {\n${v.slice(2, -2).split(', ').map(x => `    ${x}`).join(',\n')}\n  }` : l; }; // um objeto comprido abre em linhas
  const pinta = () => { limpar(doc).append(h('code', {}, colorir(dentro.length ? `{\n${dentro.map(i => linha(ex.pecas[i])).join(',\n')}\n}` : '{\n}', 'js'))); vez.textContent = L(`${dentro.length} ${dentro.length === 1 ? 'peça' : 'peças'} na bandeja.`, `${dentro.length} ${dentro.length === 1 ? 'piece' : 'pieces'} on the tray.`); };
  const botoes = ordem.map(i => { const p = ex.pecas[i], b = h('button', { type: 'button', class: `peca pc${i % 5}`, 'aria-pressed': 'false', onclick: () => { if (travado) return; const k = dentro.indexOf(i); if (k >= 0) dentro.splice(k, 1); else dentro.push(i); b.setAttribute('aria-pressed', String(k < 0)); botoes.forEach(x => x.classList.remove('errada', 'certa')); pinta(); } }, h('span', { class: 'mk-c', 'aria-hidden': 'true' }), h('code', {}, tx(p.c)), h('small', {}, tx(p.v))); b.dataset.i = i; return b; });
  pinta();
  return { el: h('div', { class: 'montar' }, h('p', { class: 'instrucao' }, L('Toque numa peça para pôr na bandeja, e de novo para tirar.', 'Tap a piece to put it on the tray, and again to take it off.')), h('div', { class: 'mt-dois' }, h('div', { class: 'pecas', role: 'group', 'aria-label': L('Peças soltas', 'Loose pieces') }, botoes), h('div', { class: 'quadro q-bandeja' }, h('p', { class: 'q-tit' }, tx(ex.titulo)), doc, vez))),
    focar: () => botoes[0],
    conferir() {
      if (!dentro.length) return { vazio: L('A bandeja está vazia. Ponha pelo menos uma peça.', 'The tray is empty. Put in at least one piece.') };
      const sobra = dentro.filter(i => !ex.pecas[i].certa), falta = ex.pecas.filter((p, i) => p.certa && !dentro.includes(i)).length;
      botoes.forEach(b => { const i = +b.dataset.i; if (dentro.includes(i)) b.classList.add(ex.pecas[i].certa ? 'certa' : 'errada'); });
      if (!sobra.length && !falta) return { ok: true, detalhe: 'peças' };
      return { ok: false, quase: sobra.length + falta === 1, porque: sobra.length ? ex.pecas[sobra[0]].porque : null, detalhe: `sobra ${sobra.length} falta ${falta}`, msg: [sobra.length ? L(`${sobra.length === 1 ? 'Uma peça sobra' : `${sobra.length} peças sobram`} (com ✕).`, `${sobra.length === 1 ? 'One piece doesn\'t belong' : `${sobra.length} pieces don't belong`} (with ✕).`) : '', falta ? L(`Falta${falta > 1 ? 'm' : ''} ${falta} ${falta === 1 ? 'peça' : 'peças'}.`, `${falta} ${falta === 1 ? 'piece is' : 'pieces are'} missing.`) : ''].join(' ').trim() };
    }, travar() { travado = true; botoes.forEach(b => { b.disabled = true; }); } };
}

// ---------- a esteira ----------
export function esteira(ex) {
  const campos = [], ets = ex.etapas.map(la), col = la(ex.col), corre = k => executar({ motor: 'doc', antes: la(ex.antes) || '', codigo: `db.${col}.aggregate([${ets.slice(0, k).join(', ')}])` });
  const el = h('ol', { class: 'passos' }, ex.n.map((certo, i) => {
    const onde = h('div', { class: 'ps-tab' }), id = `ps${++serie}`, pede = ex.pede[i], inp = pede ? h('input', { id, type: 'text', inputmode: 'numeric', autocomplete: 'off', class: 'ps-num' }) : null, marca = h('span', { class: 'ps-marca', 'aria-hidden': 'true' });
    if (pede) campos.push({ i, inp, onde, marca, certo });
    return h('li', { class: 'ps' }, h('div', { class: 'ps-cod' }, h('pre', {}, h('code', {}, colorir(i ? junto(ets[i - 1]) : `db.${col}.aggregate([ … ])`, 'js'))), pede ? h('p', { class: 'ps-q' }, h('label', { for: id }, L('Quantos documentos saem daqui?', 'How many documents come out?')), inp, marca) : h('p', { class: 'ps-q' }, h('b', {}, L(`${certo} documentos entram na esteira`, `${certo} documents go onto the belt`)))), onde);
  }));
  const abre = c => { if (!c.onde.firstChild) c.onde.append(...mostraSaida(corre(c.i))); };
  return { el: h('div', {}, h('p', { class: 'instrucao' }, L('Preveja quantos saem de cada etapa. Os documentos aparecem quando o número bate.', 'Predict how many come out of each stage. The documents show up when the number matches.')), el), focar: () => campos[0].inp,
    conferir() {
      const v = campos.map(c => parseInt(c.inp.value.trim(), 10)); if (v.some(x => !Number.isFinite(x))) return { vazio: L('Escreva um número em cada etapa.', 'Type a number for each stage.') };
      const er = campos.filter((c, k) => { const ok = v[k] === c.certo; c.marca.textContent = ok ? '✓' : '✕'; c.inp.setAttribute('aria-invalid', String(!ok)); if (ok) abre(c); return !ok; });
      if (!er.length) return { ok: true, detalhe: 'etapas' };
      return { ok: false, quase: er.length === 1, porque: ex.porques?.[er[0].i], msg: L(`${er.length === 1 ? 'Uma etapa não bate' : `${er.length} etapas não batem`} (com ✕). A primeira é a ${er[0].i}ª.`, `${er.length === 1 ? 'One stage is off' : `${er.length} stages are off`} (with ✕). The first is stage ${er[0].i}.`), detalhe: `etapas ${er.length}` };
    }, travar() { campos.forEach(c => { c.inp.disabled = true; abre(c); }); } };
}

// ---------- traçar no grafo ----------
export function tracar(ex) {
  const alvos = ex.alvos.map(la), sel = []; let travado = false; const rota = ex.modo === 'rota', F = fotoDe(la(ex.antes)), fita = h('p', { class: 'tr-fita', role: 'status' });
  const G = quadroGrafo(F, { tocar: n => { if (travado) return; const nome = G.nomeNo(n), k = sel.indexOf(nome); if (k >= 0) { if (rota) sel.length = k; else sel.splice(k, 1); } else sel.push(nome); pinta(); } });
  const pinta = ver => { for (const n of F.nos) { const g = G.botoes.get(n.id), nome = G.nomeNo(n), k = sel.indexOf(nome); g.classList.toggle('sel', k >= 0); g.classList.toggle('errada', !!ver && k >= 0 && (rota ? alvos[k] !== nome : !alvos.includes(nome))); g.setAttribute('aria-pressed', String(k >= 0)); }
    fita.replaceChildren(sel.length ? L(rota ? 'Seu caminho: ' : 'Marcados: ', rota ? 'Your path: ' : 'Marked: ') : L('Nada marcado ainda.', 'Nothing marked yet.'), sel.length ? h('b', {}, sel.join(rota ? ' → ' : ', ')) : ''); };
  pinta();
  return { el: h('div', { class: 'tracar' }, h('p', { class: 'instrucao' }, rota ? L('Toque nos lugares, um depois do outro. Tocar num já marcado volta até ele.', 'Tap the places one after the other. Tapping a marked one goes back to it.') : L('Toque nos nós. De novo, para desmarcar.', 'Tap the nodes. Tap again to unmark.')), G.el, fita), focar: () => G.el.querySelector('[role=button]'),
    recomecar: h('button', { type: 'button', class: 'btn vazado', onclick: () => { if (travado) return; sel.length = 0; pinta(); } }, L('Limpar', 'Clear')),
    conferir() {
      if (!sel.length) return { vazio: L('Toque em pelo menos um nó.', 'Tap at least one node.') };
      const ok = rota ? sel.length === alvos.length && sel.every((x, i) => x === alvos[i]) : sel.length === alvos.length && sel.every(x => alvos.includes(x)); if (ok) return { ok: true, detalhe: 'grafo' };
      pinta(true); const ruim = sel.find((x, i) => (rota ? x !== alvos[i] : !alvos.includes(x))), pq = ruim && ex.porques?.find(p => la(p.n) === ruim);
      return { ok: false, quase: !ruim && sel.length === alvos.length - 1, porque: pq?.t, msg: ruim ? L(`${ruim} não entra aqui${rota ? ' nesta posição' : ''} (com ✕).`, `${ruim} doesn't belong ${rota ? 'in this position' : 'here'} (with ✕).`) : L('Até aqui está certo, mas ainda falta.', 'Right so far, but something is missing.'), detalhe: `marcados ${sel.length}` };
    }, travar() { travado = true; G.botoes.forEach(g => { g.setAttribute('tabindex', '-1'); g.setAttribute('aria-disabled', 'true'); }); } };
}

// ---------- o banco ao vivo ----------
// o corredor comum: editor + Rodar + resposta + medidor. O exercício acrescenta a conferência; a oficina, os dados à escolha
const rascunhos = new Map(); // o que foi escrito e ainda não valeu continua lá se a pessoa sair e voltar
export function corredor({ motor, codigo, arquivo, antes = '', comLacuna, aoRodar, guardar }) {
  let ult = null; const painel = h('div', { class: 'cd-painel' }), estado = h('p', { class: 'cd-estado', role: 'status' }), atual = { motor, antes };
  const ed = criarEditor({ codigo: rascunhos.get(guardar) ?? codigo, lingua: lingua(motor), comLacuna, rotulo: L(`Editor: ${arquivo}`, `Editor: ${arquivo}`), aoMudar: v => { if (guardar) { if (v === codigo) rascunhos.delete(guardar); else rascunhos.set(guardar, v); guardaRascunhos(); } if (ult) { painel.classList.add('velha'); ult = null; } }, aoRodar: () => executa() });
  const bRodar = h('button', { type: 'button', class: 'btn azul cd-rodar', onclick: () => executa() }, L('Rodar', 'Run')), espera = a => { limpar(estado).append(a); };
  function executa() {
    const sem = ed.valor.replace(/^\s*(\/\/|--|#).*$/gm, '').trim(), falta = !sem ? L('Ainda não há nada para rodar. Escreva uma consulta no editor.', 'There\'s nothing to run yet. Write a query in the editor.') : /___/.test(sem) ? L('Ainda há uma lacuna. Troque cada `___` pelo que falta.', 'There is still a blank. Replace each `___` with what is missing.') : '';
    if (falta) { ult = { falta: falta.replace(/`/g, '') }; limpar(painel); espera(rico(falta, 'span')); anunciar(ult.falta); return ult; }
    espera(''); painel.classList.remove('velha'); let r; const texto = ed.valor;
    try { r = executar({ motor: atual.motor, antes: atual.antes, codigo: texto }); } catch (e) { r = { sai: [{ t: 'erro', msg: String(e.message || e) }], erro: true, leit: null }; }
    ult = r; const g = atual.motor === 'grafo' && r.banco?.foto ? quadroGrafo(r.banco.foto(), { acesos: r.leit?.acesos }).el : null, varTx = aoRodar?.(r, texto);
    limpar(painel).append(varTx, mostraSaida(r, texto), medidor(r.leit, g) || g); return r;
  }
  return { esquecer: () => { rascunhos.delete(guardar); guardaRascunhos(); }, ed, painel, estado, bRodar, executa, ult: () => ult, atual, limpar: () => { ult = null; limpar(painel); espera(''); } };
}
// o rascunho sobrevive a recarregar a página, só nesta aba e neste aparelho
const CHAVE = 'pangolin-db:rascunhos';
export const esquecerRascunhos = de => { for (const k of [...rascunhos.keys()]) if (k.includes(`|${de}`)) rascunhos.delete(k); guardaRascunhos(); };
try { for (const [k, v] of Object.entries(JSON.parse(sessionStorage.getItem(CHAVE) || '{}'))) rascunhos.set(k, v); } catch { /* sem sessão guardada */ }
const guardaRascunhos = () => { try { sessionStorage.setItem(CHAVE, JSON.stringify(Object.fromEntries([...rascunhos].slice(-12)))); } catch { /* navegador sem espaço */ } };
const OLHA = { lidas: [' documentos ou linhas lidos', ' documents or rows read'], parts: [' partições lidas', ' partitions read'], placas: [' servidores lidos', ' servers read'], escritas: [' gravações', ' writes'], indices: [' índices', ' indexes'] };
const kvTxt = r => (r ? mostraKv(r).replace(/\n\s*/g, ' ') : L('nada', 'nothing'));
function explicaFalta(f, outros) {
  if (!f) return ''; const com = outros ? L('Com outros dados: ', 'With other data: ') : '', c = x => `${com}${x}`.replace(/^./, y => y.toUpperCase());
  if (f.passou) return c(L('era para o banco recusar, e ele aceitou.', 'the database should have refused, and it accepted.'));
  if (f.erro) return c(L(`o banco parou: ${msgErro(f.erro.msg).split('\n')[0]}`, `the database stopped: ${msgErro(f.erro.msg).split('\n')[0]}`));
  if (f.kv) return c(L(`\`${f.kv.cmd}\` devia responder \`${kvTxt(f.kv.quer)}\` e respondeu \`${kvTxt(f.kv.veio)}\`.`, `\`${f.kv.cmd}\` should answer \`${kvTxt(f.kv.quer)}\` and answered \`${kvTxt(f.kv.veio)}\`.`));
  if (f.olha === 'prazo') return c(f.v == null ? L('nenhum índice com prazo foi criado.', 'no index with a deadline was created.') : L(`o índice apaga depois de ${f.v} segundos, e o pedido é ${f.x}.`, `the index deletes after ${f.v} seconds, and ${f.x} is what was asked.`));
  if (f.olha === 'ordenou') return c(L('o banco ainda juntou tudo na memória para ordenar.', 'the database still gathered everything in memory to sort it.'));
  if (f.olha === 'sobra') return c(L(`leu ${f.v} ${f.v === 1 ? 'documento que não devolveu' : 'documentos que não devolveu'}.`, `it read ${f.v} ${f.v === 1 ? 'document it didn\'t return' : 'documents it didn\'t return'}.`));
  if (f.olha && f.v !== undefined) return f.olha === 'usa' ? c(L(`usou ${f.v === 'COLLSCAN' ? 'a coleção inteira, sem índice' : `o índice \`${f.v}\``}.`, `it used ${f.v === 'COLLSCAN' ? 'the whole collection, with no index' : `index \`${f.v}\``}.`)) : f.v == null ? c(L('a última linha precisa ser a consulta pedida.', 'the last line has to be the query asked for.')) : c(L(`foram ${f.v}${OLHA[f.olha]?.[0] || ''}; ${f.op === '>=' ? 'o mínimo é' : f.op === '==' ? 'o certo é' : 'o máximo é'} ${f.x}.`, `${f.v}${OLHA[f.olha]?.[1] || ''}; ${f.op === '>=' ? 'the minimum is' : f.op === '==' ? 'it should be' : 'the maximum is'} ${f.x}.`));
  if (f.ordem) return c(L('os resultados são os certos, mas em outra ordem.', 'the results are right, but in another order.'));
  if (f.a == null) return c(L('falta mostrar o resultado pedido.', 'the requested result isn\'t shown.'));
  if (f.b != null && f.a !== f.b) return c(L(`vieram ${f.a}, e eram ${f.b}.`, `you got ${f.a}, and it should be ${f.b}.`));
  return c(L('a quantidade bate, mas o conteúdo não.', 'the count matches, but the content doesn\'t.'));
}
export function codigo(ex) {
  const casos = ex.casos.map(c => ({ ...c, nome: undefined, porque: undefined, antes: c.antes ? la(c.antes) : undefined, sonda: c.sonda ? la(c.sonda) : undefined, x: la(c.x) })).map(c => JSON.parse(JSON.stringify(c))); let res = null;
  const P = { motor: ex.motor, antes: la(ex.antes) || '', solucao: la(ex.solucao), casos };
  const K = corredor({ motor: ex.motor, codigo: la(ex.inicial), arquivo: tx(ex.arquivo), guardar: `${getLang()}|${ex.chave ?? ex.enunciado?.pt ?? ''}`, antes: P.antes, comLacuna: la(ex.inicial).includes('___'),
    aoRodar: (r, texto) => { res = confereMotor(P, texto); anunciar(L(`${res.filter(c => c.ok).length} de ${res.length} certos`, `${res.filter(c => c.ok).length} of ${res.length} right`)); if (r.erro && ex.motor !== 'kv' && !ex.casos.some(c => c.olha === 'erro')) return null; return varal(res.map((c, i) => [ex.casos[i].nome, c.ok, c.ok ? '' : explicaFalta(c.falta, !!ex.casos[i].antes)])); } });
  return {
    el: h('div', { class: 'cd' }, h('div', { class: 'quadro q-editor' }, h('p', { class: 'q-tit' }, h('code', {}, tx(ex.arquivo)), h('small', {}, L('você escreve aqui', 'you write here'))), K.ed.el, h('div', { class: 'cd-pe' }, K.bRodar, K.estado)), K.painel),
    focar: () => K.ed.area, valores: () => K.ed.valor,
    escrever(v) { if (K.ed.area.readOnly) return; K.ed.valor = v; K.limpar(); },
    recomecar: h('button', { type: 'button', class: 'btn vazado', onclick: () => { if (!K.ed.area.readOnly) { K.ed.valor = la(ex.inicial); K.limpar(); } } }, L('Recomeçar', 'Start over')),
    conferir() {
      const r = K.ult() && !K.ult().falta ? K.ult() : K.executa(); if (r.falta) return { vazio: r.falta };
      const i = res.findIndex(c => !c.ok), er = res.filter(c => !c.ok).length; if (i < 0) return { ok: true, detalhe: ex.motor };
      const parou = r.erro && ex.motor !== 'kv' && !ex.casos.some(c => c.olha === 'erro');
      return { ok: false, quase: er === 1 && res.length > 2, porque: parou ? null : ex.casos[i].porque, msg: parou ? L('O banco parou com erro. A explicação está logo acima.', 'The database stopped with an error. The explanation is just above.') : L(`${er} de ${res.length} conferências com ✕. Veja a lista logo acima.`, `${er} of ${res.length} checks with ✕. See the list just above.`), detalhe: `casos ${er}` };
    },
    travar() { K.esquecer(); K.ed.travar(); K.bRodar.disabled = true; },
  };
}
