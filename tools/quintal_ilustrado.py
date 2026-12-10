"""Quintal de Dona Zefa na linguagem ilustrada: sol da tarde vindo da frente-esquerda, luz quente no que está
ao sol, sombra fria e recortada da mangueira (copa feita de cachos, com frestas de sol) no chão, no muro da Rita
e nos móveis que ficam debaixo dela. Substitui as três elipses da sombra antiga.
Grava assets/quintal/quintal_base.png e reescreve as folhas de objetos (mesmas posições, mesmo catálogo).
Rodar de tools/ depois de quintal_art.py: python3 quintal_ilustrado.py"""
import json, math, random
from PIL import Image
import quintal_art as Q
import estilo as E
from pxl import ramp

KX, KY = 0.25, 0.35            # sol: subindo 1 m, o raio volta 0,25 m em X e avança 0,35 m em Y (vem da frente-esquerda)
LIT = (1.05, 1.01, 0.93)       # tudo o que está ao sol
SHADE = (0.66, 0.71, 0.86)     # sombra da mangueira
OUT = '../assets/quintal/'

def copa_esferas(seed=9):
    """Copa como cachos esféricos dentro do elipsóide da mangueira + tronco."""
    m = Q.D['MANGA']; (cx, cy, cz), (rx, ry, rz) = m['copa_c'], m['copa_r']
    rg = random.Random(seed); out = []
    while len(out) < 95:
        u, v, w = rg.uniform(-1, 1), rg.uniform(-1, 1), rg.uniform(-1, 1)
        if u * u + v * v + w * w > 1: continue
        out.append((cx + u * rx * 0.86, cy + v * ry * 0.86, cz + w * rz * 0.9, rg.uniform(0.30, 0.52)))
    tx, ty = m['tronco']
    for z in [0.4 + i * 0.4 for i in range(7)]: out.append((tx, ty, z, m['diam'] / 2))
    return out

def na_sombra(X, Y, Z, sph):
    """O raio que sai do ponto em direção ao sol (−KX, +KY, +1) bate em algum cacho?"""
    n = math.sqrt(KX * KX + KY * KY + 1); dx, dy, dz = -KX / n, KY / n, 1 / n
    for (sx, sy, sz, r) in sph:
        ox, oy, oz = sx - X, sy - Y, sz - Z
        t = ox * dx + oy * dy + oz * dz
        if t <= 0: continue
        ex, ey, ez = ox - t * dx, oy - t * dy, oz - t * dz
        if ex * ex + ey * ey + ez * ez <= r * r: return True
    return False

def main():
    Q.main()                                   # refaz tudo do zero (idempotente)
    Q.SOMBRA_MANGA = lambda c, P: None
    base = Q.build_base().im.convert('RGBA'); px = base.load()
    sph = copa_esferas()
    SKY = ramp(200, 0.38, (0.58, 0.64, 0.70, 0.76, 0.82)); ceu = set(SKY) | {Q.SACK[3], Q.SACK[4]}
    f0y, f1y = Q.SY(0, 0), Q.SY(8, 0)
    xmin, xmax = Q.SX(17), min(Q.W, Q.SX(29))
    for y in range(Q.H):
        for x in range(Q.W):
            r, g, b, a = px[x, y]
            if (r, g, b) in ceu: continue
            X = (x - 24) / 24.0
            sombra = False
            if xmin <= x < xmax:
                if f0y <= y < f1y: sombra = na_sombra(X, (y - 124) / 16.0, 0.0, sph)                  # chão
                elif Q.SY(0, 2.4) <= y < f0y and Q.SX(11) <= x < Q.SX(28): sombra = na_sombra(X, 0.0, (124 - y) / 24.0, sph)   # muro
            E.gain(px, x, y, SHADE if sombra else LIT)
    base.save(OUT + 'quintal_base.png')
    # objetos: mesma luz, pixel a pixel, na posição em que cada sprite é desenhado
    cat = json.load(open(OUT + 'catalog_quintal.json'))['sprites']
    folhas = {}
    for k, v in cat.items():
        f = v['folha']; sh = folhas.setdefault(f, Image.open(OUT + f).convert('RGBA')); sp = sh.load()
        rx, ry, rw, rh = v['rect']; ox, oy = v['pos_px']; bottom = oy + rh
        Yb = (bottom - 124) / 16.0
        for j in range(rh):
            for i in range(rw):
                if sp[rx + i, ry + j][3] == 0: continue
                X = (ox + i - 24) / 24.0; Z = max(0.0, (bottom - (oy + j)) / 24.0)
                sombra = v['layer'] != 'parede' and Q.SX(17) <= ox + i < Q.SX(29) and na_sombra(X, Yb, Z, sph)
                E.gain(sp, rx + i, ry + j, SHADE if sombra else LIT)
    for f, im in folhas.items(): im.save(OUT + f)
    copa = Image.open(OUT + 'mangueira_copa.png').convert('RGBA'); cp = copa.load()
    for y in range(copa.height):
        for x in range(copa.width):
            if cp[x, y][3]: E.gain(cp, x, y, (1.02, 1.0, 0.95))
    copa.save(OUT + 'mangueira_copa.png')

if __name__ == '__main__':
    main()
