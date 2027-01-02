"""As doze cenas do piso do mercado, 620 x 446. Cada função devolve (chão, peças): o chão vira pedrinhas; as peças são cortadas inteiras."""
from bichos import *
W, H = 620, 446
CE, CE2, CE3, NO, MAR, FO = '#8fc0b2', '#d9c49c', '#e0b48c', '#37526b', '#5d93a8', '#5f7d4c'
def ret(x, y, w, h, c): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'
def pr(x, y, w, h, c, r=0, v=2.8): return g(Pc([(-w/2,-h/2,1),(w/2,-h/2,1),(w/2,h/2,1),(-w/2,h/2,1)], c, v, 2), x+w/2, y+h/2, 1, r)
def soma(*L): return ''.join(l[0] for l in L), ''.join(l[1] for l in L)
import re
def cola(f, x, y, e=1, ex=None):
    """Põe uma figura por cima: onde o chão dela passa, as peças de trás somem."""
    fura = re.sub(r'(fill|stroke)="#[0-9a-f]+"', r'\1="#010203"', f[0]); return junta((f[0], fura+f[1]), x=x, y=y, e=e, ex=ex)
def casa(x, y, w, h, c='#ead9ae', t='#a65a3c', j=2):
    s = ret(x, y, w, h, c)+F([(x-8,y+2,1),(x+w/2,y-h*.32,1),(x+w+8,y+2,1)], t, n=2)
    for i in range(j): xx = x+w*(i+.5)/j; s += F([(xx-8,y+h*.52,1),(xx-8,y+h*.30),(xx,y+h*.20),(xx+8,y+h*.30),(xx+8,y+h*.52,1)], '#3f6f66')
    return s, ''
def toldo(x, y, w, n=6, c=TE, h=46):
    l = w/n; return ''.join(F([(x+i*l,y,1),(x+(i+1)*l,y,1),(x+(i+1)*l,y+h*.72,1),(x+(i+.78)*l,y+h*.94),(x+(i+.5)*l,y+h),(x+(i+.22)*l,y+h*.94),(x+i*l,y+h*.72,1)], c if i % 2 == 0 else CR, n=6) for i in range(n)), ''.join(Ec(x+i*l, y+h*.72, 4.5, 4.5, OC, 2) for i in range(n+1))
def vaso(x, y, e=1, c=AZ, c2=CR):
    C = [(-16,-62,1),(16,-62,1),(12,-48),(28,-28),(26,-8),(14,0,1),(-14,0,1),(-26,-8),(-28,-28),(-12,-48)]
    B = [(-27,-32),(0,-27),(27,-32),(28,-18),(0,-12),(-28,-18)]; return g(F(C, c)+F(B, c2), x, y, e), g(F(C, '#010203')+Cn(C, 2.6)+pr(-17,-67,34,8,c)+''.join(g(Pc([(0,-5,1),(5,0,1),(0,5,1),(-5,0,1)], TE if c != TE else OC, 1.6, 2), -16+i*16, -21+abs(i-1)*-3) for i in range(3)), x, y, e)
def jarro(x, y, e=1, c=TE):
    C = [(-12,-66,1),(-22,-60,1),(-13,-48),(-24,-26),(-22,-8),(-12,0,1),(12,0,1),(22,-8),(24,-26),(13,-48),(14,-66,1)]; B = [(-24,-32),(0,-27),(24,-32),(24,-18),(0,-13),(-24,-18)]
    return g(F(C, c)+F(B, OC), x, y, e), g(Lx([(18,-52),(36,-44),(34,-26),(20,-20)], CA3, 8)+F(C, '#010203')+Cn(C, 2.6)+''.join(g(Pc([(0,-5,1),(5,0,1),(0,5,1),(-5,0,1)], CR, 1.6, 2), -14+i*14, -22+abs(i-1)*-3) for i in range(3)), x, y, e)
