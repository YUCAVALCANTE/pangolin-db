// Pangolin.db: projeto final, "A praça nova". Doze passos sem dica: perguntas, modelo, consulta, distribuição, falha, exclusão e defesa.
// No fim, o parecer por dimensão da rubrica e a nota de entrega.
// Aprovado, entra em missoes['projeto-final'] = { concluida, nota } (o banco confere no certificado).
import { t, tx, L } from './i18n.js';
import { h, rico, ricoBlocos, fala, anunciar, limpar, rodape, cena } from './ui.js';
import * as E from './estado.js';
import { abrirFoco } from './foco.js';
import { esquecerRascunhos } from './quadros.js';
import { contexto, montarExercicio } from './exercicios.js';
import { guia } from './mascote.js';
import { som } from './sons.js';
import { ev } from './metricas.js';
import { totalFeitas, proximaMissao } from './progresso.js';
import { baixar, roteiroDoProjeto } from './baixar.js';
import { idsGanhas, novasDesde, avisoNovas } from './conquistas.js';

const DIM = () => ({ modelo: L('Modelo e consultas corretas', 'Model and correct queries'), medidas: L('Medidas de leitura e distribuição', 'Read and distribution measurements'), falha: L('Falha, recuperação e privacidade', 'Failure, recovery and privacy'), defesa: L('Defesa da escolha', 'Defending the choice') });
const BANCADA = () => L('na mesa', 'hands-on');

