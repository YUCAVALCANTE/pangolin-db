// Joga o Pangolin.db inteiro pela interface, no Chromium: as 37 missões em ordem (cada tipo de exercício, com os
// quatro bancos rodando de verdade), erra de propósito para ver o retorno, usa as dicas,
// confere o mapa, o caderno, a oficina livre, os selos, a revisão, o "Já sei um pouco", o projeto final e o certificado; também PT/EN e celular. Uso: node testes/jogo.mjs http://localhost:8765/ [1, 2 ou 3: mundos 1 a 6, mundos 7 a 12, o resto; as três podem rodar ao mesmo tempo]
import fs from 'fs';
import { createRequire } from 'module';
import { C, CHAVE, jogarMissao, fazerProjeto, responder, botao } from './ajudante.mjs';
const { chromium } = createRequire(import.meta.url)('playwright');
const BASE = (process.argv[2] || 'http://localhost:8765/').replace(/\/?$/, '/');
const PARTE = +process.argv[3] || 0;
let falhas = 0, oks = 0;
const ok = (c, m) => { if (c) oks++; else { falhas++; console.log('  FALHOU:', m); } };

const b = await chromium.launch();
const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, locale: 'pt-BR' });
const p = await ctx.newPage(); p.setDefaultTimeout(8000);
const erros = [];
p.on('pageerror', e => erros.push(e.message));
p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource|ERR_/.test(m.text())) erros.push(m.text()); });

const fim = async () => { ok(!erros.length, 'sem erros de JavaScript: ' + erros.join(' | ')); await b.close(); console.log(`jogo${PARTE ? ` (parte ${PARTE})` : ''}: ${oks} verificações certas, ${falhas} falhas`); process.exit(falhas ? 1 : 0); };
const semear = ids => p.evaluate(([k, ids]) => localStorage.setItem(k, JSON.stringify({ v: 1, xp: 1200, missoes: Object.fromEntries(ids.map(id => [id, { etapas: { 0: { pista: 0, demo: false } }, transf: null, concluida: true, concluidaEm: Date.now(), passo: 0, previsoes: {}, erros: [] }])) })), [CHAVE, ids]);

// início
await p.goto(BASE);
await p.locator('.entrada h1').waitFor();
ok(await p.locator('.trecho-mapa').count() === 12, 'o mapa tem os 12 trechos');
ok(await p.locator('.trecho-mapa.fechado').count() === 11, 'só o primeiro trecho aberto no começo');
ok(await p.locator('.volta-casa:not(.aberta)').count() === 1, 'projeto final fechado no começo');
await p.goto(`${BASE}#/projeto`); await p.locator('main .papel h1').waitFor();
ok(/37/.test(await p.locator('main .papel').textContent()), 'o projeto fechado diz quanto falta');
await p.goto(`${BASE}#/`); await p.locator('.entrada h1').waitFor();
ok(await p.locator('.voltar-cf[href="/code-fauna/"]').count() === 1, 'botão de voltar à Code Fauna no topo');
ok(await p.locator('a[href="/code-fauna/privacidade/"]').count() === 1, 'link de privacidade no rodapé');

