// Pangolin.db: o simulador de placas (partições). Reparte pedidos pelas placas segundo a chave escolhida e mede o peso de cada uma.
export function espalha(s) { let h = 0x811c9dc5; for (const c of String(s)) { h ^= c.codePointAt(0); h = Math.imul(h, 0x01000193); } h ^= h >>> 16; h = Math.imul(h, 0x85ebca6b); h ^= h >>> 13; h = Math.imul(h, 0xc2b2ae35); h ^= h >>> 16; return h >>> 0; }
export function repartir(chaves, { placas = 4, modo = 'hash', faixas = null, anel = 64 } = {}) {
  const q = Array(placas).fill(0), onde = []; let roda = null; if (modo === 'anel') { roda = []; for (let p = 0; p < placas; p++) for (let v = 0; v < anel; v++) roda.push([espalha(`placa ${p} ponto ${v}`), p]); roda.sort((a, b) => a[0] - b[0]); }
  for (const c of chaves) { let p; if (modo === 'hash') p = espalha(c) % placas; else if (modo === 'anel') { const h = espalha(c); p = (roda.find(x => x[0] >= h) || roda[0])[1]; } else { p = faixas.findIndex(f => c < f); if (p < 0) p = placas - 1; } q[p]++; onde.push(p); }
  const tot = chaves.length, maior = Math.max(...q); return { q, onde, total: tot, maior, parte: tot ? Math.round(maior / tot * 100) : 0, vazias: q.filter(x => !x).length };
}
// quantas chaves trocam de placa ao pôr mais uma
export function mudam(chaves, de, para, modo) { const a = repartir(chaves, { placas: de, modo }).onde, b = repartir(chaves, { placas: para, modo }).onde; return a.filter((x, i) => x !== b[i]).length; }