def sino(x, y, e=1, badalo=False): return '', g((Ec(0,2,6,6,CA3) if badalo else '')+Pc([(-24,0,1),(-18,-12),(-15,-34),(0,-46),(15,-34),(18,-12),(24,0,1)], OC, 3)+Ec(0,-50,5,5,CA2), x, y, e)
def tapete(x, y, w, h, c=TE, c2=OC, c3=CR):
    p = pr(x, y, w, h, c)+pr(x+8, y+8, w-16, h-16, c3)+pr(x+15, y+15, w-30, h-30, c)
    p += ''.join(g(Pc([(0,-11,1),(10,0,1),(0,11,1),(-10,0,1)], [c2,AZ][i % 2], 2.4, 2), x+w*(i+1)/4, y+h/2, min(1, h/56)) for i in range(3))
    return '', p+''.join(pr(x+4+i*(w-8)/7-3, y+h, 6, 9, c2, v=1.8) for i in range(8))
def banca(x, y, w, c=CA, n=7): return ret(x, y+14, w, 74, c)+ret(x+10, y+30, w-20, 44, CA3), pr(x-8, y, w+16, 16, CA4)+''.join(Ec(x+w*(i+.5)/n, y+52, 9, 9, [TE,CR,OC,VA][i % 4], 2.6) for i in range(n))
def flor(x, y, r, c1=TE, c2=OC, n=8, m=CR, ach=1, falta=()):
    p = ''
    for i in range(n):
        if i in falta: continue
        p += f'<g transform="translate({x} {y}) scale(1 {ach})">'+g(Pc([(0,-r*.28,1),(r*.2,-r*.62),(0,-r,1),(-r*.2,-r*.62)], [c1, c2][i % 2], 2.8), 0, 0, 1, i*360/n)+'</g>'
    return '', p+Ec(x, y, r*.22, r*.22*ach, m)
def sol(x, y, r=34): return el(x, y, r, r, OC), ''
def chao(y, c='#dcc59a', f=TE): return ret(0, y, W, H-y, c)+ret(0, y, W, 9, f), ''
def placa_preco(x, y, t, c=CR, r=0):
    return '', g(Pc([(-26,-15,1),(20,-15,1),(32,0,1),(20,15,1),(-26,15,1)], c, 2.8, 2)+el(20,0,3.4,3.4,PR)+t, x, y, 1, r)
def riscos(n, c=CA3, w=3.4): return ''.join(Lx([(-19,-7+i*7),(6-(i%2)*7,-7+i*7)], c, w, n=2) for i in range(n))
def c1():  # três produtos que não têm os mesmos campos
    f = ret(0, 0, W, 332, CE)+''.join(ret(i*62, 0, 31, 332, '#9fcbbd') for i in range(10)); return soma((f, ''), chao(330, '#cdae7c'), toldo(0, 0, W, 8), banca(70, 258, 480), tapete(96, 158, 148, 92), vaso(330, 258, 1.5), sino(462, 256, 1.5), placa_preco(170, 292, riscos(3)), placa_preco(330, 292, riscos(2)), placa_preco(462, 292, riscos(1)), cola(pangolim(OC, 'normal', cena=True), 388, 268, .33))
