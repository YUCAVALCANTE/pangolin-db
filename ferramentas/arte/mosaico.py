"""Mosaico de pedrinhas: cada peça segue a direção da borda mais próxima da figura."""
from kit import *; from traco import *
def assenta(flat, lado=13, seed=1, voltas=12, forca=1., partes=False):
    """flat RGBA -> pedras. lado em pixels da imagem final."""
    r = np.random.default_rng(seed); H, W = flat.shape[:2]; f = 2 if lado >= 14 else 1; img = flat[::f, ::f]; h, w = img.shape[:2]; L = lado/f
    cod = (np.round(img[..., 0]*31)*1024+np.round(img[..., 1]*31)*32+np.round(img[..., 2]*31)).astype(np.int32); cod[img[..., 3] < .5] = -1
    cod = nd.median_filter(cod, 3) if L > 6 else cod
    borda = (nd.maximum_filter(cod, 3) != nd.minimum_filter(cod, 3)); D = nd.distance_transform_edt(~borda).astype(np.float32)
    Ds = nd.gaussian_filter(np.minimum(D, L*7), L*.45); gy, gx = np.gradient(Ds)
    # direção média (ângulo dobrado, para não haver sentido)
    c2 = nd.gaussian_filter(gx*gx-gy*gy, L*.8)+1e-5; s2 = nd.gaussian_filter(2*gx*gy, L*.8); ang = .5*np.arctan2(s2, c2)
    n = int((cod >= 0).sum()/(L*L*1.02)); yy, xx = np.nonzero(cod >= 0); k = r.choice(len(yy), min(n, len(yy)), replace=False); P = np.stack([yy[k], xx[k]], 1).astype(np.float32)
    pix = np.stack([yy, xx], 1).astype(np.float32); cp = cod[yy, xx]; peso = np.where(borda[yy, xx], .05, 1.)
    def dono(P, q, cq, K=7):
        iy = np.clip(P[:, 0].astype(int), 0, h-1); ix = np.clip(P[:, 1].astype(int), 0, w-1); a = ang[iy, ix]; cc = cod[iy, ix]
        _, nb = cKDTree(P).query(q, k=K, workers=-1); dy = q[:, None, 0]-P[nb, 0]; dx = q[:, None, 1]-P[nb, 1]; u = np.abs(dx*np.cos(a[nb])+dy*np.sin(a[nb])); v = np.abs(-dx*np.sin(a[nb])+dy*np.cos(a[nb]))
        dd = np.maximum(u, v)+.12*(u+v)+(cc[nb] != cq[:, None])*L*3; o = np.argsort(dd, 1)[:, :2]; l = np.arange(len(q)); return nb[l, o[:, 0]], dd[l, o[:, 0]], dd[l, o[:, 1]], a, cc
    for _ in range(voltas):
        i, d1, _, _, _ = dono(P, pix, cp, 6); m = np.bincount(i, peso, len(P)); P2 = np.stack([np.bincount(i, pix[:, j]*peso, len(P))/np.maximum(m, 1e-6) for j in (0, 1)], 1).astype(np.float32); P = np.where(m[:, None] > 0, P2, P)
    # imagem final em tamanho cheio
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32); q = np.stack([Y.ravel()/f, X.ravel()/f], 1); cg = cod[np.clip(q[:, 0].astype(int), 0, h-1), np.clip(q[:, 1].astype(int), 0, w-1)]
    q[:, 0] += (ruido((H, W), lado*.6, seed+2, 2).ravel()-.5)*L*.16; q[:, 1] += (ruido((H, W), lado*.6, seed+3, 2).ravel()-.5)*L*.16
    i, d1, d2, a, cc = dono(P, q, cg); d1 = (d1*f).reshape(H, W); d2 = (d2*f).reshape(H, W); I = i.reshape(H, W); fora = (cg < 0).reshape(H, W)
    vao = np.minimum((d2-d1)*.5, lado*(.66+.0)-d1+lado*.06); junta = max(1.1, lado*.075); pedra = suave(junta*.55, junta*1.35, vao)*(~fora)
    # cor da pedra: a do desenho, com variação de lote; às vezes uma peça foge do tom
    iy = np.clip(P[:, 0].astype(int), 0, h-1); ix = np.clip(P[:, 1].astype(int), 0, w-1); cor = img[iy, ix, :3].copy(); N = len(P)
    cor *= (1+r.normal(0, .085*forca, (N, 1))+r.normal(0, .022*forca, (N, 3))); foge = r.random(N) < .07; cor[foge] = cor[foge]*.62+.38*r.choice([.35, .92], (foge.sum(), 1))*np.array([1, .95, .86]); cor = np.clip(cor, .03, 1).astype(np.float32)
    inc = r.normal(0, .075, (N, 2)).astype(np.float32); alt = np.clip(vao/(lado*.2), 0, 1); alt = alt*(2-alt); ny, nx = np.gradient(nd.gaussian_filter(alt, .8)); luz = (nx*.7+ny*.95)*lado*.16+inc[I, 0]+inc[I, 1]
    veio = (ruido((H, W), lado*.5, seed+5, 3)-.5)*.13; pt = cor[I]*(1+luz+veio)[..., None]
    rej = np.array([.80, .755, .67], np.float32)*(1+(ruido((H, W), 3.5, seed+6, 2)-.5)*.2+(ruido((H, W), 90, seed+8, 3)-.5)*.12)[..., None]
    sb = nd.shift(nd.gaussian_filter(pedra, lado*.07), (lado*.12, lado*.09), order=1); rej = rej*(1-.42*sb[..., None])
    if partes: return np.clip(rej, 0, 1).astype(np.float32), np.clip(pt, 0, 1), pedra, I, P*f
    rgb = mistura(rej.astype(np.float32), pt, pedra); alfa = suave(.3, .7, nd.gaussian_filter((~fora).astype(np.float32), .9)); return np.clip(rgb, 0, 1), alfa
