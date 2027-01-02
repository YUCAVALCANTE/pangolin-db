// Pangolin.db: os sons do jogo, calculados na hora com Web Audio, sem nenhum arquivo. Pedra: a tessela que encaixa, a que escorrega e a fileira assentada até o fim.
// Dois controles nos ajustes: os sons do jogo e a voz do bicho. Nada toca antes do primeiro toque da pessoa.
let ligado = true, voz = true, a = null, ultimo = 0;
export const somLigado = () => ligado;
export const vozLigada = () => voz;
export function ligarSons(sons, bicho) { ligado = !!sons; voz = !!bicho; }

const vezes = (n, f) => { for (let i = 0; i < n; i++) f(i); };
const mesa = (a, saida) => {
  const tom = (f, t, d, v, tipo = 'sine', { ate = f, ataque = 0.006, meio = 0 } = {}) => {
    const o = a.createOscillator(), g = a.createGain(); o.type = tipo; o.frequency.setValueAtTime(f, t);
    if (meio) o.frequency.exponentialRampToValueAtTime(meio, t + d * 0.4);
    o.frequency.exponentialRampToValueAtTime(ate, t + d);
    g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + ataque); g.gain.exponentialRampToValueAtTime(0.0001, t + d);
    o.connect(g).connect(saida); o.start(t); o.stop(t + d + 0.03);
  };
  const sopro = (t, d, v, f, { ate = f, q = 1, ataque = 0.01, tipo = 'bandpass' } = {}) => {
    const n = Math.ceil(a.sampleRate * d), b = a.createBuffer(1, n, a.sampleRate), x = b.getChannelData(0); for (let i = 0; i < n; i++) x[i] = Math.random() * 2 - 1;
    const s = a.createBufferSource(), k = a.createBiquadFilter(), g = a.createGain(); s.buffer = b; k.type = tipo; k.Q.value = q; k.frequency.setValueAtTime(f, t); k.frequency.exponentialRampToValueAtTime(ate, t + d);
    g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + ataque); g.gain.exponentialRampToValueAtTime(0.0001, t + d);
    s.connect(k).connect(g).connect(saida); s.start(t);
  };
  const corda = (f, t, d, v, brilho = 0.5, perda = 0.996) => {
    const sr = a.sampleRate, n = Math.ceil(sr * d), p = Math.round(sr / f), b = a.createBuffer(1, n, sr), x = b.getChannelData(0);
    for (let i = 0; i < p; i++) x[i] = Math.random() * 2 - 1;
    for (let i = p; i < n; i++) x[i] = perda * (brilho * x[i - p] + (1 - brilho) * x[i - p + (i - p > 0 ? -1 : 0)]);
    for (let i = 0; i < n; i++) x[i] *= 1 - i / n;
    const s = a.createBufferSource(), g = a.createGain(); s.buffer = b; g.gain.value = v; s.connect(g).connect(saida); s.start(t); return s;
  };
  const voz = (t, d, v, alt, formas, { tremor = 0, q = 5, ataque = 0.04, solta = 0.35, tipo = 'sawtooth', ar = 0 } = {}) => {
    const o = a.createOscillator(), g = a.createGain(), linha = (p, L) => L.forEach((x, i) => i ? p.linearRampToValueAtTime(x, t + d * i / (L.length - 1)) : p.setValueAtTime(x, t));
    o.type = tipo; linha(o.frequency, alt.length > 1 ? alt : [alt[0], alt[0]]);
    g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + ataque); g.gain.setValueAtTime(v, t + Math.max(ataque, d * (1 - solta))); g.gain.exponentialRampToValueAtTime(0.0001, t + d);
    let fim = g; if (tremor) { const m = a.createGain(), l = a.createOscillator(), p = a.createGain(); m.gain.value = 0.55; p.gain.value = 0.45; l.frequency.value = tremor; l.connect(p).connect(m.gain); g.connect(m); fim = m; l.start(t); l.stop(t + d); }
    formas.forEach(([L, w]) => { const k = a.createBiquadFilter(), z = a.createGain(); k.type = 'bandpass'; k.Q.value = q; linha(k.frequency, L.length > 1 ? L : [L[0], L[0]]); z.gain.value = w; o.connect(k).connect(z).connect(g); if (ar) sopro(t, d, v * w * ar, L[0], { ate: L.at(-1), q, ataque }); });
    fim.connect(saida); o.start(t); o.stop(t + d + 0.05);
  };
  return { tom, sopro, corda, voz, a, saida };
};
// uma pedrinha batendo na argamassa: o estalo e três modos de pedra, que morrem depressa
const pedra = ({ tom, sopro }, t, f, v = 1, d = .16) => { sopro(t, .018, .5 * v, f * 1.6, { q: .8, ataque: .001 }); tom(f, t, d, .55 * v, 'sine', { ataque: .001 }); tom(f * 2.71, t, d * .5, .24 * v, 'sine', { ataque: .001 }); tom(f * 5.15, t, d * .22, .12 * v, 'sine', { ataque: .001 }); };
const VOLUME = { certo: 0.34, erro: 0.5, pagina: 0.55, fim: 0.34, bicho: 0.75 };
const SONS = {
  pagina: (m, t) => { m.sopro(t, .16, .22, 1500, { ate: 3200, q: .7, ataque: .05 }); pedra(m, t + .13, 900, .5, .09); return .3; },
  certo: (m, t) => { pedra(m, t, 784, .9, .22); pedra(m, t + .11, 1175, 1, .5); m.tom(392, t + .11, .6, .12, 'triangle', { ataque: .01 }); return .8; },
  erro: (m, t) => { pedra(m, t, 330, .9, .14); vezes(4, i => m.sopro(t + .1 + i * .05, .045, .3 - i * .05, 900 - i * 130, { q: 1.1, ataque: .004 })); pedra(m, t + .34, 247, .8, .2); return .6; },
  fim: (m, t) => { [523, 587, 659, 784, 880, 1047, 1175, 1319].forEach((f, i) => pedra(m, t + i * .085, f, .55 + i * .05, .2 + i * .03)); [523, 784, 1047].forEach(f => m.tom(f, t + .78, 1.3, .13, 'triangle', { ataque: .02 })); pedra(m, t + .78, 1568, .8, .9); return 2.1; },
  // o pangolim fareja, fareja, acha e dá um guincho curto
  bicho: ({ sopro, voz }, t) => { [0, .13, .26].forEach((d, i) => sopro(t + d, .09, .55 + i * .1, 1100 + i * 180, { ate: 2100 + i * 200, q: 1.3, ataque: .03 })); voz(t + .48, .3, .55, [430, 700, 640, 520], [[[900, 1500, 1200], 1], [[2400, 2900, 2500], .5]], { q: 3, ataque: .03, tipo: 'triangle', ar: .25 }); return .9; },
};
function tocar(nome) {
  if (document.hidden || (navigator.userActivation && !navigator.userActivation.hasBeenActive)) return;
  try {
    a ||= new (window.AudioContext || window.webkitAudioContext)();
    if (a.state === 'suspended') a.resume();
    const g = a.createGain(); g.gain.value = VOLUME[nome]; g.connect(a.destination);
    SONS[nome](mesa(a, g), a.currentTime + 0.02);
  } catch { /* sem áudio, sem problema */ }
}
// dois sons no mesmo instante viram um só
function efeito(nome) {
  if (!ligado || performance.now() - ultimo < 250) return;
  ultimo = performance.now(); tocar(nome);
}
export const som = { certo: () => efeito('certo'), erro: () => efeito('erro'), pagina: () => efeito('pagina'), fim: () => efeito('fim') };
let falou = 0;
export function vozDoBicho() {
  if (!voz || performance.now() - falou < 900) return;
  falou = performance.now(); tocar('bicho');
}
