"""Quintal de Dona Zefa redesenhado em alta (3x), peça por peça, no lugar exato de cada objeto do catálogo.
Cada função recebe a caixa do objeto no mundo grande (x0, x1 = esquerda/direita; fb = linha do chão na frente;
D = profundidade do tampo; H = altura) e segue o desenho antigo de quintal_art.py (mesmas partes, mesmas cores).
Grava ../assets/hires/quintal/<id>.png, offsets.json (deslocamento em relação ao sprite antigo ampliado) e copa.png.
Rodar de tools/ depois de quintal_hires.py."""
import json, math, random
import numpy as np
from PIL import Image, ImageDraw
from pxl import mix, ramp
import quintal_art as Q, quintal_ilustrado as QI, interior as I, objlib as O, estilo as E
from facade import IRON, STONE, MOSS, GLASS
from hibit import novo, rampa7, px, rect, hl, vl, caixa, painel, veio, elipse
from casa_hibit import sombra, poste, torneado, tabua, palha

Z = 3; W3, H3 = Q.W * Z, Q.H * Z
T = rampa7(I.TIMB); S = rampa7(I.SACK); ST = rampa7(I.STRAW); CL = rampa7(I.CLAY); EN = rampa7(O.ENAM); IR = rampa7(IRON)
RD = rampa7(I.RED); LF = rampa7(I.LEAF); AL = rampa7(O.ALU); PD = rampa7(STONE); MS = rampa7(MOSS); GL = rampa7(GLASS)
BK = rampa7(Q.BARK); DN = rampa7(Q.DEND); CH = rampa7(Q.CHITA); WD = rampa7(I.WOOD)
DK = (24, 14, 34)
OUT = '../assets/hires/quintal/'
D_ = Q.D; OB = {o[0]: o for o in D_['OBJ']}

def caixa_obj(id):
    o = OB[id]; x, y, wm, dm, hm = o[3], o[4], o[5], o[6], o[7]
    x0 = Q.SX(x) * Z; w = round(24 * wm) * Z; d = round(16 * dm) * Z; h = round(24 * hm) * Z
    fb = Q.SY(y + d / Z / 16) * Z
    return x0, x0 + w, fb, d, h