VAO = '#ff00ff'
def Pc(pts, c, w=3.4, n=14): return F(pts, c, f'stroke="{VAO}" stroke-width="{w}" stroke-linejoin="round"', n)
def Ec(x, y, a, b, c, w=2.6, r=0): return el(x, y, a, b, c, r, f'stroke="{VAO}" stroke-width="{w}"')
def embute(rgb, alfa, pecas, lado, seed=5, rej='#4a382c'):
    """Peças inteiras, cortadas na forma: escamas, olhos, ícones. O traço magenta é o vão do rejunte."""
    k = (pecas[..., 0] > .6) & (pecas[..., 1] < .35) & (pecas[..., 2] > .6); a = (pecas[..., 3] > .5) & (pecas[..., :3].max(-1) > .035); m = a & ~k
    lab, n = nd.label(nd.binary_opening(m, iterations=1)); r = np.random.default_rng(seed); H, W = m.shape
    _, (iy, ix) = nd.distance_transform_edt(lab == 0, return_indices=True); lab2 = np.where(m, lab[iy, ix], 0)
    cor = pecas[..., :3].copy(); v = 1+r.normal(0, .07, n+1).astype(np.float32); D = nd.distance_transform_edt(lab2 > 0).astype(np.float32); b = np.clip(D/(lado*.32), 0, 1); b = b*(2-b); gy, gx = np.gradient(nd.gaussian_filter(b, 1)); inc = r.normal(0, .05, n+1)
    luz = (gx*.7+gy*.95)*lado*.3; ve = (ruido((H, W), lado*1.6, seed, 4)-.5)*.2+(ruido((H, W), 3, seed+1, 2)-.5)*.05
    p = np.clip(cor*(v[lab2]*(1+luz+ve+inc[lab2]))[..., None], 0, 1); p = np.where(k[..., None], hexa(rej), p)
    ma = suave(.25, .75, nd.gaussian_filter((lab2 > 0).astype(np.float32), .7)); cam = suave(.2, .7, nd.gaussian_filter(a.astype(np.float32), .8))
    g_ = hexa(rej)*(1+(ruido((H, W), 4, seed+2, 2)-.5)*.3)[..., None]; rgb = mistura(rgb, g_.astype(np.float32), cam); rgb = mistura(rgb, p, ma); return np.clip(rgb, 0, 1), np.maximum(alfa, cam)
