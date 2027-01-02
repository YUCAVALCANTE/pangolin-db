"""Personagens, retratos, molduras, botões, selos, ícones da mesa, mapa, abertura e imagens de compartilhar.
Uso: python3 pecas.py [bichos retratos molduras selos mesa piso feira logo projeto redes]"""
import sys; from pathlib import Path; from concurrent.futures import ProcessPoolExecutor
from cenas import *; from fontTools.ttLib import TTFont; from fontTools.pens.svgPathPen import SVGPathPen
IMG = Path(__file__).resolve().parents[2]/'img'; FONTE = str(Path(__file__).resolve().parents[2]/'fontes'/'marcellus-latin-400-normal.woff2')
ATO = [VAE, '#8a3a26', '#2f5170', '#6b4326']  # verde, telha, azul, castanho
def sai(rgb, nome, al=None, q=84, tam=None): grava(rgb, str(IMG/f'{nome}.webp'), al, q, tam)
def letras(txt, tam, cor, x=0, y=0, grosso=0):
    f = TTFont(FONTE); gs, cm = f.getGlyphSet(), f.getBestCmap(); u = f['head'].unitsPerEm; o = ''; px = 0
    for c in txt: p = SVGPathPen(gs); gl = gs[cm[ord(c)]]; gl.draw(p); o += f'<path transform="translate({px} 0)" d="{p.getCommands()}"/>'; px += gl.width
    k = tam/u; return f'<g transform="translate({x} {y}) scale({k} {-k})" fill="{cor}" stroke="{cor}" stroke-width="{grosso/k}" stroke-linejoin="round">{o}</g>', px*k
def liso(h, w, cor, seed=1, f=1.):  # pedra polida: atrás de texto, sempre calma
    v = np.exp(-((ruido((h, w), 150, seed+5, 4)-.5)/.012)**2)*.05; return hexa(cor)*(1+((ruido((h, w), 90, seed, 5)-.5)*.07+(ruido((h, w), 3, seed+2, 2)-.5)*.035-v)*f)[..., None]
def moldura(nome, cores, lado=20, n=9, fundo='#f7f3ea', fio=CA3, filetes=1):
    """Nove fatias de 60: nas bordas, três pedras de 20 por fatia, para repetir sem emenda."""
    T_ = n*lado; r = np.random.default_rng(len(nome)*7+sum(map(ord, nome))); p = ''; J = {}
    def canto(i, j):
        i_, j_ = (i if i <= 3 or i >= n-3 else 3+(i-3) % 3), (j if j <= 3 or j >= n-3 else 3+(j-3) % 3)
        return J.setdefault((i_, j_), r.uniform(-1.3, 1.3, 2)*(0 if i in (0, n) or j in (0, n) else 1))
    for i in range(n):
        for j in range(n):
            d = min(i, j, n-1-i, n-1-j)
            if d >= len(cores): continue
            ci, cj = (i if i < 3 or i >= n-3 else 3+(i-3) % 3), (j if j < 3 or j >= n-3 else 3+(j-3) % 3); k = cores[d]; c = k[(ci+cj) % len(k)] if isinstance(k, (list, tuple)) else k
            q = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]; P = [(a*lado+canto(a, b)[0], b*lado+canto(a, b)[1], 1) for a, b in q]; p += Pc(P, c, 3, 2)
    a = len(cores)*lado; base = np.ones((T_*2, T_*2, 3), np.float32)*hexa('#4a382c'); rgb, _ = embute(base, np.ones((T_*2, T_*2), np.float32), raster(T_, T_, p, 2), lado*.85, 3)
    i0, i1 = a*2-1, (T_-a)*2+1; rgb[i0:i1, i0:i1] = hexa(fundo); rgb[i0:i0+3, i0:i1] = hexa(fio); rgb[i1-3:i1, i0:i1] = hexa(fio); rgb[i0:i1, i0:i0+3] = hexa(fio); rgb[i0:i1, i1-3:i1] = hexa(fio)
    sai(rgb, nome, None, 92)
