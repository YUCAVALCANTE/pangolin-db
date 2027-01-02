// Conversa com os geradores em Python: uma linha JSON entra, uma linha JSON sai.
import { createInterface } from 'node:readline';
import { executar, conferir } from '../js/motor/rodar.js';
import { SIMS } from '../js/motor/sims.js';
import { mostra } from '../js/motor/doc.js';
import { mostraG } from '../js/motor/grafo.js';
import { mostraKv } from '../js/motor/kv.js';
const limpo = r => ({ erro: !!r.erro, antesErro: r.antesErro || null, esc: r.esc, leit: r.leit ? { ...r.leit, lidos: undefined, achados: undefined, todas: undefined, chaves: Array.isArray(r.leit.chaves) ? undefined : r.leit.chaves } : null, sai: r.sai.map(s => (s.t === 'docs' ? { t: s.t, n: s.docs.length, txt: s.docs.slice(0, 40).map(d => mostra(d)) } : s.t === 'linhas' ? { t: s.t, n: s.linhas.length, nomes: s.nomes, txt: s.linhas.slice(0, 40).map(l => l.map(mostraG)) } : s.t === 'kv' ? { t: 'kv', txt: mostraKv(s.r) } : s)) });
for await (const l of createInterface({ input: process.stdin })) {
  let o; try { const p = JSON.parse(l); o = p.sim ? SIMS[p.sim](p.v).m : p.casos ? { r: limpo(executar(p)), casos: conferir(p, p.codigo) } : limpo(executar(p)); } catch (e) { o = { falhou: e.stack }; }
  process.stdout.write(JSON.stringify(o) + '\n');
}
