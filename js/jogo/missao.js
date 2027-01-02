// Pangolin.db: uma missão inteira em tela focada.
// Abertura (o caso e a ideia) → etapas → situação nova (transferência) → decisão para o caderno → resultado e próxima missão.
import { quadroCodigo } from './quadros.js';
import { t, tx, L, nomeMundo } from './i18n.js';
import { h, rico, ricoBlocos, fala, anunciar, limpar, cena } from './ui.js';
import * as E from './estado.js';
import { abrirFoco } from './foco.js';
import { montarExercicio, contexto } from './exercicios.js';
import { guia } from './mascote.js';
import { som, vozDoBicho } from './sons.js';
import { ev } from './metricas.js';
import { dominio, liberada } from './progresso.js';
import { idsGanhas, novasDesde, avisoNovas } from './conquistas.js';

const XP_ETAPA = 10, XP_TRANSF = 20, XP_MISSAO = 25;
// quem erra duas vezes não ouve a mesma frase
const FALAS_NAO = [
  () => L('Esta pedra ainda não encaixou. Leia o motivo e tente de novo.', 'This stone doesn\'t fit yet. Read the reason and try again.'),
  () => L('Já coloquei pedra de cabeça para baixo e inaugurei assim mesmo. Você ainda pode trocar.', 'I once laid a stone upside down and opened the floor anyway. You can still swap yours.'),
  () => L('Sem pressa: o cimento daqui só seca quando a gente acerta.', 'No rush: our cement only dries when we get it right.'),
  () => L('Errar aqui custa uma pedrinha. No mercado, custa a feira toda.', 'A mistake here costs one pebble. At the market, it costs the whole fair.')];
let erros = 0;
// da metade em diante, o companheiro abre cada missão com uma frase só dela
const FALA_MISSAO = {
  m09a: () => L('Copiei o mosaico três vezes. Uma das cópias ainda está secando.', 'I copied the mosaic three times. One of the copies is still drying.'),
  m09b: () => L('Dois votos contra um. Foi assim que o almoço virou sopa.', 'Two votes to one. That\'s how lunch became soup.'),
  m09c: () => L('A ponte caiu, e eu não sei nadar. Ainda bem que sei juntar listas.', 'The bridge is down and I can\'t swim. Good thing I can merge lists.'),
  m10a: () => L('Carregar tudo num burro só: o burro já tem opinião sobre isso.', 'Loading it all on one donkey: the donkey has views on that.'),
  m10b: () => L('Placa torta não cai na hora. Espera o dia do festival.', 'A crooked slab doesn\'t fall right away. It waits for festival day.'),
  m10c: () => L('Mudei a casa inteira de lugar uma vez. Esqueci a porta.', 'I once moved a whole house. I forgot the door.'),
  m11a: () => L('Tenho uma cópia guardada! Dentro do mesmo baú que pegou fogo.', 'I have a backup! Inside the same chest that caught fire.'),
  m11b: () => L('Trocar o piso com gente em cima: levante um pé de cada vez.', 'Changing the floor with people on it: lift one foot at a time.'),
  m11c: () => L('Dei a chave do depósito a todo mundo. Foi mais prático, até terça.', 'I gave everyone the warehouse key. Very handy, until Tuesday.'),
  m12a: () => L('O prefeito quer o mais moderno. Eu quero saber onde fica a água.', 'The mayor wants the most modern one. I want to know where the water is.'),
  m12b: () => L('Anote o porquê. Eu do ano que vem não lembro nem do almoço de hoje.', 'Write down why. Next year\'s me won\'t even remember today\'s lunch.'),
  m12c: () => L('Pergunta nova chega sempre na hora de fechar a banca.', 'A new question always arrives at closing time.') };
const FALAS_OK = [
  () => L('Isso. E você sabe dizer por quê, que é a parte que conta.', 'That\'s it. And you can say why, which is the part that counts.'),
  () => L('Boa! Encaixou, e ainda ficou barato de ler.', 'Nice! It fits, and it stays cheap to read.'),
  () => L('Vale para outras praças, não só para esta.', 'It holds for other plazas, not just this one.'),
];