def mosaico(w, h, chao, pecas='', lado=8, esc=2, seed=1, vb=None, rej='#4a382c', forca=1., voltas=10):
    r, a = assenta(raster(w, h, chao, esc, vb), lado*esc, seed, voltas, forca) if chao else (np.zeros((round(h*esc), round(w*esc), 3), np.float32), np.zeros((round(h*esc), round(w*esc)), np.float32))
    return embute(r, a, raster(w, h, pecas, esc, vb), lado*esc, seed+3, rej) if pecas else (r, a)

def estados(w, h, chao, pecas, lado=6.5, esc=2, seed=1, ordem=None):
    """A mesma cena em três tempos: só o risco no cimento, metade das pedras e o mosaico inteiro. ordem(x, y) 0..1 diz quem entra primeiro."""
    L = lado*esc; fl = raster(w, h, chao, esc); H, W = fl.shape[:2]; rej, pt, pedra, I, P = assenta(fl, L, seed, 9, 1., True)
    cheio = mistura(rej, pt, pedra); alfa = np.ones((H, W), np.float32); pc = raster(w, h, pecas, esc); inteiro, _ = embute(cheio, alfa, pc, L, seed+3)
    # o risco: a borda de cada cor do desenho, aberta com ponta no cimento fresco
    def borda(a): c = (np.round(a[..., 0]*31)*1024+np.round(a[..., 1]*31)*32+np.round(a[..., 2]*31)).astype(np.int32); c[a[..., 3] < .5] = -1; c = nd.median_filter(c, 5); return nd.maximum_filter(c, 3) != nd.minimum_filter(c, 3)
    vao = (pc[..., 0] > .6) & (pc[..., 1] < .35) & (pc[..., 2] > .6); r_ = borda(fl) | nd.binary_erosion(vao, iterations=2); r_ = nd.gaussian_filter(r_.astype(np.float32), 1.5)*2.3; r_ = np.clip(r_*(.55+.6*ruido((H, W), 26, seed+9, 3)), 0, 1)
    cim = np.array([.815, .775, .70], np.float32)*(1+(ruido((H, W), 70, seed+4, 4)-.5)*.16+(ruido((H, W), 3, seed+6, 2)-.5)*.10)[..., None]; gy, gx = np.gradient(r_); luz = -(gx*.7+gy*.95)*.42
    vazio = np.clip(cim*(1+luz)[..., None]*(1-.30*r_)[..., None], 0, 1)
    n = len(P); px, py = P[:, 1]/W, P[:, 0]/H; o = (ordem or (lambda x, y: (.62*(1-y)+.38*x+.05*np.sin(x*9)+.03*np.sin(x*23+y*7))))(px, py); rn = np.random.default_rng(seed); o = o+rn.normal(0, .022, n); corte = np.quantile(o, .55); tem = (o < corte)[I]; tem = nd.median_filter(tem.astype(np.uint8), 3).astype(np.float32)
    # peças inteiras: entram ou ficam de fora por inteiro
    m = (pc[..., 3] > .5) & ~vao; lb, k = nd.label(nd.binary_opening(m, iterations=1)); 
    sb = nd.shift(nd.gaussian_filter(tem*np.maximum(pedra, .5), L*.10), (L*.16, L*.12), order=1); base = vazio*(1-.34*sb*(1-tem))[..., None]; meio = mistura(base, inteiro, nd.gaussian_filter(tem, .7))
    if k:
        md = nd.mean(tem, lb, np.arange(1, k+1)); en = np.r_[0, (np.array(md) > .5)].astype(np.float32); _, (iy, ix) = nd.distance_transform_edt(lb == 0, return_indices=True); perto = nd.distance_transform_edt(lb == 0) < L*.22; dona = en[lb[iy, ix]]
        meio = np.where((perto & (pc[..., 3] > .5))[..., None], np.where(dona[..., None] > .5, inteiro, vazio), meio)
    return vazio, meio, inteiro