// o registro de decisão sai com o que a pessoa escolheu em cada passo
function registro(P, escolhas) {
  return tx(P.entrega).replace(/\{(\w+)\}/g, (_, k) => { const r = P.registro[k], e = escolhas[r.passo]; return tx(r.textos ? r.textos[e] ?? r.textos[0] : e?.ok ? r.ok : r.nao); }).replace(/`/g, '');
}

export function telaProjeto(C, raiz) {
  const P = C.projeto, N = P.decisoes.length;
  if (totalFeitas(C) < C.ordem.length) { fechado(C, raiz); return; }
  const F = abrirFoco(raiz, { rotuloFechar: L('Fechar o projeto', 'Close the project'), projeto: true });
  const G = guia(limpar, rico), dizer = G.dizer; F.lado.append(G.el);
  const guardado = E.estado().rascunho?.escolhas, escolhas = Array.isArray(guardado) && guardado.length <= N ? [...guardado] : [], antes = idsGanhas(C, E.estado());
  // o passo que falta: o primeiro sem resposta (quem não passou refaz só os que perderam pontos)
  const falta = () => { for (let k = 0; k < N; k++) if (escolhas[k] == null) return k; return -1; }, feitos = () => escolhas.filter(e => e != null).length;
  if (falta() < 0) escolhas.length = 0;
  let i = -1, motivos = {};
  const foco = () => { F.corpo.querySelector('h1').focus({ preventScroll: true }); scrollTo({ top: 0 }); };
  function abertura() {
    F.progresso(0, { atual: 0, total: N });
    limpar(F.corpo).append(h('p', { class: 'kicker' }, t('projeto')), h('h1', { tabindex: '-1' }, tx(P.titulo)), fala('pangolin', rico(P.cenario)),
      h('section', { class: 'ideia' }, h('h2', {}, L('Como funciona', 'How it works')), ricoBlocos(P.como), h('ol', { class: 'pf-passos' }, P.decisoes.map(d => h('li', {}, tx(d.tema), d.lab ? h('small', {}, BANCADA()) : null)))));
    dizer(L('Hoje a praça é sua. Eu só seguro a pedrinha.', 'Today the plaza is yours. I\'ll just hold the pebble.')); G.reagir('feliz');
    limpar(F.botoes).append(h('button', { type: 'button', class: 'btn tinta', onclick: () => { i = falta(); passo(); } }, escolhas.length ? L(`Continuar do passo ${falta() + 1}`, `Resume at step ${falta() + 1}`) : L('Começar o projeto', 'Start the project')));
    if (escolhas.length) F.botoes.prepend(h('button', { type: 'button', class: 'btn vazado', onclick: () => { esquecerRascunhos('projeto|'); escolhas.length = 0; E.guardarRascunho(null); i = 0; passo(); } }, L('Começar de novo', 'Start over'))); foco();
  }
  function passo() {
    F.progresso(feitos() / N, { atual: i + 1, total: N }); F.pedirConfirmacao(true); G.reagir(null);
    const d = P.decisoes[i], x = montarExercicio(d.lab ? { ...d.lab, chave: `projeto|${i}` } : { tipo: 'escolha', enunciado: d.enunciado, opcoes: d.opcoes });
    const aviso = h('p', { class: 'retorno aviso', hidden: true, role: 'status' });
    limpar(F.corpo).append(h('p', { class: 'kicker' }, `${t('projeto')} · ${tx(d.tema)}`), rico(d.enunciado, 'h1', { tabindex: '-1' }), [...(d.contexto || []), ...(d.lab?.contexto || [])].map(contexto), motivos[i] ? h('div', { class: 'retorno aviso' }, h('p', { class: 'retorno-tit' }, L('Da outra vez', 'Last time')), rico(motivos[i])) : null, x.el, aviso);
    x.el.addEventListener('keydown', e => { if (e.key === 'Enter' && e.target.matches?.('.num-campo')) { e.preventDefault(); if (!e.repeat) F.botoes.querySelector('.btn.tinta').click(); } });
    dizer(d.lab ? L('Aqui não tem dica. Registre quando achar que está pronto.', 'No hints here. Record it when you think it\'s ready.') : L('Pense em quem vai comprar e vender nesta praça.', 'Think about who will buy and sell in this plaza.'));
    limpar(F.botoes).append(d.lab ? x.recomecar : null, h('button', { type: 'button', class: 'btn tinta', onclick: async e => {
      const bt = e.currentTarget; if (bt.getAttribute('aria-disabled')) return; bt.setAttribute('aria-disabled', 'true'); let r; try { r = await x.conferir(); } catch { r = { vazio: t('naoConferiu') }; } finally { bt.removeAttribute('aria-disabled'); } if (!x.el.isConnected) return;
      if (r.vazio) { aviso.hidden = false; aviso.textContent = r.vazio; anunciar(r.vazio); return; }
      if (d.lab) esquecerRascunhos(`projeto|${i}`);
      escolhas[i] = d.lab ? { ok: !!r.ok } : [...F.corpo.querySelectorAll('input[type=radio]')].findIndex(y => y.checked);
      i = falta(); E.guardarRascunho(i < 0 ? null : [...escolhas]); i < 0 ? parecer() : passo();
    } }, L('Registrar', 'Record'))); foco();
  }
  function parecer() {
    F.progresso(1, { atual: N, total: N, fim: true, concluido: L('Praça pronta', 'Plaza finished') }); F.pedirConfirmacao(false);
    const max = d => d.pontos || Math.max(...d.opcoes.map(o => o.pontos)), pts = (d, k) => (d.lab ? (escolhas[k].ok ? d.pontos : 0) : d.opcoes[escolhas[k]].pontos);
    const nota = P.decisoes.reduce((s, d, k) => s + pts(d, k), 0), essenciais = P.decisoes.every((d, k) => !d.essencial || pts(d, k) === max(d)), ok = nota >= P.minimo && essenciais;
    ev('resposta', { licao: 'projeto-final', acertou: ok, detalhe: `nota ${nota}` });
    if (ok) { const m = E.missao('projeto-final'); m.nota = Math.max(m.nota || 0, nota); E.concluirMissao('projeto-final'); E.registrarAtividade(); E.salvar(); som.fim(); }
    const errados = P.decisoes.map((d, k) => (pts(d, k) < max(d) ? k : -1)).filter(k => k >= 0), semErrados = () => escolhas.map((e, k) => (errados.includes(k) ? null : e));
    if (!ok) E.guardarRascunho(semErrados());
    G.reagir(ok ? 'festa' : 'preocupa');
    const novas = novasDesde(C, E.estado(), antes), D = DIM();
    limpar(F.corpo).append(h('p', { class: 'kicker' }, t('projeto')), h('h1', { tabindex: '-1' }, ok ? L('A praça nova está aberta!', 'The new plaza is open!') : L('Quase: a praça ainda não abre', 'Almost: the plaza can\'t open yet')),
      ok ? h('img', { class: 'pf-praca', src: 'img/projeto.webp', alt: '', width: 1200, height: 760 }) : null, h('p', { class: 'fim-xp pf-nota' }, L(`Nota: ${nota} de 100 (mínimo ${P.minimo})`, `Score: ${nota} out of 100 (minimum ${P.minimo})`)),
      essenciais ? null : h('p', { class: 'retorno aviso' }, L('Um dos passos essenciais ficou com problema. Eles não se compensam com outros acertos: vender duas vezes, ler a praça inteira, não saber o que fazer na falha ou não apagar um dado pessoal impede a abertura.', 'One of the essential steps has a problem. Other right answers don\'t offset it: selling twice, reading the whole plaza, having no plan for a failure or not deleting personal data stops the opening.')), avisoNovas(novas),
      h('ul', { class: 'rubrica' }, Object.keys(D).map(dim => { const ds = P.decisoes.map((d, k) => [d, k]).filter(([d]) => d.dimensao === dim); return h('li', {}, h('span', {}, D[dim]), h('b', {}, `${ds.reduce((s, [d, k]) => s + pts(d, k), 0)}/${ds.reduce((s, [d]) => s + max(d), 0)}`)); })),
      ok ? h('section', { class: 'nota-final' }, h('p', { class: 'q-tit' }, L('O registro entregue', 'The delivered record')), h('pre', { tabindex: '0', role: 'region', 'aria-label': L('Registro de decisão', 'Decision record') }, registro(P, escolhas)), h('p', {}, escolhas[P.registro.decisao.passo] === 0 ? L('Você ficou com o relacional, e ele atende. O arquivo traz o ensaio que você fez aqui, que foi com documentos: serve para comparar. Para montar a mesma folha em tabelas, siga para o Mole.sql.', 'You kept the relational one, and it does the job. The file holds the trial you ran here, which used documents: it\'s there to compare. To build the same sheet with tables, head to Mole.sql.') : L('O arquivo traz as consultas que você testou aqui, prontas para rodar num MongoDB de verdade.', 'The file holds the queries you tested here, ready to run on a real MongoDB.')), h('p', { class: 'acoes' }, h('button', { type: 'button', class: 'btn vazado', onclick: () => baixar(L('praca-nova.js', 'new-plaza.js'), roteiroDoProjeto(P), 'text/javascript;charset=utf-8') }, L('Baixar para rodar no MongoDB', 'Download to run on MongoDB')), h('button', { type: 'button', class: 'btn vazado', onclick: () => baixar(L('registro-de-decisao.md', 'decision-record.md'), registro(P, escolhas)) }, L('Baixar o registro', 'Download the record')))) : null,
      h('ol', { class: 'parecer' }, P.decisoes.map((d, k) => { const p = pts(d, k), m = max(d); return h('li', { class: p === m ? 'cheio' : 'parcial' }, h('p', { class: 'par-tit' }, h('b', {}, tx(d.tema)), h('span', {}, `${p === m ? '✓ ' : ''}${p}/${m}`)), rico(d.lab ? (p === m ? d.porque_ok : d.porque_nao) : d.opcoes[escolhas[k]].porque)); })));
    dizer(ok ? L('Você desenhou, mediu, quebrou e defendeu. Leve o arquivo e repita num banco de verdade.', 'You designed, measured, broke and defended it. Take the file and repeat it on a real database.') : L('Leia o parecer e corrija só os passos que perderam pontos. Os outros ficam.', 'Read the verdict and fix only the steps that lost points. The others stay.'));
    limpar(F.botoes).append(h('button', { type: 'button', class: 'btn vazado', onclick: () => { esquecerRascunhos('projeto|'); escolhas.length = 0; E.guardarRascunho(null); abertura(); } }, L('Refazer tudo', 'Redo it all')), errados.length ? h('button', { type: 'button', class: ok ? 'btn vazado' : 'btn tinta', onclick: () => { const s = semErrados(); motivos = Object.fromEntries(errados.map(k => { const d = P.decisoes[k]; return [k, d.lab ? d.porque_nao : d.opcoes[escolhas[k]].porque]; })); escolhas.length = 0; escolhas.push(...s); i = falta(); passo(); } }, errados.length === 1 ? L('Corrigir 1 passo', 'Fix 1 step') : L(`Corrigir ${errados.length} passos`, `Fix ${errados.length} steps`)) : null, ok ? h('a', { class: 'btn vazado', href: '#/oficina' }, t('oficina')) : null, ok ? h('a', { class: 'btn tinta', href: '#/certificado' }, t('certificado')) : null);
    foco(); anunciar(F.corpo.querySelector('h1').textContent);
  }
  abertura();
}

function fechado(C, raiz) {
  const P = C.projeto, falta = C.ordem.length - totalFeitas(C), prox = proximaMissao(C);
  limpar(raiz).append(h('div', { class: 'pagina' }, h('a', { class: 'voltar', href: '#/' }, '‹ ', t('voltarEstante')), h('section', { class: 'papel' }, h('div', { class: 'cena-topo' }, cena(12, 'meio')), h('p', { class: 'kicker' }, t('projeto')), h('h1', { tabindex: '-1' }, tx(P.titulo)),
    h('p', { class: 'lead' }, L(`Abre quando as ${C.ordem.length} missões estiverem prontas. ${falta === 1 ? 'Falta 1' : `Faltam ${falta}`}.`, `Opens when all ${C.ordem.length} missions are done. ${falta} to go.`)), fala('pangolin', rico(P.cenario)),
    h('ol', { class: 'pf-passos' }, P.decisoes.map(d => h('li', {}, tx(d.tema), d.lab ? h('small', {}, BANCADA()) : null))),
    prox ? h('p', { class: 'acoes' }, h('a', { class: 'btn tinta', href: `#/missao/${prox}` }, L('Ir para a próxima missão', 'Go to the next mission'))) : null), rodape()));
  raiz.querySelector('h1').focus();
}