// Nas perguntas de resposta pronta, chutar até acertar não dá a marca máxima. Onde se monta, roda ou escreve, tentar faz parte e não conta.
const RESPOSTA = ['escolha', 'multipla', 'classificar', 'ordenar', 'numero'];

export function telaMissao(C, raiz, id) {
  const mi = C.missoes[id];
  if (!mi || !liberada(C, id)) { location.replace('#/'); return; }
  const mundo = C.mundos[mi.mundo - 1], nn = String(mundo.numero).padStart(2, '0');
  const reg = E.missao(id);
  const passos = ['abertura', ...mi.etapas.map((_, i) => i), 'transf', 'regra'], total = passos.length;
  let passo = Math.min(reg.passo || 0, total - 1), xpGanho = 0;
  const retomou = passo > 0, ganhasAntes = idsGanhas(C, E.estado());
  const F = abrirFoco(raiz, { fechar: `#/mundo/${mundo.numero}` });
  const G = guia(limpar, rico), dizer = G.dizer, reagir = G.reagir;
  const palavras = mi.termos?.length ? h('details', { class: 'palavras' }, h('summary', {}, t('termos')), h('dl', {}, mi.termos.map(x => h('div', {}, rico(x.t, 'dt'), h('dd', {}, rico(x.d, 'span')))))) : null;
  F.lado.append(G.el, palavras || '');
  const largo = () => matchMedia('(min-width: 1021px)').matches;
  ev('licao_inicio', { licao: id });

  const kicker = extra => h('p', { class: 'kicker' }, `${t('mundo', { n: nn })} · ${nomeMundo(mundo.numero)} · ${extra || tx(mi.titulo)}${mi.desafio ? ` · ${t('desafioAto')}` : ''}`);
  const botao = (rot, cls, fn) => h('button', { type: 'button', class: `btn ${cls}`, onclick: fn }, rot);
  const focarTitulo = () => { F.corpo.querySelector('h1')?.focus({ preventScroll: true }); scrollTo({ top: 0 }); };
  const mostrar = el => el.scrollIntoView({ block: 'nearest', behavior: document.documentElement.classList.contains('sem-movimento') ? 'auto' : 'smooth' });

  function ir(n) {
    passo = n; E.salvarPasso(id, Math.min(passo, total - 1));
    F.progresso(passo / total, { atual: passo + 1, total }); som.pagina();
    const p = passos[passo];
    F.pedirConfirmacao(p !== 'abertura');
    if (palavras) palavras.open = p === 'abertura' || largo();
    if (p === 'abertura') abertura(); else if (p === 'transf') exercicio(mi.transf, true); else if (p === 'regra') regra(); else exercicio(mi.etapas[p], false, p);
  }

  function abertura() {
    reagir('explica');
    limpar(F.corpo).append(h('div', { class: 'cena-topo' }, cena(mundo.numero, 'pronto')), kicker(L(`missão ${mundo.missoes.indexOf(id) + 1}`, `mission ${mundo.missoes.indexOf(id) + 1}`)), h('h1', { tabindex: '-1' }, tx(mi.titulo)),
      fala(mi.quem, rico(mi.abertura)), mi.aparte ? fala(mi.aparte.quem, rico(mi.aparte.texto)) : null,
      h('section', { class: 'ideia' }, h('h2', {}, t('ideia')), ricoBlocos(mi.ideia)));
    dizer(retomou ? t('retomando') : L('Leia o caso com calma. Quando quiser, comece.', 'Read the case at your own pace. Start when you like.'));
    limpar(F.botoes).append(botao(t('comecarMissao'), 'tinta', () => ir(1)));
    focarTitulo();
  }

  function exercicio(ex, transf, indice) {
    const x = montarExercicio(ex), lab = ['bancada', 'codigo'].includes(ex.tipo);
    const retorno = h('div', { class: 'retorno', hidden: true });
    let chutes = 0, pista = 0, demo = false, resolvido = false, certeza = null;
    const n = ex.pistas.length;
    const certezaEl = lab ? null : h('fieldset', { class: 'certeza', hidden: true }, h('legend', {}, t('certeza')),
      [1, 2, 3].map(k => { const i = `cz-${k}`; return h('label', { for: i, class: 'cz' }, h('input', { type: 'radio', name: 'certeza', id: i, value: String(k), class: 'visualmente-oculto', onchange: () => { certeza = k; } }), h('span', {}, t(`certeza${k}`))); }));
    limpar(F.corpo).append(kicker(transf ? t('casoNovo') : null), rico(ex.enunciado, 'h1', { tabindex: '-1' }), transf ? h('p', { class: 'sub' }, t('casoNovoTx')) : null,
      ex.apoio ? rico(ex.apoio, 'p', { class: 'apoio' }) : null, (ex.contexto || []).map(contexto), x.el,
      certezaEl, retorno);
    // a pergunta de certeza só aparece depois que a pessoa mexe na resposta (uma coisa de cada vez)
    if (certezaEl) ['change', 'input', 'click'].forEach(e => x.el.addEventListener(e, () => { if (!resolvido) certezaEl.hidden = false; }));
    reagir(null);
    dizer(!transf && Number(indice) === 0 && FALA_MISSAO[id] ? FALA_MISSAO[id]() : transf ? L('Situação nova, mesma ideia. Você consegue.', 'New situation, same idea. You can do it.') : ({
      codigo: L('Rode quantas vezes quiser. Olhe a resposta e quantas pedras ela virou.', 'Run it as many times as you like. Look at the answer and at how many stones it turned over.'), bancada: L('Preveja, rode e compare. A praça aguenta.', 'Predict, run and compare. The plaza can take it.'),
      esteira: L('Uma etapa por vez. Quantas pedras entram e quantas saem?', 'One step at a time. How many stones go in and how many come out?'), montar: L('Quem vai procurar isto, e como?', 'Who is going to look for this, and how?'), tracar: L('Siga as linhas com o dedo.', 'Follow the lines with your finger.'), marcar: L('Olhe tudo antes de tocar.', 'Look at all of it before you touch.'), numero: L('Pode fazer a conta no papel. Eu espero.', 'Feel free to do the sum on paper. I\'ll wait.') })[ex.tipo] || L('Sem pressa. Dá para tentar de novo.', 'No rush. You can try again.'));

    // o raciocínio pronto; onde se escreve código, com a solução inteira, para ninguém ficar preso
    const pronto = () => [ricoBlocos(ex.explica), ex.tipo === 'codigo' ? [quadroCodigo({ arquivo: ex.arquivo, codigo: ex.solucao }), h('p', {}, L('É a solução inteira. Leia linha por linha, leve para o editor e rode.', 'This is the whole solution. Read it line by line, take it to the editor and run it.'))] : null];
    const copiar = () => (ex.tipo === 'codigo' ? h('p', {}, botao(L('Copiar para o editor', 'Copy to the editor'), 'tinta mini', () => { x.escrever(tx(ex.solucao)); anunciar(L('A solução está no editor.', 'The solution is in the editor.')); x.focar().focus(); })) : null);
    const rotDica = () => (pista < n ? `${t('pedirDica')} ${pista + 1}/${n + 1}` : t('exemplo'));
    const dica = k => h('div', { class: 'retorno-dica' }, h('b', {}, L(`Dica ${k + 1}: `, `Hint ${k + 1}: `)), rico(ex.pistas[k], 'span'));
    const caixaDicas = h('div', { class: 'dicas', role: 'status' }); retorno.before(caixaDicas);
    const bDica = botao(rotDica(), 'vazado', () => {
      if (pista < n) { caixaDicas.append(dica(pista)); pista++; bDica.textContent = rotDica(); }
      else { demo = true; const q = h('div', { class: 'raciocinio', tabindex: '-1' }, h('p', { class: 'rac-tit' }, t('exemplo')), pronto(), copiar()); caixaDicas.append(q); q.focus({ preventScroll: true }); bDica.disabled = true; } // o foco vai para o raciocínio: o botão acabou
      mostrar(caixaDicas.lastElementChild);
    });
    const bVer = botao(t('verificar'), 'tinta', conferir);
    limpar(F.botoes).append(bDica, x.recomecar || null, bVer);
    focarTitulo();

    // Enter no campo de número vale o botão Verificar
    x.el.addEventListener('keydown', e => { if (e.key === 'Enter' && e.target.matches?.('.num-campo')) { e.preventDefault(); if (!e.repeat) conferir(); } });
    let conferindo = false;
    async function conferir() {
      if (resolvido || conferindo) return;
      conferindo = true; bVer.setAttribute('aria-disabled', 'true'); // sem disabled: o foco do teclado fica no botão
      let r; try { r = await x.conferir(); } catch { r = { vazio: t('naoConferiu') }; } finally { conferindo = false; bVer.removeAttribute('aria-disabled'); }
      if (!retorno.isConnected) return; // a pessoa saiu enquanto a consulta rodava
      retorno.hidden = false;
      if (certezaEl && !r.vazio && !r.ok) certezaEl.hidden = true;
      if (r.vazio) { limpar(retorno).append(h('p', { class: 'retorno-tit' }, r.vazio)); retorno.className = 'retorno aviso'; anunciar(r.vazio); mostrar(retorno); return; }
      ev('resposta', { licao: id, exercicio: `${id}.${transf ? 'T' : indice + 1}`, acertou: !!r.ok, detalhe: r.detalhe });
      if (certeza) E.registrarPrevisao(id, transf ? 'transf' : indice, { certeza, acertou: !!r.ok });
      if (r.ok) {
        resolvido = true; x.travar();
        if (certezaEl) { if (certeza) certezaEl.querySelectorAll('input').forEach(i => { i.disabled = true; }); else certezaEl.hidden = true; }
        const primeira = transf ? !reg.transf : !reg.etapas[indice];
        E.registrarEtapa(id, indice, { pista, demo, transf, erro: chutes });
        if (primeira) { const g = (transf ? XP_TRANSF : XP_ETAPA) / (demo ? 2 : 1); xpGanho += g; E.ganharXp(g); }
        retorno.className = 'retorno ok';
        limpar(retorno).append(h('p', { class: 'retorno-tit' }, t('certo')), certeza === 3 ? h('p', { class: 'calibra' }, t('calibrou')) : null, r.porque ? rico(r.porque) : null, ricoBlocos(ex.explica));
        dizer(FALAS_OK[((Number(indice) || 0) + (transf ? 2 : 0)) % 3]()); reagir('feliz'); som.certo();
        limpar(F.botoes).append(botao(t('seguir'), 'tinta', () => ir(passo + 1)));
        const bSeguir = F.botoes.querySelector('button'); bSeguir.addEventListener('keydown', e => { if (e.repeat) e.preventDefault(); }); // segurar Enter não pula a explicação
        bSeguir.focus({ preventScroll: true });
      } else {
        if (RESPOSTA.includes(ex.tipo)) chutes++;
        E.registrarErro(id, r.detalhe || '');
        retorno.className = 'retorno nao';
        const dar = pista === 0;
        limpar(retorno).append(h('p', { class: 'retorno-tit' }, r.quase ? t('quase') : t('ainda')), certeza === 3 ? h('p', { class: 'calibra' }, t('surpresa')) : null,
          r.porque ? rico(r.porque) : null, r.msg ? h('p', {}, r.msg) : null, dar ? dica(0) : null);
        if (dar) { pista = 1; bDica.textContent = rotDica(); }
        dizer(FALAS_NAO[erros++ % FALAS_NAO.length]()); reagir('preocupa'); som.erro();
      }
      mostrar(retorno); anunciar(retorno.textContent);
    }
  }

  function regra() {
    limpar(F.corpo).append(kicker(), h('h1', { tabindex: '-1' }, t('regraDiario')), h('figure', { class: 'regra-cena', 'aria-hidden': 'true' }, cena(mundo.numero, 'pronto')), h('div', { class: 'regra-cartao' }, h('p', { class: 'rc-tit' }, tx(mi.titulo)), rico(mi.regra, 'p', { class: 'rc-regra' })));
    dizer(L('Esta vai para o caderno, com data e tudo.', 'This one goes in the notebook, date and all.')); reagir('feliz');
    limpar(F.botoes).append(botao(L('Anotar e concluir', 'Write it down and finish'), 'tinta', concluir));
    focarTitulo();
  }

  function concluir() {
    const primeira = !E.estado().missoes[id]?.concluida;
    E.concluirMissao(id); F.pedirConfirmacao(false);
    if (primeira) { xpGanho += XP_MISSAO; E.ganharXp(XP_MISSAO); }
    ev('licao_fim', { licao: id });
    F.progresso(1, { atual: total, total, fim: true }); som.fim();
    setTimeout(() => { if (F.corpo.isConnected && F.corpo.querySelector('.fim')) vozDoBicho(); }, 2100); // depois da música, o bicho comemora
    const d = dominio(C, id), novas = novasDesde(C, E.estado(), ganhasAntes);
    const prox = C.ordem[C.ordem.indexOf(id) + 1], feitas = mundo.missoes.filter(m => E.estado().missoes[m]?.concluida).length;
    const pronto = feitas === mundo.missoes.length, falta = mundo.missoes.length - feitas;
        limpar(F.corpo).append(h('div', { class: 'fim' },
      h('figure', { class: 'fim-cena', 'aria-hidden': 'true' }, cena(mundo.numero, pronto ? 'pronto' : 'meio'), h('span', { class: 'pingos' }, Array.from({ length: 14 }, () => h('i')))),
      kicker(), h('h1', { tabindex: '-1' }, pronto ? L(`${nomeMundo(mundo.numero)}: mosaico pronto!`, `${nomeMundo(mundo.numero)}: mosaic finished!`) : t('fimTitulo')),
      h('p', { class: 'fim-xp' }, xpGanho ? t('fimXp', { n: xpGanho }) : L('Sem XP novo: esta você já tinha feito.', 'No new XP: you had done this one before.')), avisoNovas(novas),
      h('p', {}, pronto ? L('Todas as missões estão feitas, e o mosaico está inteiro no piso do mercado.', 'All the missions are done, and the mosaic lies whole on the market floor.') : L(`${falta === 1 ? 'Falta uma missão' : `Faltam ${falta} missões`} para assentar este mosaico.`, `${falta} more mission${falta > 1 ? 's' : ''} until this mosaic is set.`)),
      h('div', { class: `marca-missao d${d}` }, h('b', {}, t('fimNivel', { n: t(`nivel${d}`) })), h('p', {}, t(`nivelExp${d}`)))));
    if (palavras) palavras.open = false;
    dizer(prox ? L(`A próxima: “${tx(C.missoes[prox].titulo)}”`, `Up next: “${tx(C.missoes[prox].titulo)}”`) : L('Os doze mosaicos estão prontos. Falta a praça nova!', 'All twelve mosaics are done. Only the new plaza is left!')); reagir('festa');
    limpar(F.botoes).append(botao(t('paraEstante'), 'vazado', () => { location.hash = '#/'; }),
      prox ? botao(t('proxima'), 'tinta', () => { location.hash = `#/missao/${prox}`; }) : C.projeto ? botao(t('projeto'), 'tinta', () => { location.hash = '#/projeto'; }) : null);
    focarTitulo(); anunciar(`${t('fimTitulo')}. ${xpGanho ? t('fimXp', { n: xpGanho }) : ''}`);
  }
  ir(passo);
}
