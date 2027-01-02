// Para ferramentas/conferir_bancos.py: roda os pedidos no motor do jogo e devolve a resposta crua, com o preparo por extenso
// ("@gera …" vira a lista de documentos ou de linhas), pronta para rodar igual no banco de verdade.
import fs from 'node:fs';
import { executar } from '../js/motor/rodar.js';
import { sementesDoc, sementesCol } from '../js/motor/sementes.js';
const gera = (motor, a) => (a || '').split('\n').map(l => {
  if (!l.startsWith('@gera ')) return l; const x = l.slice(6).trim().split(/\s+/);
  return motor === 'doc' ? Object.entries(sementesDoc(...x)).map(([c, ds]) => `db.${c}.insertMany(${JSON.stringify(ds)})`).join('\n') : '@linhas ' + JSON.stringify(sementesCol(...x));
}).join('\n');
const dado = v => (Array.isArray(v) ? v.map(dado) : v && typeof v === 'object' ? (v.__n ? { no: v.r, p: v.p } : v.__r ? { rel: v.t, p: v.p } : Object.fromEntries(Object.entries(v).map(([k, x]) => [k, dado(x)]))) : v);
const P = JSON.parse(fs.readFileSync(0, 'utf8'));
process.stdout.write(JSON.stringify(P.map(([motor, antes, codigo]) => { const r = executar({ motor, antes, codigo }); return { motor, antes: gera(motor, antes), codigo, leit: r.leit ? { docs: r.leit.docs, chaves: typeof r.leit.chaves === 'number' ? r.leit.chaves : null, indice: r.leit.indice } : null, sai: r.sai.map(s => ({ ...s, docs: s.docs?.map(dado), linhas: s.linhas?.map(l => l.map(dado)) })) }; })));