# ------------------------------------------------------------------ madeira: mesas, bancos, banquinhos, cadeiras
def tampo(c, x0, x1, ytop, D, t, rg, R=T):
    """tampo de tábuas visto de cima (profundidade D) e a espessura t na frente"""
    w = x1 - x0
    rect(c, x0, ytop, w, D, R[4])
    nt = max(2, D // 12)
    for k in range(nt):
        y0 = ytop + k * D // nt; y1 = ytop + (k + 1) * D // nt
        tom = (4, 3, 4, 5)[k % 4]
        rect(c, x0, y0, w, y1 - y0, R[tom]); hl(c, x0, y1 - 1, w, R[2])
        veio(c, x0, y0, w, max(1, y1 - y0 - 1), R, rg, dens=0.5)
        for _ in range(2): xx = rg.randint(x0 + 6, x1 - 6); vl(c, xx, y0, y1 - y0, R[2])      # emenda das tábuas
    hl(c, x0, ytop, w, R[5]); vl(c, x0, ytop, D, R[5]); vl(c, x1 - 1, ytop, D, R[2])
    rect(c, x0, ytop + D, w, t, R[3]); hl(c, x0, ytop + D, w, R[5]); hl(c, x0, ytop + D + t - 1, w, R[1])

def mesa_madeira(c, x0, x1, fb, D, H, t=6, avental=6, rg=None, R=T):
    rg = rg or random.Random(x0)
    w = x1 - x0; ytop = fb - H - D
    sombra(c, (x0 + x1) // 2, fb + 3, w + 18, 110, 8)
    # pernas de trás (mais escuras, mais curtas) e da frente
    for lx in (x0 + 6, x1 - 12): rect(c, lx, ytop + t + 6, 6, H - 6, R[1]); vl(c, lx, ytop + t + 6, H - 6, R[2])
    rect(c, x0 + 9, ytop + D + t, w - 18, avental, R[2]); hl(c, x0 + 9, ytop + D + t, w - 18, R[3]); hl(c, x0 + 9, ytop + D + t + avental - 1, w - 18, R[0])
    tampo(c, x0, x1, ytop, D, t, rg, R)
    for lx in (x0 + 3, x1 - 9): poste(c, lx, ytop + D + t, fb, 6, R, 3); hl(c, lx, fb - 1, 6, R[0])

def banco(c, x0, x1, fb, D, H, rg=None):
    rg = rg or random.Random(x0); w = x1 - x0; ytop = fb - H - D + 6
    sombra(c, (x0 + x1) // 2, fb + 3, w + 12, 100, 7)
    for lx in (x0 + 6, x1 - 15):
        rect(c, lx, ytop + D, 9, fb - ytop - D, T[2]); vl(c, lx, ytop + D, fb - ytop - D, T[4]); vl(c, lx + 8, ytop + D, fb - ytop - D, T[1])
        for k in range(4): hl(c, lx - 2 + k // 2, fb - 4 + k, 13 - k, T[1])                            # pé em tesoura
    rect(c, x0 + 12, fb - 15, w - 24, 3, T[1]); hl(c, x0 + 12, fb - 15, w - 24, T[3])
    tampo(c, x0, x1, ytop, D, 6, rg)

def banquinho(c, x0, x1, fb, D, H):
    w = x1 - x0; ytop = fb - H - D + 6
    sombra(c, (x0 + x1) // 2, fb + 3, w + 9, 100, 6)
    for lx in (x0 + 3, x1 - 9): poste(c, lx, ytop + D, fb, 6, T, 3)
    hl(c, x0 + 6, fb - 12, w - 12, T[1])
    elipse(c, (x0 + x1) // 2, ytop + D // 2 + 1, w / 2, D / 2 + 1, T, tons=(2, 3, 4, 4, 5))
    hl(c, x0 + 3, ytop + D, w - 6, T[1])

def cadeira(c, x0, fb, face, rg=None):
    """mesma cadeira de quintal_art.d_chair: 12 px de largura, assento a 11 px, encosto até 22 px — em 3x, com palhinha"""
    rg = rg or random.Random(x0); w = 36; yb = fb
    sombra(c, x0 + w // 2, fb + 3, w + 12, 100, 6)
    def assento():
        palha(c, x0, yb - 33, w, 24); rect(c, x0, yb - 9 - 3 + 3, w, 3, T[2])
        hl(c, x0, yb - 33, w, T[4]); hl(c, x0, yb - 10, w, T[1]); vl(c, x0, yb - 33, 24, T[4]); vl(c, x0 + w - 1, yb - 33, 24, T[1])
        tabua(c, x0, yb - 10, w, 5, T, 3)
    def pernas_tras(): [poste(c, lx, yb - 9, yb - 2, 5, T, 2) for lx in (x0 + 3, x0 + w - 8)]
    def pernas_frente():
        for lx in (x0 + 3, x0 + w - 8): poste(c, lx, yb - 6, yb, 5, T, 3); hl(c, lx, yb - 1, 5, T[0])
        for lx in (x0 + 2, x0 + w - 7): rect(c, lx, yb - 6, 6, 6, T[3])
    def encosto(ytopo, alt):
        poste(c, x0 + 3, ytopo, ytopo + alt, 6, T, 3); poste(c, x0 + w - 9, ytopo, ytopo + alt, 6, T, 2)
        tabua(c, x0 + 3, ytopo, w - 6, 8, T, 4)
        for k in range(4): rect(c, x0 + 11 + k * 5, ytopo + 8, 3, alt - 14, T[2]); vl(c, x0 + 11 + k * 5, ytopo + 8, alt - 14, T[4])
        tabua(c, x0 + 3, ytopo + alt - 6, w - 6, 5, T, 3)
    if face == 'down':
        pernas_tras(); encosto(yb - 66, 34); assento(); pernas_frente()
    elif face == 'up':
        pernas_tras(); assento(); pernas_frente(); encosto(yb - 48, 45)
    else:
        bx = x0 if face == 'right' else x0 + w - 9
        pernas_tras(); assento()
        poste(c, bx, yb - 66, yb - 9, 9, T, 3 if face == 'right' else 2)
        for k in range(3): rect(c, bx + (6 if face == 'right' else -3), yb - 60 + k * 9, 6, 4, T[2])
        pernas_frente()

def mesa_toalha(c, x0, x1, fb, D, H, rg):
    """mesa longa com a toalha branca do caruru: cai pelos lados, pregas, picote e bordado"""
    w = x1 - x0
    sombra(c, (x0 + x1) // 2, fb + 3, w + 24, 110, 9)
    for lx in (x0 + 9, x1 - 15): poste(c, lx, fb - 18, fb, 6); hl(c, lx, fb - 1, 6, T[0])
    ytop = fb - H - D + 15; queda = H - 30
    for yy in range(ytop, ytop + D):
        for xx in range(x0, x1):
            u, v = xx - x0, yy - ytop
            col = S[4] if (u // 9 + v // 6) % 7 else S[5]
            if v < 3: col = S[5]
            px(c, xx, yy, col)
    for xx in range(x0 + 9, x1 - 9, 24):                                                                # bordado
        for k in range(9): px(c, xx + k, ytop + 6 + (k % 3 == 1), RD[3] if k % 3 else LF[3])
    for yy in range(ytop + D, ytop + D + queda):
        for xx in range(x0, x1):
            u = (xx - x0) % 18
            k = 4 if u < 5 else 3 if u < 12 else 2                                                           # pregas
            if yy > ytop + D + queda - 9: k = max(1, k - 1)
            px(c, xx, yy, S[k])
    for xx in range(x0, x1):                                                                                  # picote
        j = 3 - abs((xx - x0) % 6 - 3)
        for q in range(j): px(c, xx, ytop + D + queda + q, S[2])
    hl(c, x0, ytop, w, S[6]); vl(c, x0, ytop, D + queda, S[5]); vl(c, x1 - 1, ytop, D + queda, S[1])
    hl(c, x0, ytop + D, w, S[5]); hl(c, x0, ytop + D + 1, w, S[3])

# ------------------------------------------------------------------ cozinha de fora
def fogao(c, x0, x1, fb, D, H):
    w = x1 - x0; ytop = fb - H - D
    sombra(c, (x0 + x1) // 2, fb + 3, w + 12, 120, 7)
    for lx in (x0 + 3, x1 - 12): rect(c, lx, fb - 6, 9, 6, IR[1]); hl(c, lx, fb - 6, 9, IR[3])
    caixa(c, x0, ytop, w, D + 9, S, face=3, borda=False)
    rect(c, x0 + 6, ytop + 6, w - 12, D - 6, IR[2]); hl(c, x0 + 6, ytop + 6, w - 12, IR[4])
    for bx in (x0 + 18, x1 - 21):
        for by in (ytop + 12, ytop + D - 6):
            elipse(c, bx, by, 9, 4, IR, tons=(0, 0, 1, 1, 1)); elipse(c, bx, by, 5, 2.4, IR, borda=False, tons=(3, 4, 4, 5, 5))
            for a in (45, 135, 225, 315):
                for r in range(4, 10): px(c, bx + r * math.cos(math.radians(a)), by + r * 0.45 * math.sin(math.radians(a)) - 1, IR[5])
    yp = ytop + D + 9
    rect(c, x0, yp, w, 12, S[5]); hl(c, x0, yp, w, S[6]); hl(c, x0, yp + 11, w, S[2])
    for k in range(4):
        bx = x0 + 9 + k * (w - 18) // 3; elipse(c, bx, yp + 6, 3, 3, IR, tons=(1, 2, 3, 4, 5)); vl(c, bx, yp + 3, 3, IR[0])
    caixa(c, x0, yp + 12, w, fb - yp - 18, S, face=3)
    caixa(c, x0 + 6, yp + 18, w - 12, fb - yp - 30, S, face=2)
    rect(c, x0 + 12, yp + 24, w - 24, fb - yp - 45, IR[0]); hl(c, x0 + 12, yp + 24, w - 24, IR[1])
    for k in range(5): px(c, x0 + 15 + k, yp + 27 + k, IR[3])
    hl(c, x0 + 9, yp + 15, w - 18, IR[5]); hl(c, x0 + 9, yp + 16, w - 18, IR[3])

def bancada(c, x0, x1, fb, D, H, rg):
    mesa_madeira(c, x0, x1, fb, D, H, t=9, avental=6, rg=rg)
    w = x1 - x0; ys = fb - H + 30
    rect(c, x0 + 6, ys, w - 12, 3, T[1])
    tampo(c, x0 + 9, x1 - 9, fb - 24, 9, 6, rg)                                                           # prateleira de baixo
    for k in range(5):                                                                                       # cebolas e cuias na prateleira
        elipse(c, x0 + 24 + k * 18, fb - 27, 6, 5, ST if k % 2 else RD, tons=(2, 3, 4, 4, 5))

def tanque(c, x0, x1, fb, D, H, rg):
    w = x1 - x0; ytop = fb - H - D + 6
    sombra(c, (x0 + x1) // 2, fb + 3, w + 12, 120, 7)
    rect(c, x0, ytop + D, w, fb - ytop - D - 6, PD[3]); vl(c, x0, ytop + D, fb - ytop - D - 6, PD[5]); vl(c, x1 - 1, ytop + D, fb - ytop - D - 6, PD[1])
    for _ in range(40): px(c, rg.randint(x0 + 1, x1 - 2), rg.randint(ytop + D, fb - 8), PD[rg.choice((2, 4))])
    for yy in range(ytop + D + 9, fb - 8, 3): hl(c, x0 + 9, yy, w // 2 - 12, PD[2])                         # esfregador canelado
    for k in range(4): hl(c, x0 + 6 + k * 6, fb - 9, 4, MS[3]); px(c, x0 + 8 + k * 6, fb - 10, MS[4])
    rect(c, x0, ytop, w, D, PD[4]); hl(c, x0, ytop, w, PD[6]); vl(c, x0, ytop, D, PD[5]); vl(c, x1 - 1, ytop, D, PD[2])
    rect(c, x0 + 6, ytop + 6, w - 12, D - 9, PD[2])
    for yy in range(ytop + 9, ytop + D - 3):
        for xx in range(x0 + 9, x1 - 9): px(c, xx, yy, GL[4] if (xx + yy * 2) % 9 else GL[5])
    hl(c, x0 + 12, ytop + 12, 18, GL[4]); hl(c, x0 + 15, ytop + 15, 9, GL[5])
    cx = (x0 + x1) // 2
    caixa(c, cx - 3, ytop - 15, 6, 21, IR, face=3); rect(c, cx - 3, ytop - 15, 15, 5, IR[3]); hl(c, cx - 3, ytop - 15, 15, IR[5]); caixa(c, cx + 9, ytop - 18, 6, 6, IR, face=4)
    vl(c, cx + 12, ytop - 9, 6, GL[5]); px(c, cx + 12, ytop - 2, GL[4])
    for lx in (x0 + 6, x1 - 15): rect(c, lx, fb - 6, 9, 6, PD[1])

def talha(c, x0, x1, fb, D, H):
    """como o antigo: suporte de duas pernas, pote de barro bojudo com faixa escura, tampa com botão e caneca à direita"""
    cx = (x0 + x1) // 2; top = fb - 75
    sombra(c, cx, fb + 3, 45, 110, 6)
    rect(c, cx - 15, top + 51, 6, 24, T[2]); vl(c, cx - 15, top + 51, 24, T[4]); rect(c, cx + 9, top + 51, 6, 24, T[1])
    tabua(c, cx - 18, top + 48, 36, 6, T, 3); hl(c, cx - 15, fb - 6, 30, T[1])
    for yy in range(top, top + 51):
        t = (yy - top) / 51
        r = (16.5 - abs(t * 51 - 27) * 0.28) if t > 0.12 else 9 + t * 60
        for xx in range(int(cx - r), int(cx + r) + 1):
            u = (xx - cx) / r; k = 5 if u < -0.6 else 4 if u < -0.15 else 3 if u < 0.45 else 2 if u < 0.8 else 1
            if -0.5 < u < -0.38 and 0.2 < t < 0.8: k = 5
            px(c, xx, yy, CL[k])
    for xx in range(cx - 15, cx + 16): px(c, xx, top + 24, CL[1]); px(c, xx, top + 25, CL[1]); px(c, xx, top + 26, CL[2])
    hl(c, cx - 12, top, 24, CL[4]); hl(c, cx - 9, top - 3, 18, CL[5]); elipse(c, cx, top - 2, 10, 3, CL, borda=False, tons=(3, 4, 4, 5, 5))
    caixa(c, cx - 4, top - 10, 9, 7, CL, face=3)
    caixa(c, cx + 18, top + 30, 9, 9, EN, face=4); hl(c, cx + 18, top + 30, 9, EN[6]); vl(c, cx + 27, top + 32, 5, EN[3])

def lavatorio(c, x0, x1, fb, D, H):
    cx = (x0 + x1) // 2; top = fb - 66
    sombra(c, cx, fb + 3, 39, 100, 6)
    poste(c, cx - 12, top + 42, fb, 6, T, 3); poste(c, cx + 6, top + 42, fb, 6, T, 2)
    tabua(c, cx - 15, top + 39, 33, 5, T, 3); hl(c, cx - 15, fb - 3, 33, T[1])
    elipse(c, cx, top + 33, 18, 7, EN, tons=(2, 3, 3, 4, 5))
    elipse(c, cx, top + 30, 15, 5, GL, borda=False, tons=(2, 3, 3, 4, 4)); hl(c, cx - 9, top + 28, 9, GL[5])
    hl(c, cx - 18, top + 30, 36, EN[5])
    rect(c, cx + 21, top + 21, 9, 12, EN[3]); vl(c, cx + 21, top + 21, 12, EN[5]); hl(c, cx + 21, top + 21, 9, EN[6]); px(c, cx + 31, top + 25, EN[3])

def pilao(c, x0, x1, fb, D, H):
    cx = (x0 + x1) // 2; top = fb - 36
    sombra(c, cx, fb + 3, 39, 100, 6)
    for yy in range(top, fb):
        t = (yy - top) / 36; hw = 15 - 4 * math.sin(t * math.pi)
        for xx in range(int(cx - hw), int(cx + hw) + 1):
            u = (xx - cx) / hw; px(c, xx, yy, T[5 if u < -0.6 else 4 if u < -0.1 else 3 if u < 0.5 else 2])
    elipse(c, cx, top, 15, 5, T, tons=(3, 4, 5, 5, 6)); elipse(c, cx, top + 1, 10, 3, T, borda=False, tons=(0, 0, 1, 1, 1))
    for yy in (top + 9, top + 27): hl(c, cx - 12, yy, 24, T[1])
    for i in range(48):                                                                               # mão de pilão encostada
        xx = cx + 3 + i * 0.25; yy = top + 6 - i
        for k in range(5): px(c, xx + k, yy, T[5] if k < 2 else T[3] if k < 4 else T[1])
    elipse(c, cx + 16, top - 42, 5, 4, T, tons=(2, 3, 4, 5, 5))

def lenha(c, x0, x1, fb, D, H, rg):
    w = x1 - x0; ytop = fb - H - D
    sombra(c, (x0 + x1) // 2, fb + 3, w + 12, 110, 7)
    for row in range(H // 12):
        for k in range(w // 12):
            cx = x0 + 6 + k * 12 + (row % 2) * 6; cy = fb - 6 - row * 11
            if cx + 6 > x1: continue
            elipse(c, cx, cy, 6.5, 6, BK, tons=(1, 2, 2, 3, 3))
            elipse(c, cx, cy, 4.5, 4.2, ST, borda=False, tons=(2, 3, 3, 4, 4)); px(c, cx, cy, T[2])
            for a in range(0, 360, 40): px(c, cx + 2.5 * math.cos(math.radians(a)), cy + 2.4 * math.sin(math.radians(a)), ST[2])
    for yy in range(ytop, ytop + D):                                                                  # troncos deitados vistos de cima
        for xx in range(x0, x1):
            k = (xx - x0) % 9; px(c, xx, yy, BK[4] if k < 2 else BK[3] if k < 6 else BK[1])

def trempe(c, x0, x1, fb, D, H, f):
    w = x1 - x0; cx = (x0 + x1) // 2; top = fb - 72
    for (dx, dy) in ((-27, 36), (27, 36), (0, 21)):                                                  # três pedras
        elipse(c, cx + dx, top + dy + 21, 8, 18, PD, tons=(1, 2, 3, 4, 5))
    for i, (fx, fh) in enumerate(((cx - 15, 27), (cx - 3, 36), (cx + 12, 24))):                       # fogo de lenha
        fh2 = fh + (6 if (i + f) % 2 else 0)
        for k in range(fh2):
            t = k / fh2; ww = max(1, int(9 * (1 - t) ** 0.8)) + (1 if (k + f) % 3 == 0 else 0)
            col = (200, 70, 30) if t < 0.25 else (232, 120, 40) if t < 0.55 else (246, 190, 74) if t < 0.85 else (255, 234, 150)
            hl(c, fx - ww // 2 + int(2 * math.sin(k / 4 + f * 2 + i)), top + 66 - k, ww, col)
    for k in range(8): elipse(c, cx - 21 + k * 6, top + 69, 3, 2, T, borda=False, tons=(0, 1, 1, 0, 0))   # brasa e tições
    # panelão de alumínio com dendê
    for yy in range(top + 18, top + 57):
        t = (yy - top - 18) / 39
        for xx in range(cx - 45, cx + 46):
            u = (xx - cx) / 45; k = 5 if u < -0.65 else 4 if u < -0.2 else 3 if u < 0.4 else 2 if u < 0.8 else 1
            if t > 0.9: k = max(0, k - 2)
            px(c, xx, yy, AL[k])
    elipse(c, cx, top + 18, 45, 15, AL, tons=(3, 4, 5, 5, 6)); elipse(c, cx, top + 19, 39, 12, AL, borda=False, tons=(1, 1, 2, 2, 2))
    elipse(c, cx, top + 20, 36, 10, DN, borda=False, tons=(2, 2, 3, 3, 4))
    for (bx, by, r) in ((cx - 12, top + 18, 3), (cx + 9, top + 22, 2), (cx + 18 - f * 6, top + 17, 2), (cx - 3 + f * 9, top + 24, 2)):  # bolhas do dendê
        elipse(c, bx, by, r + 1, r, DN, tons=(1, 4, 5, 6, 6))
    for dx in (-54, 48): caixa(c, cx + dx, top + 24, 9, 6, AL, face=2)
    vl(c, cx - 33, top + 24, 30, AL[6])

def tronco(c, x0, x1, fb, D, H, rg):
    w = x1 - x0; top = fb - H - 66; cx = (x0 + x1) // 2
    sombra(c, cx, fb + 3, w + 30, 120, 8)
    for yy in range(top, fb):
        t = (yy - top) / (fb - top); fl = max(0, (yy - (fb - 30))) ** 1.4 * 0.12
        xa, xb = int(cx - w / 2 - fl), int(cx + w / 2 + fl)
        for xx in range(xa, xb):
            u = (xx - xa) / max(1, xb - xa)
            k = 5 if u < 0.15 else 4 if u < 0.5 else 3 if u < 0.85 else 2
            fiss = int(xx - xa + 2.5 * math.sin(yy / 11.0 + xx * 0.3)) % 8                           # casca em fissuras verticais
            if fiss == 0: k = max(0, k - 2)
            elif fiss == 1: k = max(0, k - 1)
            elif fiss == 4 and (yy // 5) % 3 == 0: k = min(6, k + 1)
            px(c, xx, yy, BK[k])
    for _ in range(18):                                                                                 # nós e líquen
        xx = cx + rg.randint(-w // 2 + 6, w // 2 - 6); yy = rg.randint(top + 20, fb - 30)
        if True:
            for k in range(6): px(c, xx + rg.randint(-3, 3), yy + rg.randint(-3, 3), MS[rg.choice((2, 3, 4))])
    for k in range(12): px(c, cx + w // 2 - 4, fb - 60 + k * 4, MS[3]); px(c, cx + w // 2 - 6, fb - 58 + k * 4, MS[2])

def meio_fio(c, x0, x1, fb, D, H, rg):
    w = x1 - x0; ytop = fb - H - D
    rect(c, x0, ytop, w, D, PD[4]); rect(c, x0, ytop + D, w, H, PD[3]); hl(c, x0, ytop, w, PD[6]); hl(c, x0, ytop + D, w, PD[5]); hl(c, x0, fb - 1, w, PD[1])
    for xx in range(x0 + 24, x1, 33): vl(c, xx, ytop + D, H, PD[1]); vl(c, xx, ytop, D, PD[2])
    for _ in range(int(w * 0.8)): px(c, rg.randint(x0, x1 - 1), rg.randint(ytop, fb - 1), PD[rg.choice((2, 5))])
    for _ in range(9): xx = rg.randint(x0, x1 - 8); hl(c, xx, ytop, rg.randint(3, 8), MS[3])

def vaso(c, x0, x1, fb, D, H, rg):
    """planta em lata pintada, como o antigo: lata de alumínio com faixa vermelha e amarela, folhas em leque"""
    cx = (x0 + x1) // 2; top = fb - 39
    sombra(c, cx, fb + 3, 36, 100, 6)
    for yy in range(top, fb - 3):
        for xx in range(cx - 13, cx + 14):
            u = (xx - cx) / 13; px(c, xx, yy, AL[5 if u < -0.6 else 4 if u < -0.1 else 3 if u < 0.5 else 2])
    for yy in range(top + 9, top + 18):
        for xx in range(cx - 12, cx + 13): px(c, xx, yy, RD[3] if xx < cx + 6 else RD[2])
    for yy in range(top + 18, top + 22):
        for xx in range(cx - 12, cx + 13): px(c, xx, yy, ST[4] if xx < cx + 6 else ST[3])
    for _ in range(12): px(c, cx + rg.randint(-12, 12), rg.randint(top + 2, fb - 4), (150, 90, 70))        # ferrugem
    elipse(c, cx, top, 14, 4, AL, tons=(3, 4, 5, 5, 6)); elipse(c, cx, top + 1, 11, 2.5, CL, borda=False, tons=(0, 0, 1, 1, 1))
    hl(c, cx - 12, fb - 4, 25, AL[1])
    for k in range(11):
        a = math.radians(-75 + k * 15 + rg.uniform(-5, 5)); L = rg.randint(24, 39)
        for i in range(L):
            t = i / L; xx = cx + math.sin(a) * L * t; yy = top - math.cos(a) * L * t + (t * t) * L * 0.3 * abs(math.sin(a))
            wv = max(1, int(4 * math.sin(math.pi * min(1, t * 1.1))))
            for j in range(-wv, wv + 1): px(c, xx + j * math.cos(a), yy + j * math.sin(a) * 0.4, LF[(4 if j < 0 else 3) if k % 2 else (3 if j < 0 else 2)])
            px(c, xx, yy, LF[5] if k % 2 else LF[4])

def tabuleiro(c, x0, x1, fb, D, H, rg):
    mesa_madeira(c, x0, x1, fb, D, H, t=6, avental=3, rg=rg)
    w = x1 - x0; ytop = fb - H - D
    for yy in range(ytop, ytop + D + 9):
        for xx in range(x0, x1):
            k = 4 if yy < ytop + D else 3
            if yy >= ytop + D + 6: k = 2 if (xx // 6) % 2 else 1
            px(c, xx, yy, S[k])
    hl(c, x0, ytop, w, S[6])

def mesa_domino(c, x0, x1, fb, D, H, rg):
    mesa_madeira(c, x0, x1, fb, D, H, t=6, avental=6, rg=rg)
    ytop = fb - H - D
    rect(c, x0 + 9, ytop + 6, x1 - x0 - 18, D - 12, MS[2]); hl(c, x0 + 9, ytop + 6, x1 - x0 - 18, MS[1]); hl(c, x0 + 9, ytop + D - 7, x1 - x0 - 18, MS[3])
    for _ in range(60): px(c, rg.randint(x0 + 10, x1 - 11), rg.randint(ytop + 7, ytop + D - 8), MS[rg.choice((1, 3))])

def banner(c, x0, ytop, w, h):
    """bandeira de Cosme e Damião, o mesmo desenho do antigo: pano verde-água com barra dourada e vermelha, os dois meninos
    de roupa vermelha e azul com auréola, o prato entre eles, franja e florzinhas embaixo, varetas no topo e no pé"""
    rg = random.Random(7)
    cloth = rampa7(ramp(172, 0.30, (0.26, 0.34, 0.42, 0.50, 0.58)))
    y0 = ytop + 24; hh = h - 9
    tabua(c, x0, ytop + 15, w, 9, T, 3); tabua(c, x0, y0 + hh, w, 9, T, 3)
    for dx in (w // 2 - 12, w // 2 + 12): vl(c, x0 + dx, ytop, 15, T[1])
    hl(c, x0 + w // 2 - 12, ytop, 25, T[1]); px(c, x0 + w // 2, ytop - 2, IR[4])
    for yy in range(y0, y0 + hh):
        for xx in range(x0, x0 + w):
            u = xx - x0
            k = 3 if (u // 15) % 2 else 2                                                               # dobras verticais do pano
            if u < 6: k = 1
            if u > w - 6: k = 1
            if (u + yy) % 11 == 0: k = max(1, k - 1)
            px(c, xx, yy, cloth[k])
    for (dy, col) in ((6, ST[4]), (12, RD[3]), (hh - 12, RD[3]), (hh - 6, ST[4])): hl(c, x0 + 6, y0 + dy, w - 12, col); hl(c, x0 + 6, y0 + dy + 1, w - 12, mix(col, DK, .2))
    vl(c, x0 + 6, y0 + 6, hh - 12, ST[4]); vl(c, x0 + w - 7, y0 + 6, hh - 12, ST[4])
    for xx in range(x0 + 3, x0 + w - 3, 3):                                                          # franja
        L = 9 + (xx % 2) * 3
        vl(c, xx, y0 + hh + 9, L, ST[4] if xx % 6 else ST[3])
    cx = x0 + w // 2
    for (dx, dy) in ((0, 21), (-3, 24), (3, 24), (0, 27)): rect(c, cx + dx - 1, y0 + dy, 3, 3, ST[5])          # estrela
    SK = rampa7(Q.SKIN); SK2 = rampa7(ramp(22, 0.38, (0.26, 0.34, 0.43, 0.52, 0.62)))
    def menino(sx, rb, sk):
        top = y0 + 36
        for r_, col in ((21, ST[4]), (18, cloth[2])):                                                    # auréola
            for yy in range(top - r_, top + r_):
                for xx in range(sx - r_, sx + r_):
                    if (xx - sx) ** 2 + ((yy - top - 6) * 1.25) ** 2 <= r_ * r_: px(c, xx, yy, col)
        for a in range(0, 360, 20): px(c, sx + 20 * math.cos(math.radians(a)), top + 6 + 16 * math.sin(math.radians(a)), ST[6])
        elipse(c, sx, top + 6, 9, 10, sk, tons=(2, 3, 3, 4, 4))                                         # rosto
        for yy in range(top - 6, top + 3):                                                               # cabelo crespo
            for xx in range(sx - 11, sx + 12):
                if (xx - sx) ** 2 / 121 + (yy - top + 1) ** 2 / 30 <= 1 and (yy < top or abs(xx - sx) > 7): px(c, xx, yy, BK[0] if (xx + yy) % 3 else BK[1])
        px(c, sx - 4, top + 6, DK); px(c, sx + 3, top + 6, DK); hl(c, sx - 2, top + 11, 5, sk[1])
        rect(c, sx - 3, top + 16, 7, 5, sk[2])
        for i in range(66):                                                                               # túnica
            hf = 9 + i * 7 // 27
            for xx in range(sx - hf, sx + hf + 1):
                u = (xx - sx) / hf; k = 4 if u < -0.55 else 3 if u < 0.3 else 2
                if i % 21 == 20: k = 1
                px(c, xx, top + 21 + i, rb[k])
        rect(c, sx - 12, top + 21, 25, 9, rb[4]); hl(c, sx - 12, top + 21, 25, rb[5])
        hl(c, sx - 9, top + 51, 19, ST[4]); hl(c, sx - 9, top + 52, 19, ST[2])                            # cinto
        for (fx_) in (sx - 8, sx + 3): rect(c, fx_, top + 87, 7, 5, sk[1])                                 # pés
        for side in (-1, 1):                                                                              # mão segurando o prato
            rect(c, sx + side * 12 - 2, top + 39, 5, 5, sk[3])
    menino(cx - 24, RD, SK); menino(cx + 24, rampa7(Q.BLUE), SK2)
    elipse(c, cx, y0 + 108, 10, 4, S, tons=(4, 5, 5, 6, 6)); elipse(c, cx, y0 + 107, 6, 2, (CL[1],) * 7, borda=False)  # prato de caruru
    for i, xx in enumerate(range(x0 + 15, x0 + w - 18, (w - 30) // 5)):                                 # florzinhas da barra de baixo
        yy = y0 + hh - 30 + (i % 2) * 3
        for (dx, dy) in ((0, -3), (-3, 0), (3, 0), (0, 3)): elipse(c, xx + dx, yy + dy, 2, 2, LF if i % 2 else RD, borda=False, tons=(3, 4, 4, 5, 5))
        rect(c, xx - 1, yy - 1, 3, 3, ST[5])

def toalha(c, x0, ytop, w, d, rg):
    """toalha de chita no chão: fundo rosado, flores miúdas, barra escura"""
    for yy in range(ytop, ytop + d):
        for xx in range(x0, x0 + w):
            u, v = xx - x0, yy - ytop
            col = CH[3]
            if u < 6 or u >= w - 6 or v < 6 or v >= d - 6: col = CH[1]
            elif u < 9 or u >= w - 9 or v < 9 or v >= d - 9: col = CH[4]
            px(c, xx, yy, col)
    for yy in range(ytop + 15, ytop + d - 12, 12):
        for xx in range(x0 + 15 + ((yy - ytop) // 12 % 2) * 12, x0 + w - 12, 24):
            for (dx, dy, col) in ((0, -3, CH[5]), (-3, 0, CH[5]), (3, 0, CH[5]), (0, 3, CH[5]), (0, 0, ST[4])):
                rect(c, xx + dx - 1, yy + dy - 1, 3, 3, col)
            rect(c, xx + 4, yy + 4, 4, 2, LF[3]); px(c, xx - 5, yy + 3, LF[2]); px(c, xx - 6, yy + 4, LF[2])
    for _ in range(14):                                                                                   # rugas no pano
        xx, yy = rg.randint(x0 + 15, x0 + w - 40), rg.randint(ytop + 12, ytop + d - 15)
        for k in range(rg.randint(9, 24)): px(c, xx + k, yy + (k // 9), CH[2])


# ------------------------------------------------------------------ cenário: casa de Zefa sem recorte à esquerda, beiral de telha, casa de Rita
from facade import TELHA, CAL
TL = rampa7(TELHA); CA = rampa7(CAL)

def telhas(c, x0, x1, y0, y1, rg, linha=12, larg=18, beiral=True):
    """telhado de telha canal visto de frente: fileiras de capa (clara) e canal (escuro), pontas arredondadas, limo"""
    for yy in range(y0, y1):
        fila = (yy - y0) // linha; v = (yy - y0) % linha
        for xx in range(x0, x1):
            u = (xx - x0 + (fila % 2) * (larg // 2)) % larg
            capa = u < larg * 0.55
            if capa:
                w_ = larg * 0.55; t = u / w_
                k = 5 if t < 0.25 else 4 if t < 0.55 else 3 if t < 0.85 else 2
            else:
                k = 2 if u < larg * 0.75 else 1
            if v >= linha - 2: k = max(0, k - 2)
            if v >= linha - 3 and capa and abs(u - larg * 0.27) > larg * 0.2: k = 0               # ponta arredondada da capa
            px(c, xx, yy, TL[k])
    for _ in range((x1 - x0) // 6):                                                                    # limo e telha manchada
        xx, yy = rg.randint(x0, x1 - 1), rg.randint(y0, y1 - 1)
        for k in range(rg.randint(2, 6)): px(c, xx, yy + k, MS[rg.choice((1, 2))] if rg.random() < 0.6 else TL[1])
    if beiral:
        for xx in range(x0, x1):                                                                      # bocas das telhas no beiral
            u = (xx - x0) % larg
            if u < larg * 0.55: px(c, xx, y1, TL[0]); px(c, xx, y1 + 1, TL[0] if 2 < u < 8 else TL[1])

def cenario(rg):
    big = np.asarray(Image.open(OUT + 'base.png').convert('RGBA')).copy()
    lay = novo(W3, H3)
    yt, yb, ym = Q.SY(0, 4) * Z, Q.SY(0, 0) * Z, Q.SY(0, 2.4) * Z
    xz0, xz1 = Q.SX(0) * Z, Q.SX(11) * Z
    # 1) a casa de Zefa continua para a esquerda até a borda da tela (não termina solta no céu)
    yf = Q.SY(8) * Z; xr = Q.SX(28) * Z
    big[yt - 3:yb + 3, 0:xz0] = big[yt - 3:yb + 3, xz0 + 90:xz0 + 90 + xz0].copy()
    # sem as faixas laterais: o piso e os muros seguem até as bordas da tela (a grade das lajes continua no mesmo passo)
    big[yb + 3:yf, 0:xz0] = big[yb + 3:yf, 101:101 + xz0].copy()
    big[ym - 9:yb + 3, xr:W3] = big[ym - 9:yb + 3, xr - 101:W3 - 101].copy()
    big[yb + 3:yf, xr:W3] = big[yb + 3:yf, xr - 101:W3 - 101].copy()
    # 2) beiral de telha em toda a frente da casa, com a sombra no reboco
    telhas(lay, 0, xz1 + 15, yt - 30, yt + 6, rg, linha=12, larg=18)
    rect(lay, xz1 + 9, yt - 30, 6, 36, TL[1])                                                         # fim do telhado: telha de beira
    for yy in range(yt + 8, yt + 20):
        for xx in range(0, xz1 + 9):
            if (xx + yy) % 2 == 0 or yy < yt + 13: px(lay, xx, yy, DK, 70 - (yy - yt - 8) * 4)
    # 3) casa de Rita atrás do muro: oitão com quina, telhado, janela, cano, a lona azul do estrago
    Rt = D_['RITA']; rx0, rx1 = Q.SX(Rt['x0']) * Z, W3; rby = Q.SY(Rt['y_beiral'], Rt['z_beiral']) * Z
    VA = rampa7(ramp(168, 0.16, (0.50, 0.58, 0.66, 0.73, 0.80)))                                       # reboco verde-água desbotado
    for yy in range(rby, ym):
        for xx in range(rx0, rx1):
            k = 3 if (xx * 7 + yy * 13) % 17 else 2
            px(lay, xx, yy, VA[k])
    for _ in range(14):                                                                                  # manchas de chuva escorrida
        xx = rg.randint(rx0 + 12, rx1 - 12)
        for k in range(rg.randint(15, 60)): px(lay, xx + int(math.sin(k / 9) * 2), rby + 6 + k, VA[2])
    for yy in range(rby, ym): px(lay, rx0, yy, VA[5]); px(lay, rx0 + 1, yy, VA[5])
    rect(lay, rx0, rby, 12, ym - rby, CA[5]); vl(lay, rx0 + 11, rby, ym - rby, CA[2])                  # quina branca
    for yy in range(rby, rby + 12): hl(lay, rx0, yy, rx1 - rx0, VA[1], 140 - (yy - rby) * 10)
    jx = Q.SX(18.6) * Z; jy = rby + 24                                                                   # janela de madeira com veneziana
    rect(lay, jx - 6, jy - 6, 66, 63, CA[5]); hl(lay, jx - 6, jy - 6, 66, CA[6]); vl(lay, jx + 59, jy - 6, 63, CA[2])
    for side in (0, 1):
        x_ = jx + side * 27
        rect(lay, x_, jy, 27, 51, WD[3]); vl(lay, x_, jy, 51, WD[5]); vl(lay, x_ + 26, jy, 51, WD[1])
        for yy in range(jy + 4, jy + 48, 4): hl(lay, x_ + 3, yy, 21, WD[4]); hl(lay, x_ + 3, yy + 1, 21, WD[2])
    rect(lay, jx - 9, jy + 51, 72, 6, PD[4]); hl(lay, jx - 9, jy + 51, 72, PD[6])
    cx_ = rx0 + 21                                                                                        # cano de descida
    rect(lay, cx_, rby, 6, ym - rby, IR[3]); vl(lay, cx_, rby, ym - rby, IR[5]); vl(lay, cx_ + 5, rby, ym - rby, IR[1])
    for yy in range(rby + 30, ym, 45): hl(lay, cx_ - 2, yy, 10, IR[1])
    # telhado de Rita até o alto da tela, com a ponta do oitão rematada
    telhas(lay, rx0 - 9, rx1, 0, rby, rg, linha=15, larg=21)
    rect(lay, rx0 - 12, 0, 9, rby + 3, CA[4]); vl(lay, rx0 - 12, 0, rby + 3, CA[6]); vl(lay, rx0 - 4, 0, rby + 3, CA[2])   # beira-seveira
    # estrago coberto: lona azul presa por tijolos, balde aparando goteira
    dx0, dx1 = Q.SX(Rt['dano_x0']) * Z, Q.SX(Rt['dano_x1']) * Z; ty = rby - 75
    for yy in range(ty, rby - 6):
        for xx in range(dx0, dx1):
            u = (xx - dx0) % 24; k = 4 if u < 6 else 3 if u < 15 else 2
            if (yy - ty) % 21 > 18: k = 1
            px(lay, xx, yy, GL[k])
    hl(lay, dx0, ty, dx1 - dx0, GL[5]); hl(lay, dx0, rby - 7, dx1 - dx0, GL[1])
    for bx in (dx0 + 12, dx0 + 60, dx1 - 24):
        caixa(lay, bx, ty + 9, 15, 9, rampa7(I.TIMB) if False else CL, face=3)
    caixa(lay, dx0 + 36, ty - 21, 21, 21, PD, face=3); hl(lay, dx0 + 36, ty - 21, 21, PD[6]); hl(lay, dx0 + 39, ty - 17, 15, GL[4])
    lay[..., :3] = np.clip(lay[..., :3] * np.array(QI.LIT), 0, 255).astype(np.uint8)
    out = Image.fromarray(big, 'RGBA'); out.alpha_composite(Image.fromarray(lay, 'RGBA')); out.save(OUT + 'base.png')

# ------------------------------------------------------------------ copa da mangueira
def copa():
    c = novo(W3, H3); rg = random.Random(5)
    HL = [(x * Z, y * Z) for x, y in D_['HULL']]
    m = Image.new('L', (W3, H3), 0); ImageDraw.Draw(m).polygon(HL, fill=255); mk = np.asarray(m) > 0
    ys, xs = np.nonzero(mk); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    # massa escura de fundo e cachos esféricos iluminados de cima-esquerda
    c[mk] = (*LF[1], 255)
    cachos = sorted([(rg.uniform(x0, x1), rg.uniform(y0, y1), rg.uniform(18, 36)) for _ in range(190)], key=lambda t: t[1])
    for (cx, cy, r) in cachos:
        lit = 0.55 * (1 - (cy - y0) / (y1 - y0)) + 0.45 * (1 - (cx - x0) / (x1 - x0))
        for yy in range(int(cy - r * .75), int(cy + r * .75)):
            for xx in range(int(cx - r), int(cx + r)):
                if not (0 <= xx < W3 and 0 <= yy < H3 and mk[yy, xx]): continue
                u, v = (xx - cx) / r, (yy - cy) / (r * .75)
                d = u * u + v * v
                if d > 1: continue
                s = -(u * -0.6 + v * -0.8) * 0.6 + math.sqrt(1 - d) * 0.4 + lit * 0.5
                k = 4 if s > 0.95 else 3 if s > 0.62 else 2 if s > 0.3 else 1
                if d > 0.82 and v > 0: k = max(0, k - 1)
                px(c, xx, yy, LF[k])
    # folhas soltas na borda: lanças de 6 a 12 px
    for _ in range(1500):
        xx, yy = rg.randint(x0, x1), rg.randint(y0, y1)
        if not mk[yy, xx]: continue
        ang = rg.uniform(-1.2, 1.2) + (math.pi / 2 if rg.random() < 0.5 else 0); L = rg.randint(6, 12)
        lit = 1 - (yy - y0) / (y1 - y0) * 0.7 - (xx - x0) / (x1 - x0) * 0.3
        k = 4 if lit > 0.65 and rg.random() < 0.7 else 3 if lit > 0.35 else 2
        for i in range(L):
            px_, py_ = xx + i * math.cos(ang), yy + i * math.sin(ang) * 0.8
            if 0 <= int(px_) < W3 and 0 <= int(py_) < H3: px(c, px_, py_, LF[k] if i < L - 2 else LF[k - 1])
            if 1 < i < L - 2: px(c, px_, py_ + 1, LF[max(0, k - 1)])
    # mangas penduradas
    for _ in range(14):
        xx, yy = rg.randint(x0 + 40, x1 - 40), rg.randint(int(y0 + (y1 - y0) * .45), y1 - 20)
        if not mk[yy, xx]: continue
        vl(c, xx, yy - 6, 6, BK[2])
        R_ = rampa7([(140, 110, 40), (186, 150, 52), (222, 186, 70), (236, 166, 64), (246, 200, 96)]) if rg.random() < 0.6 else LF
        elipse(c, xx, yy + 6, 5, 7, R_, tons=(1, 2, 3, 4, 5))
        if R_ is not LF: px(c, xx - 2, yy + 3, (255, 230, 140)); px(c, xx + 2, yy + 9, (210, 96, 60))
    # contorno escuro só onde a copa acaba
    edge = mk & ~(np.roll(mk, 1, 0) & np.roll(mk, -1, 0) & np.roll(mk, 1, 1) & np.roll(mk, -1, 1))
    c[edge] = (*LF[0], 255)
    arr = c.copy()
    arr[..., :3] = np.clip(arr[..., :3] * np.array((1.02, 1.0, 0.95)), 0, 255).astype(np.uint8)
    Image.fromarray(arr, 'RGBA').save(OUT + 'copa.png')

# ------------------------------------------------------------------ luz e gravação
SPH = QI.copa_esferas()
def iluminar(arr, ox, oy, bottom, parede=False):
    """mesma luz de quintal_ilustrado: ao sol (LIT) ou na sombra da mangueira (SHADE), pixel a pixel"""
    h, w = arr.shape[:2]
    lit = np.array(QI.LIT); sh = np.array(QI.SHADE)
    xs_lo, xs_hi = Q.SX(17) * Z, Q.SX(29) * Z
    Yb = (bottom / Z - 124) / 16.0
    for y in range(h):
        for x in range(w):
            if arr[y, x, 3] == 0: continue
            X = ((ox + x) / Z - 24) / 24.0; Zm = max(0.0, (bottom - (oy + y)) / Z / 24.0)
            somb = (not parede) and xs_lo <= ox + x < xs_hi and QI.na_sombra(X, Yb, Zm, SPH)
            arr[y, x, :3] = np.clip(arr[y, x, :3] * (sh if somb else lit), 0, 255).astype(np.uint8)

def gravar(c, key, cat, off, parede=False):
    al = c[..., 3] > 0; ys, xs = np.nonzero(al)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    arr = c[y0:y1, x0:x1].copy(); iluminar(arr, x0, y0, y1, parede)
    Image.fromarray(arr, 'RGBA').save(OUT + key.replace('#', '_') + '.png')
    p = cat[key]['pos_px']; off[key] = [int(x0 - p[0] * Z), int(y0 - p[1] * Z)]

def main():
    cat = json.load(open('../assets/quintal/catalog_quintal.json'))['sprites']; off = {}
    rg = random.Random(11)
    def fazer(id, f, key=None, **kw):
        if id not in OB: return
        c = novo(W3, H3); f(c, *caixa_obj(id), **kw); gravar(c, key or id, cat, off)
    tables = {'F12': (9, 6), 'F13': (6, 3), 'M09': (6, 3), 'M01n': (9, 6)}
    for id, (t, a) in tables.items():
        src = 'M01' if id == 'M01n' else id
        if src in OB and id in cat:
            c = novo(W3, H3); mesa_madeira(c, *caixa_obj(src), t=t, avental=a, rg=random.Random(hash(id) % 99)); gravar(c, id, cat, off)
    fazer('M01', lambda c, *b: mesa_toalha(c, *b, rg))
    fazer('M14', lambda c, *b: mesa_domino(c, *b, rg))
    fazer('M27', lambda c, *b: tabuleiro(c, *b, rg))
    fazer('F08', fogao); fazer('F09', lambda c, *b: bancada(c, *b, rg)); fazer('F10', lambda c, *b: tanque(c, *b, rg))
    fazer('F11', talha); fazer('M22', lavatorio); fazer('M25', pilao); fazer('M26', lambda c, *b: lenha(c, *b, rg))
    fazer('F14', lambda c, *b: tronco(c, *b, rg)); fazer('F15', lambda c, *b: meio_fio(c, *b, rg))
    for f in (0, 1):
        if 'F07#%d' % f in cat: fazer('F07', lambda c, *b, f=f: trempe(c, *b, f), key='F07#%d' % f)
    for id in OB:
        if id.startswith('D') and id in cat: fazer(id, lambda c, *b: vaso(c, *b, random.Random(hash(id) % 97)))
        if id in Q.SEAT and id in cat:
            o = OB[id]; x0, x1, fb, D, H = caixa_obj(id)
            if o[7] <= 0.5 or o[5] > 1.2:
                c = novo(W3, H3)
                (banco if o[5] > 1.2 else banquinho)(c, x0, x1, fb, D, H) if o[5] > 1.2 else banquinho(c, x0, x1, fb, D, H)
                gravar(c, id, cat, off)
            else:
                c = novo(W3, H3); cadeira(c, x0 + (x1 - x0 - 36) // 2, fb, Q.SEAT[id]); gravar(c, id, cat, off)
    for id in ('M08', 'M19', 'M21'):
        if id in OB and id in cat:
            c = novo(W3, H3); banco(c, *caixa_obj(id)); gravar(c, id, cat, off)
    B = D_['BANDEIRA']; bw = round((B['x1'] - B['x0']) * 24) * Z; bh = round((B['z1'] - B['z0']) * 24) * Z
    c = novo(W3, H3); banner(c, Q.SX(B['x0']) * Z, Q.SY(0, B['z1']) * Z - 15, bw, bh); gravar(c, 'B01', cat, off, parede=True)
    Tt = D_['TOALHA']; tw, td = round(Tt['lado'] * 24) * Z, round(Tt['lado'] * 16) * Z
    c = novo(W3, H3); toalha(c, Q.SX(Tt['x0']) * Z, Q.SY(Tt['y0'], 0) * Z, tw, td, rg); gravar(c, 'E01', cat, off)
    json.dump(off, open(OUT + 'offsets.json', 'w'))
    copa(); cenario(random.Random(21))

if __name__ == '__main__':
    main()
