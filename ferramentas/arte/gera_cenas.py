"""As doze cenas em três estados, e as versões pequenas. Uso: python3 gera_cenas.py [1 5 …]"""
import sys; from pathlib import Path; from concurrent.futures import ProcessPoolExecutor; from cenas import *
IMG = Path(__file__).resolve().parents[2]/'img'
def faz(n):
    s, p = CENAS[n-1]()
    for nome, x in zip(('sem', 'meio', 'pronto'), estados(W, H, s, p, 5.2, 2, 30+n)): grava(x, str(IMG/f'cena-{n:02d}-{nome}.webp'), None, 78, (1000, 720))
if __name__ == '__main__':
    with ProcessPoolExecutor(3) as ex: list(ex.map(faz, [int(a) for a in sys.argv[1:]] or range(1, 13)))