def c2():  # a bandeja em que o preço é ora número, ora texto
    s = ret(0, 0, W, H, CE2)+''.join(anel(310, 223, r, '#e8d8b4', 20) for r in (300, 220, 140)); p = ''
    s += ret(60, 74, 500, 300, CA3); p += pr(48, 62, 524, 20, CA4)+pr(48, 364, 524, 20, CA4)+pr(48, 82, 18, 282, CA4)+pr(554, 82, 18, 282, CA4)+''.join(pr(66+i*163-3+163-6, 82, 10, 282, CA2) for i in range(2))+pr(66, 220, 488, 10, CA2)
    K = [TE, AZ, OC, VA, CR, '#8a5a78']; q = ''
    for k in range(6):
        cx, cy = 66+163*(k % 3)+80, 82+138*(k//3)+68
        if k == 4: q += Pc([(cx-50,cy-26),(cx-10,cy-40),(cx+44,cy-28),(cx+52,cy+14),(cx+18,cy+38),(cx-38,cy+30)], '#8d8577', 3.4)+''.join(Lx([(cx-28,cy-12+i*13),(cx+28-i*9,cy-12+i*13)], CR, 4.4, n=2) for i in range(3)); continue
        for j, (dx, dy) in enumerate([(-44,-26),(-10,-32),(28,-24),(-32,8),(4,4),(40,10),(-10,36),(26,36)]): q += g(Pc([(-15,-12),(2,-16),(16,-9),(14,10),(-3,14),(-16,8)], K[k], 2.6), cx+dx, cy+dy, 1, (j*47+k*31) % 360)
    return soma((s, p+q), cola(suri(), 604, 218, .54, -.54))
def c3():  # encaixe: o pedido junta as peças; a peça de fora tem endereço
    s = ret(0, 0, W, H, '#8fbcae')+''.join(Lx([(x,y,1),(x+40,y+34,1),(x+80,y,1)], '#a8d0c2', 15, n=2) for y in range(-10, 460, 62) for x in range(-40, 640, 80))
    Q = [(-70,-70,1),(-16,-70,1),(-20,-50),(0,-40),(20,-50),(16,-70,1),(70,-70,1),(70,-16,1),(90,-20),(100,0),(90,20),(70,16,1),(70,70,1),(-70,70,1),(-70,18,1),(-50,20),(-40,0),(-50,-20),(-70,-18,1)]
    def q(x, y, c, c2): nonlocal s; s += g(F(Q, c)+F([(-56,-56,1),(56,-56,1),(56,56,1),(-56,56,1)], c2, n=2)+F([(-22,-72,1),(22,-72,1),(24,-50),(0,-34),(-24,-50)], c, n=6)+F([(-72,-22,1),(-50,-24),(-34,0),(-50,24),(-72,22,1)], c, n=6)+el(3, 2, 42, 42, c), x, y); return g(Cn(Q, 2.4), x, y)
    FU = '#8fbcae'; p = ''
    for x, y, c, c2 in ((148,168,TE,'#cf7355'),(290,168,OC,'#ecc987'),(484,134,AZ,'#6d93ae'),(148,310,'#d9c9a6',CR),(290,310,VAE,'#7cb5a6')): p += q(x, y, c, c2)
    for x, y, c in ((148,166,CR),(290,166,TE),(484,132,OC),(148,308,AZ),(290,308,CR)): p += flor(x+4, y, 32, c, c, 6, PR)[1]
    p += ''.join(Ec(x, y, 6, 6, CR, 2) for x, y in ((378,232),(398,229),(418,224),(438,217)))
    return soma((s, p), cola(pangolim(OC, 'normal', cena=True), 380, 264, .33))
def c4():  # o índice: gavetas com etiqueta, e só uma se abre
    s = ret(0, 0, W, 372, '#c98f72')+ret(0, 0, W, 372, '#cf9c80')+ret(168, 26, 420, 346, CA3); p = ''
    for j in range(5):
        for i in range(6):
            x, y = 182+i*66, 40+j*64; ab = (i, j) == (2, 2); p += pr(x-(8 if ab else 0), y-(4 if ab else 0), 60+(14 if ab else 0), 56+(10 if ab else 0), OC if ab else [CA2, CA4, '#93602f'][(i*2+j) % 3])+pr(x+15, y+10, 30, 15, CR if not ab else TE, v=2.2)+Ec(x+30, y+40, 5, 5, CA3 if not ab else PR, 2)
    return soma((s, p), chao(372), cola(suri('feliz'), 6, 92, .78), ('', Lx([(286,196),(262,206)], CR, 4)))
def c5():  # o bolso com prazo
    s = ret(0, 0, W, H, '#3d6480')+''.join(ret(x, 0, 3.5, H, '#4d7795') for x in range(20, 620, 40)); BO = [(150,120,1),(470,120,1),(464,312),(420,378),(310,404),(200,378),(156,312)]; BD = [(140,98,1),(480,98,1),(480,132,1),(140,132,1)]
    s += F(BO, '#5b86a8')+F([(176,132,1),(444,132,1),(440,304),(402,358),(310,380),(218,358),(180,304)], '#7ba2bf')+''.join(Lx([(x,166,1),(x+16,188,1),(x,210,1),(x+16,232,1),(x,254,1),(x+16,276,1),(x,298,1),(x+16,320,1)], '#5b86a8', 7, n=2) for x in (198, 226, 384, 412))+F(BD, '#a9c6d8', n=2); p = Cn(BO, 2.6)+Cn(BD, 2.6, 2)
    p += ''.join(pr(168+i*26, 139, 14, 5, CR, v=1.6) for i in range(11))+''.join(pr(x, 158+i*24, 5, 13, CR, v=1.6) for x in (166, 449) for i in range(7))
    p += tapete(176, 30, 104, 66, TE)[1]+sino(330, 98, 1.25)[1]
    V = vaso(412, 98, 1.12, VAE); s += V[0]; p += V[1]
    p += pr(262, 172, 96, 12, CA4)+pr(262, 318, 96, 12, CA4)+Pc([(272,186,1),(348,186,1),(344,216),(318,246),(318,258),(344,288),(348,316,1),(272,316,1),(276,288),(302,258),(302,246),(276,216)], '#d5e6e0', 3)+Pc([(284,210,1),(336,210,1),(326,226),(310,242,1),(294,226)], OC, 2)+Pc([(282,314,1),(338,314,1),(328,296),(310,284,1),(292,296)], OC, 2)+Lx([(310,246),(310,282)], OC, 4, n=2)
    for x, y, c in ((54,80,OC),(556,70,TE),(66,350,VA),(552,350,OC)): p += Ec(x, y, 22, 22, c)+Ec(x, y, 12, 12, CR)
    return s, p
def c6():  # prateleiras por balança e dia
    s = ret(0, 0, W, 360, '#8fbcae'); p = ''
    for c in range(3):
        x = 30+c*142; s += ret(x, 30, 126, 330, CA3); p += pr(x-5, 20, 136, 18, CA4)
        for l in range(4): p += pr(x-2, 108+l*80, 130, 12, CA2)+''.join(pr(x+8+i*22, 108+l*80-(44-(i*7+l*11+c*5) % 22), 17, (44-(i*7+l*11+c*5) % 22), [TE, OC, AZ, CR, VA][(c+l) % 5], v=2.2) for i in range(5-(1 if (c, l) == (1, 0) else 0)))
    p += pr(526, 120, 10, 210, CA2)+pr(496, 326, 70, 18, CA3)+pr(472, 118, 118, 10, CA4, -5)+Ec(531, 116, 10, 10, OC)
    for x, y in ((484, 129), (580, 119)): p += Lx([(x,y),(x-24,y+70)], CA3, 2.6, n=2)+Lx([(x,y),(x+20,y+70)], CA3, 2.6, n=2)+Pc([(x-32,y+70,1),(x+28,y+70,1),(x+16,y+88),(x-20,y+88)], OC, 2.6)
    p += Ec(472, 189, 12, 11, TE)+Ec(492, 187, 12, 12, AZ)+Ec(578, 179, 9, 9, CR); return soma((s, p), chao(360), cola(cagado(), 430, 318, .46))
def c7():  # casas ligadas por caminhos, vistas do alto
    s = ret(0, 0, W, H, '#dcc59a'); N = [(86,96),(250,62),(430,108),(556,214),(414,300),(232,212),(92,306),(262,384)]; A = [(0,1),(1,2),(2,3),(3,4),(4,5),(5,0),(5,6),(6,7),(7,4),(1,5),(2,4)]; p = ''; s += F([(-10,392),(120,380),(200,440),(210,460,1),(-10,460,1)], MAR)+F([(470,-10,1),(630,-10,1),(630,96),(560,70),(500,40)], MAR)
    for i, (a, b) in enumerate(A): s += Lx([N[a], ((N[a][0]+N[b][0])/2+(i % 3-1)*14, (N[a][1]+N[b][1])/2+(i % 2)*16-8), N[b]], '#b5482f' if (a, b) in ((0,1),(1,2),(2,3)) else '#a78a5c', 15)
    for i, (x, y) in enumerate(N): s += el(x, y, 42, 40, CA3)+el(x, y, 35, 33, [CR, CE, CR, OC, CE, CR, CE, OC][i]); p += g(Pc([(-16,16,1),(-16,-4,1),(0,-20,1),(16,-4,1),(16,16,1)], [TE, AZ, VAE, TE, AZ, CA2, TE, VAE][i], 2.8, 2)+pr(-5, 3, 10, 13, CR, v=2), x, y+2)
    return soma((s, p), cola(calau(False), 484, 304, .34))
def c8():  # vasos parecidos, um espelho
    s = ret(0, 0, W, 342, '#e3bd9d')+''.join(F([(310,330,1),(310+900*math.cos(a),330-900*math.sin(a),1),(310+900*math.cos(a+.13),330-900*math.sin(a+.13),1)], '#d3a07c', n=2) for a in np.arange(.06, 3.1, .262)); p = pr(40, 322, 540, 18, CA4)
    L = [jarro(108, 322, 1.35, TE), jarro(206, 322, 1.28, '#c9663f'), jarro(304, 322, 1.38, '#a9482f'), vaso(504, 322, 1.5, AZ)]; J = jarro(0, 0, 1.25, TE)
    s += el(409, 176, 84, 98, CA3)+el(409, 176, 78, 92, CA4)+el(409, 176, 66, 80, CA3)+el(409, 176, 62, 76, '#cfe3df')+g(J[0], 409, 226, 1, 0, -1); p += g(J[1], 409, 226, 1, 0, -1)
    return soma((s, ''), chao(340), ('', p), *L, ('', Lx([(108,206),(150,188),(206,206)], CR, 4)+Lx([(206,206),(250,186),(304,202)], CR, 4)), cola(pangolim(OC, 'normal', cena=True), 424, 322, .235))
def c9():  # três cidades e a notícia atrasada
    s = ret(0, 0, W, 300, '#7fb0a8')+ret(0, 300, W, 146, MAR)+''.join(Lx([(x,y),(x+26,y-9),(x+52,y),(x+78,y-9),(x+104,y)], '#7fb3c4', 7) for y in (330, 372, 414) for x in range(-20+(y % 3)*18, 640, 120)); L = [sol(560, 62)]
    for k, (x, e) in enumerate(((16, 1), (232, .86), (440, 1))):
        s += F([(x-22,330),(x+20,300),(x+90,292),(x+160,306),(x+190,334),(x+90,350)], '#c9ab78'); L += [casa(x+4, 232, 48, 70, '#e6e0c8', '#7d5a44', 1), casa(x+112, 240, 46, 64, '#d8b98a', '#b8783f', 1)]
        L += [(ret(x+56, 150+36*(k == 1), 52, 154-36*(k == 1), '#efe4c9')+F([(x+48,152+36*(k == 1),1),(x+82,104+36*(k == 1),1),(x+116,152+36*(k == 1),1)], [TE, AZ, VAE][k], n=2), pr(x+60, 192+14*(k == 1), 44, 9, CA2)), sino(x+82, 244, .62, True)]
        if k < 2: L.append(('', ''.join(Ec(x+156+i*17, 318+abs(i-2)*-5, 6, 5, CR, 2) for i in range(5 if k else 4))))
    return soma((s, ''), *L, cola(calau_voa(), 176, 14, .54))
def c10():  # placas com carga desigual
    s = ret(0, 0, W, 330, '#a9bfcd')+''.join(ret(i*62, j*62, 62, 62, '#8eabbd') for i in range(10) for j in range(6) if (i+j) % 2); p = ''; C_ = [TE, OC, VAE, CR, '#8a5a78']
    for k, (x, n, r) in enumerate(((30, 2, 0), (176, 13, 5), (322, 3, 0), (468, 2, 0))):
        y = 268+(8 if k == 1 else 0); q = Pc([(0,0,1),(122,0,1),(114,26),(8,26)], ['#d8cfbd','#c8b79a','#d8cfbd','#d8cfbd'][k], 3.6); 
        for i in range(n): a, b = i % 3, i//3; q += g(Pc([(-16,-13),(2,-17),(17,-10),(15,12),(-3,14),(-17,9)], C_[(i+k) % 5], 2.6), 26+a*35+(b % 2)*5, -16-b*29, 1, (i*53) % 50-25)
        p += g(q, x, y, 1, r)
    p += Lx([(236,300),(246,288),(238,278),(250,268)], PR, 4); return soma((s, ''), chao(290, '#b89a70', CA3), ('', p), cola(pangolim(TE, 'preocupa', cena=True), 330, 252, .37))
def c11():  # a rachadura e o rejunte
    s = ret(0, 0, W, H, '#dcc59a')+''.join(anel(400, 190, r, c, 22) for r, c in ((210,'#c9ab78'),(168,'#efe4c9'),(126,'#3f7f74'),(84,'#8fbcae'))); p = flor(400, 190, 104, TE, OC, 10)[1]
    R = [(640,392,1),(560,352,1),(520,362,1),(470,300,1),(430,296,1),(396,236,1),(352,226,1),(318,160,1),(276,148,1),(250,92,1),(206,70,1),(170,-10,1)]; s += Lx(R, PR, 15, n=2); p += Lx(R, PR, 11, n=2)+Lx(R[5:], '#e9dfc9', 8, n=2)
    p += g(pr(-9,-64,18,34,CA)+Lx([(0,-30),(0,-16)], '#77706a', 7, n=2)+Pc([(-20,-18,1),(20,-18,1),(0,34,1)], '#b9b4aa', 3, 2), 322, 226, 1, 38); l = livro(AZ); return soma((s, p), cola(cagado(), 14, 200, .78), cola(l, 480, 384, 1), cola(livro(TE), 486, 356, .95))
def c12():  # a praça inteira
    s = ret(0, 0, W, 190, CE)+ret(0, 190, W, 256, '#dcc59a'); L = [sol(84, 50, 30)]
    for i, (x, y, w, h) in enumerate(((0,112,80,82),(84,92,66,102),(154,120,84,74),(384,118,78,76),(466,90,64,104),(534,112,90,82))): L.append(casa(x, y, w, h, ['#ead9ae','#d8b98a','#e6e0c8'][i % 3], [TE,'#7d5a44','#b8783f'][i % 3], 2))
    s2 = ''.join(el(310, 322, r, r*.48, c) for r, c in ((262,CA3),(248,'#efe4c9'),(216,VAE),(150,'#8fbcae'))); p = flor(310, 322, 204, TE, OC, 12, CR, .48)[1]
    f = el(310, 318, 74, 30, CA3), Ec(310, 312, 66, 25, MAR)+pr(300, 226, 20, 80, CR)+Pc([(262,232),(310,246),(358,232),(344,214),(276,214)], CR, 3)+Lx([(310,214),(288,196),(272,226),(264,300)], '#cfe3df', 4.4)+Lx([(310,214),(332,196),(348,226),(356,300)], '#cfe3df', 4.4)+Lx([(310,214),(310,186)], '#cfe3df', 4.4)
    return soma((s, ''), *L, (s2, p), f, cola(suri('feliz'), 16, 214, .50), cola(cagado(), 462, 292, .42), cola(pangolim(TE, 'feliz', cena=True), 372, 128, .32), cola(calau(False), 150, 92, .34))
CENAS = [c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11, c12]
if __name__ == '__main__':
    import sys; from concurrent.futures import ProcessPoolExecutor
    for f in CENAS:
        s, p = f(); Image.fromarray((raster(W, H, s+p.replace(VAO, '#4a382c').replace('#010203', 'none'), 1)*255).astype(np.uint8)).save(f'/tmp/r-{f.__name__}.png')
    folha([f'/tmp/r-{f.__name__}.png' for f in CENAS], '/tmp/rascunho.png', 4, 480)