def laje(nome, cor, borda, w=240, h=120, r=14, grosso=5, seed=1, serrilha=None, chanfro=.34):
    """Placa de pedra de 240 x 120 para nove fatias de 40: cantos lascados de leve, chanfro e miolo calmo."""
    e = 2; rn = np.random.default_rng(seed); Q = [(r,2,1),(w*.5,2,1),(w-r,2,1),(w-4,6),(w-2,r,1),(w-2,h-r,1),(w-5,h-5),(w-r*1.3,h-2,1),(w*.5,h-2,1),(r,h-2,1),(5,h-6),(2,h-r*1.2,1),(2,r,1),(6,5)]
    a = raster(w, h, F(Q, '#ffffff', n=8), e)[..., 3]; D = nd.distance_transform_edt(a > .5); b = suave(0, 1, D/(grosso*e*1.5)); gy, gx = np.gradient(nd.gaussian_filter(b, 1.2)); luz = (gx*.7+gy*.95)*grosso*e*chanfro
    m = mistura(liso(h*e, w*e, cor, seed), np.broadcast_to(hexa(cor), (h*e, w*e, 3)), suave(6*e, 24*e, D)*.9)*(1+luz)[..., None]  # o miolo é esticado atrás do texto: quase sem veio
    if borda:
        k = (D < grosso*e)
        if serrilha: yy, xx = np.mgrid[0:h*e, 0:w*e]; k &= ~((((xx+yy)//(serrilha*e)) % 2 == 0))
        m = mistura(m, np.broadcast_to(hexa(borda), m.shape)*(1+luz*.6)[..., None], nd.gaussian_filter(k.astype(np.float32), .7))
    sai(np.clip(m, 0, 1), nome, nd.gaussian_filter(a, .6), 90)
def medalha(nome, pc, cor, lado=5.2, tam=160, aro=CA3, px=2.4):
    s = el(0,0,58,58,aro)+el(0,0,51,51,cor); r_, al = mosaico(120, 120, s, pc, lado, px, 20+len(nome), vb='-60 -60 120 120', voltas=7); sai(r_, nome, al, 84)
def bichos():
    for x in ('normal','pisca','explica','feliz','preocupa','festa'): s, p = pangolim(TE, x); r_, al = mosaico(720, 560 if x == 'festa' else 440, s, p, 6.5, 1.6, 4, vb='16 -28 710 554' if x == 'festa' else '16 92 710 434', voltas=8); sai(r_, 'pangolin'+('' if x == 'normal' else '-'+x), al, 80)
    for n, f, w, h in (('suri', suri(), 340, 420), ('teo', calau(), 340, 420), ('rejunte', cagado(), 360, 300), ('pangolin-enrolado', enrolado(), 360, 340)): r_, al = mosaico(w, h, *f, 6, 1.9, 4, voltas=8); sai(r_, n, al, 82)
def retratos():
    L = [('pangolin', pangolim(), '20 130 236 236', '#9fcbbd', CA3), ('pangolin-feliz', pangolim(TE, 'feliz'), '20 130 236 236', '#9fcbbd', CA3), ('pangolin-preocupa', pangolim(TE, 'preocupa'), '20 130 236 236', '#9fcbbd', CA3), ('suri', suri(), '70 20 262 262', '#e3bd9d', '#8a3a26'), ('teo', calau(), '66 16 274 274', '#bcd0db', '#2f5170'), ('rejunte', cagado(), '-8 14 168 168', '#e6d6b2', '#3f4a2a')]
    for n, (s, p), vb, cor, aro in L:
        x, y, w, _ = map(float, vb.split()); k = 200/w; t = lambda m: f'<clipPath id="c"><circle cx="100" cy="100" r="90"/></clipPath><g clip-path="url(#c)"><g transform="scale({k}) translate({-x} {-y})">{m}</g></g>'
        r_, al = mosaico(200, 200, el(100,100,98,98,aro)+el(100,100,90,90,cor)+t(s), t(p), 6, 1.6, 9, voltas=7); sai(r_, 'retrato-'+n, al, 84)
def molduras():
    moldura('cx-painel', [[VAE,'#4d9084','#356e64'], [CR,'#e6d6b2']]); moldura('cx-painel-2', [['#a9482f','#b85a3e','#8a3a26'], [CR,'#e6d6b2']]); moldura('cx-painel-3', [[AZ,'#4d7795','#2f5170'], [CR,'#e6d6b2']]); moldura('cx-painel-4', [[CA,'#8f5a36','#6b4326'], [CR,OC]])
    for n, c in (('', [VAE,'#4d9084','#356e64']), ('2', ['#a9482f','#b85a3e','#8a3a26']), ('3', [AZ,'#4d7795','#2f5170']), ('4', [CA,'#8f5a36','#6b4326'])): moldura('cx-painel-m'+n, [c])  # celular: uma fiada só
    laje('cx-linha', '#fbf8f0', '#b9a98c', grosso=2.4, seed=2); laje('cx-forte', '#fbf8f0', '#1f5750', grosso=5, seed=3); laje('cx-certa', '#f1f5ea', '#1f6b45', grosso=5.5, seed=4); laje('cx-errada', '#faf0e9', '#a03a26', grosso=5.5, seed=5, serrilha=9); laje('cx-aviso', '#fbf4e2', '#8a6414', grosso=5, seed=6, serrilha=22)
    laje('btn-cheio', '#1f5750', None, grosso=6, seed=7, chanfro=.5); laje('btn-linha', '#fbf8f0', '#4a382c', grosso=3, seed=8); laje('btn-telha', '#93361f', None, grosso=6, seed=9, chanfro=.5); pass
    n = ruido((512, 512), 90, 3, 5); f = ruido((512, 512), 2.5, 5, 2)
    def volta(x): k = 96; x = x.copy(); t = np.linspace(0, 1, k)[:, None]; x[:k] = x[:k]*t+x[-k:]*(1-t); x = x[:-k]; x[:, :k] = x[:, :k]*t.T+x[:, -k:]*(1-t.T); return x[:, :-k]  # emenda sem costura
    sai(np.clip(hexa('#e9e1d0')*(1+(volta(n)-.5)*.12+(volta(f)-.5)*.09)[..., None], 0, 1), 'fundo', None, 82)
def selos():
    q = lambda x, y, w, h, c, r=0: g(Pc([(-w/2,-h/2,1),(w/2,-h/2,1),(w/2,h/2,1),(-w/2,h/2,1)], c, 3, 3), x, y, 1, r); estrela = lambda c, c2, n=8, r=38: flor(0, 0, r, c, c2, n)[1]
    S = {'primeira': (ic(1), ATO[0]), 'ato-1': (ic(3), ATO[0]), 'ato-2': (ic(4), ATO[1]), 'ato-3': (ic(7), ATO[2]), 'ato-4': (ic(10), ATO[3]),
      'cacador': (g(pr(-7,-42,14,44,CA4)+pr(-22,-4,44,28,CR), 0, 6, 1, 38)+Ec(-16,-18,9,9,TE), ATO[1]), 'provas': (Pc([(-34,2,1),(-22,-10,1),(-9,4,1),(23,-28,1),(35,-16,1),(-9,29,1)], OC, 3.4, 3), ATO[0]),
      'transferir': (q(-20,8,34,34,CR)+Pc([(-6,-4,1),(12,-22,1),(4,-30,1),(34,-34,1),(30,-4,1),(22,-12,1),(4,6,1)], TE, 3, 3), ATO[2]), 'calibrado': (ic(9), ATO[1]), 'revisao': (''.join(g(Pc([(-7,-39),(11,-37),(24,-27),(15,-16),(4,-23),(-6,-24)], [OC,CR,TE][i], 3)+Pc([(20,-34,1),(34,-16,1),(10,-12,1)], [OC,CR,TE][i], 2.4, 2), 0, 0, 1, i*120) for i in range(3)), ATO[2]),
      'sequencia': (''.join(Pc([(x,26),(x-13,10),(x-9,-8),(x,-26-d,1),(x+9,-8),(x+13,10)], c, 3)+Pc([(x,20),(x-5,10),(x,-6,1),(x+5,10)], CR, 2) for x, d, c in ((-24,0,TE),(0,10,OC),(24,0,TE))), ATO[3]), 'projeto': (estrela(TE, OC, 12, 46), ATO[0]), 'oficina': (''.join(Ec(-22+22*i, -22+22*j, 9, 9, [TE,OC,CR,VA,AZ][(i*2+j) % 5], 2.6) for i in range(3) for j in range(3)), ATO[3])}
    for k, (p, c) in S.items(): medalha('selos/'+k, p, c)
def mesa():
    q = pr
    def um(nome, pc, s=''): r_, al = mosaico(160, 160, s, pc, 5, 2, 5, voltas=7); sai(r_, 'mesa/'+nome, al, 86)
    um('oficina', q(18,112,124,16,CA4)+q(18,28,16,90,CA4)+q(126,28,16,90,CA4)+q(18,22,124,14,CA4)+''.join(Ec(50+i*20, 52+j*20, 9, 9, [TE,OC,CR,VA,AZ][(i*3+j*2) % 5], 2.4) for i in range(4) for j in range(3))+q(40,130,80,10,CA3))
    um('revisao', g(selo_volta(), 80, 80, 1.5)); um('diario', Cn([(28,26,1),(132,26,1),(132,138,1),(28,138,1)], 3, 2)+q(28,26,14,112,CA3)+''.join(Lx([(56,56+i*17),(112-(i % 2)*18,56+i*17)], CA3, 4.4, n=2) for i in range(4))+Pc([(100,26,1),(116,26,1),(116,66,1),(108,56,1),(100,66,1)], TE, 2.6, 2), ret(28,26,104,112,AZ)+ret(46,36,78,92,CR))
    um('conquistas', g(flor(0, 0, 50, TE, OC, 10)[1], 80, 62)+Pc([(52,96,1),(76,106,1),(66,146,1),(56,134,1),(42,138,1)], AZ, 3, 2)+Pc([(108,96,1),(84,106,1),(94,146,1),(104,134,1),(118,138,1)], AZ, 3, 2)); um('ja-sei', g(Pc([(-10,64,1),(10,64,1),(10,-56,1),(-10,-56,1)], CA2, 3, 2)+Pc([(-46,-48,1),(40,-48,1),(58,-32,1),(40,-16,1),(-46,-16,1)], OC, 3, 2)+Pc([(46,-6,1),(-38,-6,1),(-56,10,1),(-38,26,1),(46,26,1)], VA, 3, 2), 80, 84))
    PG = [(22,30,1),(138,30,1),(138,122,1),(22,122,1)]; um('certificado', Cn(PG, 3, 3)+''.join(Lx([(40+(i == 0)*14,52+i*16),(120-(i == 0)*14,52+i*16)], CA3, 4.4, n=2) for i in range(3))+Pc([(96,116,1),(108,122,1),(104,150,1),(97,142,1),(88,148,1)], TE, 2.6, 2)+Pc([(108,122,1),(120,116,1),(128,148,1),(119,142,1),(112,150,1)], TE, 2.6, 2)+g(flor(0, 0, 22, OC, TE, 8)[1], 108, 108), F(PG, '#d9c9a6', n=3)+ret(30, 38, 100, 76, CR))
    # a mesa vazia é um pedaço do mercado: parede, piso, toldo e as peças por cima
    V, J = vaso(150, 158, 1.05), jarro(232, 158, 1.05); s = ret(0, 0, 380, 200, '#8fc0b2')+''.join(ret(i*56, 0, 28, 200, '#9fcbbd') for i in range(7))+ret(0, 196, 380, 64, '#dcc59a')+ret(0, 196, 380, 9, TE)
    s += ret(64, 160, 252, 14, CA4)+ret(82, 174, 18, 62, CA2)+ret(280, 174, 18, 62, CA2)+ret(100, 190, 180, 8, CA2); T = toldo(0, 0, 380, 9, TE, 34)
    r_, al = mosaico(380, 260, s+V[0]+J[0]+T[0], ''.join(Cn(q, 2.2, 2) for q in ([(64,160,1),(316,160,1),(316,174,1),(64,174,1)], [(82,174,1),(100,174,1),(100,236,1),(82,236,1)], [(280,174,1),(298,174,1),(298,236,1),(280,236,1)]))+V[1]+J[1]+T[1]+''.join(Ec(268+i*13, 154-(i % 2)*2, 6, 6, [OC,AZ,CR][i], 2) for i in range(3)), 5.2, 2, 5, voltas=7); sai(r_, 'mesa/bancada', al, 82, (760, 520))
def selo_volta(): return ''.join(g(Pc([(-7,-39),(11,-37),(24,-27),(15,-16),(4,-23),(-6,-24)], [OC,AZ,TE][i], 3)+Pc([(20,-34,1),(34,-16,1),(10,-12,1)], [OC,AZ,TE][i], 2.4, 2), 0, 0, 1, i*120) for i in range(3))
def piso():
    w, h = 1240, 620
    for q in range(4):
        cx, cy = w/2, h/2; c = [('#d9c49c','#e8dabb','#c6a876'), ('#c98f72','#dba98d','#b97a5c'), ('#7f9db3','#9db5c6','#6687a0'), ('#8fbcae','#a8d0c2','#6fa596')][q]; s = ret(0, 0, w, h, c[0]); m = math.hypot(w, h)/2
        if q == 0: s += ''.join(anel(cx, cy, r, k, 24) for r, k in zip(range(int(m), 20, -50), [c[1], c[2]]*12))
        if q == 1: s += ''.join(Lx([(x-44+i*88, j*92-20, 1), (x+i*88, j*92+26, 1), (x+44+i*88, j*92-20, 1)], c[1+j % 2], 26, n=2) for x in (0,) for j in range(8) for i in range(16))
        if q == 2: s += ''.join(F([(cx,cy,1),(cx+m*1.1*math.cos(a),cy+m*1.1*math.sin(a),1),(cx+m*1.1*math.cos(a+.131),cy+m*1.1*math.sin(a+.131),1)], c[1+i % 2], n=2) for i, a in enumerate(np.arange(0, 6.28, .2618)))
        if q == 3: s += ''.join(ret(i*104, j*104, 104, 104, c[1+(i+j) % 2])+g(F([(0,-30,1),(30,0,1),(0,30,1),(-30,0,1)], c[0], n=2), i*104+52, j*104+52) for i in range(12) for j in range(6))
        P = ''
        if q == 2: s += anel(cx, cy, 78, '#5f7f98', 12)+el(cx, cy, 72, 72, '#dfe7ea'); a_, P = flor(cx, cy, 66, '#7f9db3', '#b9cfdc', 10, '#dfe7ea', 1); s += a_
        r_, _ = mosaico(w, h, s, P, 9, 1.3, 40+q, voltas=7); sai(r_, f'piso-{q+1}', None, 60)
def feira():
    w, h = 2200, 900; s = ret(-20, -1100, w+40, h+1100, '#86bdae'); p = ''; L = []
    for i, (x, y, a, b) in enumerate(((-20,470,120,200),(96,430,92,240),(196,486,130,184),(330,440,96,230),(440,478,140,192),(590,500,104,170),(700,436,110,234),(820,486,126,184),(950,462,96,208),(1056,492,140,178),(1640,480,110,190),(1750,436,96,234),(1850,486,130,184),(1984,448,104,222),(2092,480,130,190))): L.append(casa(x, y, a, b, ['#ead9ae','#d8b98a','#e6e0c8'][i % 3], [TE,'#7d5a44','#b8783f'][(i*2) % 3], 2))
    L += [sol(1500, 250, 70)]; n = 28; l = w/n
    ch = ret(0, 668, w, 240, '#dcc59a')+ret(0, 668, w, 15, TE)+''.join(el(1290, 800, r, r*.3, c) for r, c in ((330,'#c9ab78'),(300,'#efe4c9'),(262,VAE)))
    L += [(ch, flor(1290, 800, 240, TE, OC, 12, CR, .3, (2,))[1])]
    # a banca da Dona Suri, à direita, com os produtos
    L += [(ret(1740, 360, 14, 330, CA3)+ret(2126, 360, 14, 330, CA3), ''), (ret(1716, 600, 448, 150, CA)+ret(1732, 626, 416, 104, CA3), pr(1704, 584, 472, 24, CA4)+''.join(Ec(1770+i*56, 678, 16, 16, [TE,CR,OC,VA][i % 4], 3) for i in range(7))), tapete(1770, 470, 140, 92), vaso(1962, 584, 1.35), toldo(1700, 330, 480, 8, TE, 66)]
    L += [jarro(2080, 584, 1.2, '#c9663f')]
    L += [cola(suri(), 1494, 420, .86), cola(cagado(), 380, 652, .78), cola(livro(AZ), 690, 824, 1), cola(livro(TE), 696, 795, .95)]
    r_, _ = mosaico(w, h, *soma((s, p), *L, toldo(0, 0, w, n, TE, 84)), 8, 1.25, 3, voltas=8); sai(r_, 'feira', None, 70)
    r_, _ = mosaico(1560, 2088, *soma((s, p), *L), 8, 1.25, 3, vb='640 -1188 1560 2088', voltas=5); sai(r_, 'feira-cel', None, 66, (1520, 2034))
    r_, al = mosaico(w, 84, *toldo(0, 0, w, n, TE, 84), 8, 1.25, 3, voltas=6); sai(r_, 'toldo', al, 76)
def logo():
    a, w1 = letras('Pangolin', 210, CA3, 0, 0, 9); b, w2 = letras('.db', 210, TE, 0, 0, 9); w, h = int(w1+w2+64), 290
    s = f'<g transform="translate(26 205)">{a}<g transform="translate({w1} 0)">{b}</g></g>'; r_, al = assenta(raster(w, h, s, 1.5), 12, 3, 9, .8)
    fl = raster(w, h, s, 1.5)[..., 3] > .5; D = nd.distance_transform_edt(~fl); aro = suave(11, 9, D); cim = liso(*D.shape, '#efe6d2', 3); sb = nd.shift(nd.gaussian_filter((D < 9).astype(np.float32), 4), (5, 3)); rgb = mistura(cim.astype(np.float32), r_, al); A = np.maximum(aro, 0); rgb = mistura(np.broadcast_to(hexa('#4a382c'), rgb.shape).astype(np.float32), rgb, A); im = np.maximum(A, sb*.45)
    ys, xs = np.nonzero(im > .05); k = slice(ys.min(), ys.max()+1), slice(xs.min(), xs.max()+1); sai(rgb[k], 'logo', im[k], 88); print('logo', im[k].shape[::-1])
def faixa():  # a tira de mosaico do rodapé, que se repete sem emenda: 24 pedras de 20
    r = np.random.default_rng(4); p = ''; T = [[TE,'#a9482f'],[CR,'#e6d6b2'],[VAE,'#356e64']]
    for j in range(3):
        for i in range(24): c = T[j][(i*7+j) % 2] if j != 1 or i % 6 not in (2, 3) else OC; dx, dy = r.uniform(-1.2, 1.2, 2) if 0 < i < 23 else (0, 0); p += Pc([(i*20+dx,j*20+dy,1),(i*20+20,j*20,1),(i*20+20+dx*.4,j*20+20,1),(i*20,j*20+20-dy*.4,1)], c, 3, 2)
    base = np.ones((120, 960, 3), np.float32)*hexa('#4a382c'); rgb, _ = embute(base, np.ones((120, 960), np.float32), raster(480, 60, p, 2), 17, 3); sai(rgb, 'faixa', None, 86)
def projeto():  # a praça nova aberta
    s, p = c12(); r_, _ = mosaico(W, H, s, p, 5.2, 2, 50); sai(r_, 'projeto', None, 76)
def redes():
    f = np.asarray(Image.open(IMG/'feira.webp').convert('RGB')); print(f.shape); im = Image.open(IMG/'feira.webp').convert('RGB'); im = im.crop((1100, 140, 2750, 1006)).resize((1200, 630), Image.LANCZOS) if im.width > 2700 else im.resize((1200, 630)); b = Image.open(IMG/'pangolin-feliz.webp').convert('RGBA'); b.thumbnail((640, 640)); im.paste(b, (560, 232), b)
    lg = Image.open(IMG/'logo.webp').convert('RGBA'); placa = Image.fromarray((np.clip(liso(250, 620, '#f7f3ea', 4), 0, 1)*255).astype(np.uint8)); im.paste(Image.new('RGB', (636, 266), '#4a382c'), (28, 42)); im.paste(placa, (36, 50)); lg.thumbnail((560, 150)); im.paste(lg, (64, 74), lg)
    from PIL import ImageDraw, ImageFont; t = '/tmp/marc.ttf'; ft = TTFont(FONTE); ft.flavor = None; ft.save(t); d_ = ImageDraw.Draw(im); d_.text((68, 226), 'Um jogo grátis para aprender NoSQL', font=ImageFont.truetype(t, 33), fill='#26211d'); im.save(IMG/'og.jpg', quality=86)
    s, p = pangolim(); r_, al = mosaico(300, 300, ret(20, 140, 256, 256, '#1f5750')+s, p, 9, 2, 4, vb='26 158 214 214'); i = Image.fromarray((r_*255).astype(np.uint8))
    for n, k in (('apple-touch-icon', 180), ('icon-192', 192), ('icon-512', 512), ('favicon-32', 32)): i.resize((k, k), Image.LANCZOS).save(IMG/f'{n}.png')
T_ = [bichos, retratos, molduras, selos, mesa, piso, feira, logo, faixa, projeto]
def roda(n): globals()[n](); return n
if __name__ == '__main__':
    so = sys.argv[1:] or [f.__name__ for f in T_]
    with ProcessPoolExecutor(3) as ex:
        for n in ex.map(roda, [x for x in so if x != 'redes']): print(n, flush=True)
    if 'redes' in so or not sys.argv[1:]: redes()
