// Pangolin.db: salvar um arquivo feito no aparelho, e o roteiro do projeto final para rodar num MongoDB de verdade.
import { tx, L, getLang } from './i18n.js';
import { h, anunciar } from './ui.js';
import { sementesDoc } from '../motor/sementes.js';

export function baixar(nome, coisa, tipo = 'text/plain;charset=utf-8') {
  const a = h('a', { href: URL.createObjectURL(coisa instanceof Blob ? coisa : new Blob([coisa], { type: tipo })), download: nome });
  document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); anunciar(L('Arquivo baixado.', 'File downloaded.'));
}
const la = o => (o && typeof o === 'object' ? o[getLang()] ?? o.pt : o || '');
// "@gera …" é do jogo: no arquivo, vira a lista de documentos por extenso
export const semGera = cod => la(cod).split('\n').map(l => { if (!l.startsWith('@gera ')) return l; const s = sementesDoc(...l.slice(6).trim().split(/\s+/)); return Object.entries(s).map(([c, ds]) => `db.${c}.insertMany([\n${ds.map(d => '  ' + JSON.stringify(d)).join(',\n')}\n])`).join('\n'); }).join('\n');
export function roteiroDoProjeto(P) {
  const labs = P.decisoes.filter(d => d.lab?.tipo === 'codigo' && d.lab.motor === 'doc'), banco = L('praca_nova', 'new_plaza');
  return [`// ${L('Pangolin.db: a praça nova, para rodar num MongoDB de verdade', 'Pangolin.db: the new plaza, to run on a real MongoDB')}`,
    `// ${L('1. Suba um MongoDB no seu computador. Com o Docker:', '1. Start a MongoDB on your computer. With Docker:')}  docker run -d --name ${L('praca', 'plaza')} -p 27017:27017 mongo:9`,
    `// ${L('2. Na pasta deste arquivo, rode:', '2. In this file\'s folder, run:')}  mongosh ${L('praca-nova.js', 'new-plaza.js')}`,
    `// ${L(`3. Cada parte usa um banco próprio (${banco}_1, ${banco}_2…), apagado e refeito a cada vez.`, `3. Each part uses its own database (${banco}_1, ${banco}_2…), dropped and rebuilt every time.`)}`, '',
    ...labs.flatMap((d, i) => [`// ===== ${i + 1}. ${tx(d.tema)} =====`, `db = db.getSiblingDB('${banco}_${i + 1}')`, 'db.dropDatabase()', semGera(d.lab.antes), '', `print('\\n${i + 1}. ${tx(d.tema).replace(/'/g, '’')}')`, ...emPrint(la(d.lab.solucao)), d.lab.usaIndice || /createIndex/.test(la(d.lab.solucao)) ? explicado(la(d.lab.solucao)) : '', ''])].join('\n');
}
// num arquivo, o mongosh não mostra sozinho o resultado de cada linha: a última consulta vai dentro de printjson
const partes = cod => { const l = cod.split('\n'), i = l.findLastIndex(x => /^db\./.test(x)); return [l.slice(0, i), l.slice(i).join('\n')]; };
function emPrint(cod) { const [a, b] = partes(cod); return [...a, `printjson(${b}${/\.(find|aggregate)\(/.test(b) ? '.toArray()' : ''})`]; }
function explicado(cod) { const [, b] = partes(cod); return `printjson(${b}.explain('executionStats').executionStats.totalDocsExamined) // ${L('documentos lidos', 'documents read')}`; }
