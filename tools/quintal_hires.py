"""Quintal de Dona Zefa em 3x (2160x810): mesmo cenário e mesma luz de quintal_ilustrado.py, ampliado com Scale3x,
linhas afinadas e detalhe por material; também amplia a copa da mangueira e cada sprite do catálogo.
Saída em ../assets/hires/quintal/. Rodar de tools/ (depois de quintal_ilustrado.py, que deixa as folhas iluminadas)."""
import os, json, random
import numpy as np
from PIL import Image
import hires as HR
import quintal_art as Q, quintal_ilustrado as QI, interior as I, facade as F, estilo as E

for mod in (F, I, E, Q):
    for k, v in vars(mod).items():
        if isinstance(v, (list, tuple)) and len(v) >= 3 and all(isinstance(c, tuple) and len(c) == 3 for c in v):
            HR.registrar(k, v)
OUT = '../assets/hires/quintal/'; os.makedirs(OUT, exist_ok=True)
SRC = '../assets/quintal/'

def mat_por_cor(im):
    a = np.asarray(im.convert('RGBA')); m = np.zeros(a.shape[:2], np.int16)
    cores = {}
    for y, x in zip(*np.nonzero(a[..., 3])):
        k = tuple(int(t) for t in a[y, x, :3])
        if k not in cores:
            n = HR.material_da_cor(k)
            if n == 'outro':                                   # cor já iluminada: tenta de novo com tolerância maior
                best, bd = 'outro', 1e9
                for c, nm in HR.COR2MAT.items():
                    d = sum((c[i] - k[i]) ** 2 for i in range(3))
                    if d < bd: best, bd = nm, d
                n = best if bd < 1600 else 'outro'
            cores[k] = HR.mid(n)
        m[y, x] = cores[k]
    return m

def luz(im):
    """mesma luz de quintal_ilustrado (sol da frente-esquerda, sombra da mangueira) aplicada ao cenário-base"""
    px = im.load(); sph = QI.copa_esferas()
    from pxl import ramp
    SKY = ramp(200, 0.38, (0.58, 0.64, 0.70, 0.76, 0.82)); ceu = set(SKY) | {Q.SACK[3], Q.SACK[4]}
    f0y, f1y = Q.SY(0, 0), Q.SY(8, 0); xmin, xmax = Q.SX(17), min(Q.W, Q.SX(29))
    for y in range(Q.H):
        for x in range(Q.W):
            r, g, b, a = px[x, y]
            if (r, g, b) in ceu: continue
            X = (x - 24) / 24.0; sombra = False
            if xmin <= x < xmax:
                if f0y <= y < f1y: sombra = QI.na_sombra(X, (y - 124) / 16.0, 0.0, sph)
                elif Q.SY(0, 2.4) <= y < f0y and Q.SX(11) <= x < Q.SX(28): sombra = QI.na_sombra(X, 0.0, (124 - y) / 24.0, sph)
            E.gain(px, x, y, QI.SHADE if sombra else QI.LIT)

def main():
    Q.build_objs(); Q.finalize(); Q.SOMBRA_MANGA = lambda c, P: None
    c = Q.build_base(); im = c.im.convert('RGBA'); luz(im)
    big = HR.ampliar(im, c.mat, piso_box=(Q.SX(0), Q.SY(0), Q.SX(28), Q.SY(8)), seed=41)
    big.save(OUT + 'base.png')
    cp = Q.build_copa(); cim = cp.im.convert('RGBA')
    HR.ampliar(cim, cp.mat, seed=43).save(OUT + 'copa.png')
    cat = json.load(open(SRC + 'catalog_quintal.json'))['sprites']; folhas = {}
    for k, v in cat.items():
        f = v['folha']; sh = folhas.setdefault(f, Image.open(SRC + f).convert('RGBA'))
        x, y, w, h = v['rect']; sp = sh.crop((x, y, x + w, y + h))
        HR.ampliar(sp, mat_por_cor(sp), seed=sum(map(ord, k)) % 997).save(OUT + k.replace('#', '_') + '.png')

if __name__ == '__main__':
    main()