if (PARTE < 2) {
// primeira missão: errar, pedir dica, depois acertar
const m1 = C.missoes.m01a;
await p.goto(`${BASE}#/missao/m01a`);
await botao(p, 'Começar a missão').click();
await botao(p, 'Verificar').click();
ok(await p.locator('.retorno.aviso').count() === 1, 'verificar sem escolher avisa');
await responder(p, m1.etapas[0], false);
await botao(p, 'Verificar').click();
ok(await p.locator('.retorno.nao').count() === 1, 'resposta errada mostra o retorno de erro');
ok((await p.locator('.balao').textContent()).length > 10, 'o Pangolin dá a primeira dica sozinha depois do erro');
await p.locator('.piso-botoes .btn').first().click();
await p.locator('.piso-botoes .btn').first().click();
ok(await p.locator('.foco-corpo .raciocinio .rac-tit').count() === 1 && (await p.locator('.raciocinio').textContent()).length > 40, 'a última dica mostra o raciocínio inteiro na página');
// sair no meio da missão pede confirmação; "continuar" fica na missão
await p.locator('.foco-fechar').click();
ok(await p.locator('dialog.sair-dialogo[open]').count() === 1, 'o ✕ no meio da missão pede confirmação');
await p.locator('dialog.sair-dialogo button', { hasText: 'Continuar na missão' }).click();
ok(await p.locator('dialog.sair-dialogo[open]').count() === 0 && /#\/missao\/m01a/.test(p.url()), 'continuar fecha o diálogo e fica na missão');

}

// todas as missões, em ordem
const tipos = new Set(), jogar = C.ordem.filter((_, i) => !PARTE || (PARTE === 1 ? i < 19 : PARTE === 2 && i >= 19));
if (PARTE > 1) { await semear(PARTE === 2 ? C.ordem.slice(0, 19) : C.ordem); await p.reload(); }
for (const id of jogar) {
  await jogarMissao(p, BASE, id, { aoExercicio: ex => tipos.add(ex.tipo) });
  const t1 = await p.locator('.fim h1').textContent();
  ok(t1.length > 4, `${id} concluída (${t1})`);
  ok(await botao(p, id === C.ordem.at(-1) ? 'Projeto final' : 'Próxima missão').count() === 1, `${id}: botão para seguir`);
}
if (!PARTE) ok(['escolha', 'multipla', 'classificar', 'ordenar', 'cacar', 'marcar', 'montar', 'esteira', 'tracar', 'bancada', 'codigo', 'numero'].every(t => tipos.has(t)), `todos os tipos jogados (${[...tipos].join(', ')})`);
if (PARTE === 1 || PARTE === 2) await fim();
const st = await p.evaluate(k => JSON.parse(localStorage.getItem(k)), CHAVE);
ok(C.ordem.length === 37 && C.ordem.every(id => st.missoes[id]?.concluida), 'progresso salvo com as 37 missões');
ok(st.xp > 1000, `XP acumulado (${st.xp})`);

// mapa pronto, mundo, caderno
await p.goto(BASE); await p.locator('.entrada h1').waitFor();
ok(await p.locator('.trecho-mapa.pronto').count() === 12, 'os 12 mosaicos prontos');
ok(await p.locator('.volta-casa.aberta').count() === 1, 'projeto final aberto');
await p.goto(`${BASE}#/mundo/5`); await p.locator('.sumario li').first().waitFor();
ok(await p.locator('.sumario li.concluida').count() === 3, 'mundo 5 com as 3 missões concluídas');
await p.goto(`${BASE}#/diario`); await p.locator('.regra-mundo').first().waitFor();
ok(await p.locator('.regra-mundo').count() === 12, 'caderno com as regras dos 12 mundos');

// projeto final e certificado
// quem erra um passo essencial corrige só ele: semeia os outros onze certos e erra o da exclusão
{ const D = C.projeto.decisoes, k = D.findIndex(d => /pull/.test(JSON.stringify(d.lab?.solucao || ''))), melhor = d => d.opcoes.reduce((m, o, i) => o.pontos > d.opcoes[m].pontos ? i : m, 0);
  await p.evaluate(([K, e]) => { const o = JSON.parse(localStorage.getItem(K)); o.rascunho = { em: Date.now(), escolhas: e }; localStorage.setItem(K, JSON.stringify(o)); }, [CHAVE, D.map((d, i) => i === k ? null : d.lab ? { ok: true } : melhor(d))]);
  await p.goto(`${BASE}?r=1#/projeto`); await botao(p, `Continuar do passo ${k + 1}`).click(); await p.locator('.editor, .cm-editor, textarea').first().waitFor(); await botao(p, 'Registrar').click(); await p.locator('.parecer').waitFor();
  ok((await p.locator('.foco-corpo h1').textContent()).includes('Quase'), 'errar a exclusão do dado pessoal não abre a praça');
  await botao(p, 'Corrigir 1 passo').click(); await responder(p, { ...D[k].lab, enunciado: D[k].enunciado }); await botao(p, 'Registrar').click(); await p.locator('.parecer').waitFor();
  ok((await p.locator('.foco-corpo h1').textContent()).includes('está aberta'), 'corrigir só o passo errado abre a praça');
  await semear(C.ordem); await p.goto(`${BASE}?r=2`); }
await fazerProjeto(p, BASE);
ok((await p.locator('.foco-corpo h1').textContent()).includes('está aberta'), 'projeto final aprovado com as melhores decisões');
{ const [d] = await Promise.all([p.waitForEvent('download'), p.locator('button', { hasText: 'Baixar para rodar no MongoDB' }).click()]), txt = fs.readFileSync(await d.path(), 'utf8'); ok(/insertMany/.test(txt) && !/@gera/.test(txt), 'o projeto sai num arquivo para o mongosh, com os dados por extenso'); }
await p.goto(`${BASE}#/conquistas`);
ok(await p.locator('.selos li.ganho').count() >= 6, 'selos ganhos');
await p.goto(`${BASE}#/certificado`);
await p.locator('.certificado').waitFor();
ok((await p.locator('.cert-texto').textContent()).includes('37 missões'), 'certificado com as 37 missões');

// oficina: assentar pedras, desfazer, levar o mosaico e mexer nos quatro bancos sem nota
await p.goto(`${BASE}#/oficina`); await p.locator('.of-tela').waitFor();
const of = nome => p.locator('.oficina button', { hasText: nome }), pedras = async () => parseInt(await p.locator('.of-tanque [role=status]').textContent(), 10);
await p.locator('.of-tela').click({ position: { x: 60, y: 60 } }); await p.locator('.of-tela').click({ position: { x: 160, y: 60 } }); ok(await pedras() === 2, 'assentar pedras no toque');
await of(/^Desfazer$/).click(); ok(await pedras() === 1, 'desfazer tira a última pedra');
{ const [d] = await Promise.all([p.waitForEvent('download'), of(/\(PNG\)$/).click()]); ok(fs.statSync(await d.path()).size > 3000, 'baixa o mosaico em PNG'); }
for (const [nome, quer] of [['Documentos', /Medidor/], ['Chave-valor', /O bolso agora/], ['Colunas largas', /prateleira/], ['Grafo', /nós/]]) {
  await of(nome).first().click(); await p.locator('.of-mesa .cd-rodar').click(); ok(quer.test(await p.locator('.of-mesa .cd-painel').textContent()), `oficina, ${nome}: roda e mostra o medidor`);
}
await p.goto(`${BASE}#/fontes`); await p.locator('.papel h1').waitFor(); ok(await p.locator('.papel a[href^="https://"]').count() >= 5, 'página de fontes e limites');

// falha ao baixar o conteúdo: avisa e deixa tentar de novo
{ const c3 = await b.newContext({ locale: 'pt-BR' }), f = await c3.newPage(); p.setDefaultTimeout(6000); let cai = true;
  await f.route('**/conteudo/jogo.json*', r => cai ? r.abort() : r.continue());
  await f.goto(BASE); await f.locator('.erro-carga').waitFor(); cai = false; await f.locator('.erro-carga button').click();
  ok(await f.locator('.mapa').waitFor({ timeout: 5000 }).then(() => true, () => false), 'tentar de novo carrega o jogo'); await c3.close(); }

// revisão (fichas vencidas: volta a data de conclusão em 2 dias)
await p.evaluate(k => { const e = JSON.parse(localStorage.getItem(k)); for (const m of Object.values(e.missoes)) if (m.concluidaEm) m.concluidaEm -= 2 * 86400000; localStorage.setItem(k, JSON.stringify(e)); }, CHAVE);
await p.goto(`${BASE}#/revisao`); await p.reload();
await p.locator('.foco-corpo h1').waitFor();
ok(await p.locator('.foco-corpo .fichas label').count() >= 3, 'revisão mostra uma ficha');

// "Já sei um pouco" num navegador limpo libera o ato 2
const ctx2 = await b.newContext({ viewport: { width: 390, height: 844 }, locale: 'pt-BR', isMobile: true, hasTouch: true });
const q = await ctx2.newPage(); p.setDefaultTimeout(6000);
q.on('pageerror', e => erros.push(e.message));
await q.goto(`${BASE}#/diagnostico/2`);
const ato2 = C.mundos.filter(m => m.ato === 2);
for (const id of [0, 1, 2, 3].map(k => ato2[k % ato2.length].missoes[(k + Math.floor(k / ato2.length)) % 2])) {
  const ex = C.missoes[id].revisao[0];
  await q.locator('.foco-corpo .fichas label').nth(ex.opcoes.findIndex(o => o.certa)).click();
  await q.locator('.piso-botoes .btn').click();
}
await q.goto(BASE);
await q.locator('.entrada h1').waitFor();
ok(await q.locator('.mapa a[href="#/mundo/4"]').count() === 1, 'diagnóstico liberou o ato 2');
ok(await q.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'celular sem rolagem lateral');

// inglês
await q.goto(`${BASE}?lang=en`);
await q.locator('.entrada h1').waitFor();
ok(/Start|Continue/.test(await q.locator('.entrada .btn').textContent()), 'inglês pelo ?lang=en');
ok(await q.evaluate(() => document.documentElement.lang) === 'en', 'lang="en" no html');

await fim();
