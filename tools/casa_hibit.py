"""Casa de Seu Raimundo redesenhada em alta (3x), objeto por objeto, seguindo o desenho de cada peça antiga
(mesmas partes, mesmas cores, mesmo tamanho e mesmo ponto de apoio). Cada sprite novo é gravado em
../assets/hires/casa/<sprite>.png e o deslocamento em relação ao sprite antigo ampliado vai para offsets.json,
então a cena, as colisões e os assentos continuam os mesmos. Rodar depois de casa_hires.py."""
import json, math, random
import numpy as np
from PIL import Image
from pxl import mix
import interior as I, objlib as O, casa as K, estilo as E
from facade import IRON, STONE
from hibit import novo, rampa7, px, rect, hl, vl, caixa, painel, veio, elipse

Z = 3
T = rampa7(I.TIMB); S = rampa7(I.SACK); ST = rampa7(I.STRAW); CL = rampa7(I.CLAY); EN = rampa7(O.ENAM); IR = rampa7(IRON)
RD = rampa7(I.RED); LF = rampa7(I.LEAF); BR = rampa7(I.BREAD); AL = rampa7(O.ALU); AM = rampa7(K.AMAR); AZ = rampa7(K.AZUL); PD = rampa7(STONE)
DK = (24, 14, 34)
OUT = '../assets/hires/casa/'
AX, AY = O.AXY[0] * Z, O.AXY[1] * Z

# ------------------------------------------------------------------ ajudantes
def sombra(c, cx, y, w, a=110, h=7):
    """Sombra de contato elíptica e pontilhada na borda."""
    for j in range(h):
        ww = int(w * math.sqrt(max(0, 1 - (j / h) ** 2)))
        for i in range(-ww // 2, ww // 2):
            edge = abs(i) > ww // 2 - 3 or j > h - 3
            if edge and (i + j) % 2: continue
            px(c, cx + i, y + j - 2, DK, int(a * (1 - j / h * 0.6)))

def poste(c, x, y0, y1, w=6, R=T, f=3):
    """Peça vertical de madeira: luz à esquerda, sombra à direita, veio vertical."""
    rect(c, x, y0, w, y1 - y0, R[f]); vl(c, x, y0, y1 - y0, R[f + 2] if f + 2 < 7 else R[6]); vl(c, x + 1, y0, y1 - y0, R[f + 1])
    vl(c, x + w - 1, y0, y1 - y0, R[max(0, f - 2)]); vl(c, x + w - 2, y0, y1 - y0, R[f - 1])
    rg = random.Random(x * 7 + y0)
    for _ in range((y1 - y0) // 7):
        yy = rg.randint(y0, y1 - 1); px(c, x + 2 + rg.randint(0, max(0, w - 4)), yy, R[f - 1])

def torneado(c, x, y0, y1, w=9, R=T):
    """Perna torneada: anéis e bojos ao longo da altura."""
    cx = x + w / 2
    for y in range(y0, y1):
        t = (y - y0) / max(1, y1 - y0)
        r = w / 2 * (0.72 + 0.28 * abs(math.sin(t * math.pi * 3.2))) if 0.12 < t < 0.9 else w / 2
        xa, xb = int(round(cx - r)), int(round(cx + r))
        for xx in range(xa, xb):
            u = (xx + 0.5 - cx) / r
            k = 5 if u < -0.55 else 4 if u < -0.1 else 3 if u < 0.45 else 2 if u < 0.8 else 1
            px(c, xx, y, R[k])
        if abs(math.sin(t * math.pi * 3.2)) < 0.12 and 0.12 < t < 0.9: hl(c, xa, y, xb - xa, R[1])

def tabua(c, x, y, w, h, R=T, f=3, rg=None, dens=0.25):
    rect(c, x, y, w, h, R[f]); hl(c, x, y, w, R[f + 2] if f + 2 < 7 else R[6]); hl(c, x, y + h - 1, w, R[max(0, f - 2)])
    if h > 3: hl(c, x, y + 1, w, R[f + 1])
    if rg: veio(c, x, y + 1, w, max(1, h - 2), R, rg, dens=dens)

def palha(c, x, y, w, h, base=ST, rot=0):
    """Palhinha trançada: trama em diagonal de 3 px, furinhos escuros, luz de cima."""
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            u, v = xx - x, yy - y
            a = ((u + v) // 3) % 2; b = ((u - v) // 3) % 2
            k = 4 if a and not b else 3 if a or b else 2
            if (u % 6 == 0 and v % 6 == 0): k = 1
            if v < 2: k = min(6, k + 1)
            px(c, xx, yy, base[k])
    hl(c, x, y, w, base[5]); vl(c, x, y, h, base[5]); vl(c, x + w - 1, y, h, base[1])

def salvar(c, key):
    al = c[..., 3] > 0
    ys, xs = np.nonzero(al)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    arr = c[y0:y1, x0:x1].copy()
    arr[..., :3] = np.clip(arr[..., :3] * np.array(E.AMB_INT), 0, 255).astype(np.uint8)
    Image.fromarray(arr, 'RGBA').save(OUT + key + '.png')
    return int(x0), int(y0)

# ------------------------------------------------------------------ mesa com toalha de crochê
def mesa(c, x, y):
    w = 180; x0 = x - w // 2; rg = random.Random(3)
    sombra(c, x, y + 3, w + 24, 120, 9)
    for yy in range(y - 45, y - 3):                                  # sombra debaixo do tampo
        for xx in range(x0 + 9, x0 + w - 9):
            if (xx + yy) % 2 == 0 or yy < y - 30: px(c, xx, yy, DK, 70)
    for lx in (x0 + 3, x0 + w - 12):
        torneado(c, lx, y - 42, y - 2, 9); rect(c, lx - 2, y - 42, 13, 5, T[3]); hl(c, lx - 2, y - 42, 13, T[5]); hl(c, lx, y - 3, 9, T[0]); hl(c, lx, y - 2, 9, T[0])
    tabua(c, x0 + 12, y - 22, w - 24, 4, T, 2)                       # travessa
    # tampo coberto: toalha de crochê branca, plano de cima
    top, base_ = y - 126, y - 60
    for yy in range(top, base_):
        for xx in range(x0, x0 + w):
            u, v = xx - x0, yy - top
            col = S[4]
            if u < 6 or u > w - 7 or v < 6: col = S[3]
            m, n = u % 12, v % 9                                         # pontos de crochê: florzinhas abertas em grade
            if (m in (5, 6) and n in (3, 5)) or (n == 4 and m in (4, 7)): col = S[2]
            if m == 0 and n == 0: col = S[2]
            if 20 < u < w - 20 and 12 < v < 54 and col == S[4]: col = S[5]          # luz da janela no miolo
            px(c, xx, yy, col)
    hl(c, x0, top, w, S[2]); vl(c, x0, top, base_ - top, S[5]); vl(c, x0 + w - 1, top, base_ - top, S[2])
    for xx in range(x0 + 9, x0 + w - 9, 9): px(c, xx, top + 51, EN[3]); px(c, xx + 1, top + 51, EN[2])   # bordado azul ponteado
    hl(c, x0 + 3, base_ - 3, w - 6, EN[3]); hl(c, x0 + 3, base_ - 2, w - 6, EN[2])                    # filete azul da borda
    # caída na frente: barrado azul e picote
    for yy in range(base_, y - 39):
        t = (yy - base_) / 21
        for xx in range(x0 + 2, x0 + w - 2):
            col = S[3] if t < 0.5 else S[2]
            if (xx // 12) % 2 == 0 and t > 0.3: col = S[2] if t < 0.7 else S[1]                       # dobras do pano
            px(c, xx, yy, col)
    for yy, col in ((y - 47, EN[4]), (y - 46, EN[3]), (y - 45, EN[3]), (y - 44, EN[2]), (y - 43, EN[1])): hl(c, x0 + 2, yy, w - 4, col)
    for xx in range(x0 + 2, x0 + w - 2):                              # picote em leque
        k = (xx - x0) % 9
        for j in range(4 - abs(k - 4) // 2):
            px(c, xx, y - 39 + j, S[3] if j < 2 else S[2])
    vl(c, x0 + 2, base_, 21, S[5]); vl(c, x0 + w - 3, base_, 21, S[1])
    # xícaras esmaltadas com pires nos lugares
    for cx in (x0 + 24, x0 + 48, x0 + w - 48, x0 + w - 24):
        elipse(c, cx, y - 69, 9, 3, S, tons=(3, 4, 4, 5, 5))
        rect(c, cx - 6, y - 82, 12, 12, EN[4]); vl(c, cx - 6, y - 82, 12, EN[5]); vl(c, cx + 5, y - 82, 12, EN[2]); hl(c, cx - 6, y - 71, 12, EN[2])
        elipse(c, cx, y - 82, 6, 2, EN, borda=False, tons=(1, 1, 1, 2, 2)); hl(c, cx - 4, y - 83, 8, (70, 42, 30))
        vl(c, cx + 7, y - 80, 6, EN[3]); px(c, cx + 6, y - 80, EN[3]); px(c, cx + 6, y - 75, EN[3])
        hl(c, cx - 5, y - 78, 3, (240, 246, 248))

# ------------------------------------------------------------------ cadeiras de palhinha, quatro vistas
def cad_f(c, x, y):
    w = 39; x0 = x - w // 2
    sombra(c, x, y + 1, w + 12)
    poste(c, x0, y - 87, y - 12); poste(c, x0 + w - 6, y - 87, y - 12)
    tabua(c, x0, y - 87, w, 9, T, 3)
    for yy in (y - 72, y - 60): tabua(c, x0 + 6, yy, w - 12, 6, T, 3)
    palha(c, x0 - 3, y - 51, w + 6, 18)
    tabua(c, x0 - 3, y - 33, w + 6, 6, T, 3); hl(c, x0 - 3, y - 27, w + 6, T[0])
    poste(c, x0, y - 27, y); poste(c, x0 + w - 6, y - 27, y); hl(c, x0 + 6, y - 12, w - 12, T[1]); hl(c, x0 + 6, y - 11, w - 12, T[2])

def cad_b(c, x, y):
    w = 39; x0 = x - w // 2
    sombra(c, x, y + 1, w + 12)
    poste(c, x0, y - 27, y); poste(c, x0 + w - 6, y - 27, y)
    rect(c, x0 - 3, y - 39, w + 6, 9, T[1]); hl(c, x0 - 3, y - 39, w + 6, T[2])
    caixa(c, x0, y - 84, w, 48, T, face=2, borda=False)
    tabua(c, x0, y - 87, w, 9, T, 3)
    for yy in (y - 72, y - 60, y - 48): tabua(c, x0 + 6, yy, w - 12, 6, T, 4)
    poste(c, x0, y - 87, y - 36, 6, T, 3); poste(c, x0 + w - 6, y - 87, y - 36, 6, T, 2)

def cad_s(c, x, y, face):
    w = 33; x0 = x - w // 2; fl = face == 'left'
    X = lambda dx, ww=3: (x0 + (w - dx - ww)) if fl else (x0 + dx)
    sombra(c, x, y + 1, w + 15)
    poste(c, X(0, 6), y - 87, y - 12, 6, T, 3 if not fl else 2)
    rect(c, X(0, 9), y - 87, 9, 9, T[3]); hl(c, X(0, 9), y - 87, 9, T[5])
    for yy in (y - 69, y - 57): rect(c, X(3, 3), yy, 3, 6, T[1])
    palha(c, x0 - 3, y - 48, w + 6, 15)
    tabua(c, x0 - 3, y - 33, w + 6, 6, T, 3); hl(c, x0 - 3, y - 27, w + 6, T[0])
    poste(c, X(w - 9, 6), y - 27, y); poste(c, X(0, 6), y - 27, y)
    hl(c, x0 + 6, y - 12, w - 12, T[1])

# ------------------------------------------------------------------ cadeira de balanço
def balanco(c, x, y):
    sombra(c, x, y + 6, 84, 120, 9)
    # patim curvo do lado em perfil
    for i in range(80):
        t = i / 79; xx = x - 39 + t * 36; yy = y - 33 + (1 - (1 - t) ** 2) * 39
        for k in range(4): px(c, int(xx), int(yy) + k, T[4] if k == 0 else T[3] if k < 3 else T[0])
    for i in range(30):
        xx = x - 3 + i; px(c, xx, y + 6, T[4]); px(c, xx, y + 7, T[3]); px(c, xx, y + 8, T[0])
    for i in range(16): px(c, x + 21 + i // 2, y - 9 + i // 1.2, T[3]); px(c, x + 22 + i // 2, y - 9 + i // 1.2, T[1])
    # perfil esquerdo: montante, braço inclinado, perna
    poste(c, x - 36, y - 93, y - 27, 6)
    rect(c, x - 39, y - 93, 12, 6, T[3]); hl(c, x - 39, y - 93, 12, T[5])
    for i in range(18):
        for k in range(5): px(c, x - 36 + i, y - 72 + i // 2 + k, T[5] if k == 0 else T[4] if k < 3 else T[1])
    for i in range(14): px(c, x - 33 + i // 2, y - 24 + i, T[2]); px(c, x - 32 + i // 2, y - 24 + i, T[3])
    # encosto de palhinha com travessa curva
    poste(c, x - 18, y - 108, y - 33, 6); poste(c, x + 18, y - 108, y - 33, 6, T, 2)
    for i in range(48):
        yy = y - 114 + int(3 * math.sin(i / 47 * math.pi)) * -1
        for k in range(9): px(c, x - 21 + i, yy + k, T[5] if k < 2 else T[3] if k < 7 else T[1])
    palha(c, x - 12, y - 105, 30, 54)
    vl(c, x - 12, y - 105, 54, T[1]); vl(c, x + 17, y - 105, 54, T[1]); hl(c, x - 12, y - 51, 30, T[1])
    palha(c, x - 24, y - 54, 51, 21)
    # almofada de retalho
    for yy in range(y - 54, y - 45):
        for xx in range(x - 15, x + 21):
            k = 4 if yy < y - 51 else 3 if yy < y - 47 else 2
            q = ((xx - x) // 9 + (yy - y) // 4) % 3
            col = (RD, rampa7(K.AZUL), ST)[q][k]
            px(c, xx, yy, col)
    for xx in range(x - 15, x + 21, 9): vl(c, xx, y - 54, 9, S[3])
    tabua(c, x - 24, y - 33, 51, 6, T, 3); hl(c, x - 24, y - 27, 51, T[0])
    poste(c, x - 21, y - 27, y - 3); poste(c, x + 18, y - 27, y - 3, 6, T, 2)
    rect(c, x + 24, y - 72, 12, 6, T[3]); hl(c, x + 24, y - 72, 12, T[5]); poste(c, x + 27, y - 66, y - 33, 6, T, 2)

# ------------------------------------------------------------------ guarda-roupa com espelho
def armario(c, x, y):
    w, h = 108, 168; x0 = x - w // 2; rg = random.Random(9)
    sombra(c, x, y + 1, w + 12, 130, 9)
    for lx in (x0 + 3, x0 + w - 12):
        rect(c, lx, y - 12, 9, 12, T[1]); vl(c, lx, y - 12, 12, T[3]); hl(c, lx, y - 1, 9, T[0])
        for k in range(3): hl(c, lx + 1 + k, y - 12 + k * 3, 9 - 2 - 2 * k, T[2])               # pé recortado
    # face de cima, com pó
    tp = rampa7([mix(a, b, .45) for a, b in zip(I.TIMB, I.TIMB[1:] + [I.TIMB[-1]])])
    rect(c, x0 - 3, y - h - 27, w + 6, 27, tp[3]); veio(c, x0 - 3, y - h - 26, w + 6, 25, tp, rg, dens=0.12)
    for _ in range(40): px(c, rg.randint(x0, x0 + w - 1), rg.randint(y - h - 25, y - h - 2), mix(tp[3], S[3], .25))
    hl(c, x0 - 3, y - h - 27, w + 6, T[2]); vl(c, x0 - 3, y - h - 27, 27, T[5]); vl(c, x0 + w + 2, y - h - 27, 27, T[2])
    for yy in range(y - h - 27, y - h - 21): hl(c, x0 - 3, yy, w + 6, T[2], 60)
    # corpo
    rect(c, x0, y - h, w, h - 12, T[3]); vl(c, x0, y - h, h - 12, T[5]); vl(c, x0 + 1, y - h, h - 12, T[4]); vl(c, x0 + w - 1, y - h, h - 12, T[1]); vl(c, x0 + w - 2, y - h, h - 12, T[2])
    # cornija com friso
    rect(c, x0 - 3, y - h, w + 6, 12, T[3]); hl(c, x0 - 3, y - h, w + 6, T[6]); hl(c, x0 - 3, y - h + 1, w + 6, T[5]); hl(c, x0 - 3, y - h + 5, w + 6, T[2]); hl(c, x0 - 3, y - h + 6, w + 6, T[4])
    hl(c, x0 - 3, y - h + 10, w + 6, T[1]); hl(c, x0 - 3, y - h + 11, w + 6, T[0])
    for xx in range(x0, x0 + w, 6): px(c, xx + 3, y - h + 8, T[1])                                   # dentículos
    # portas
    for i, dx0 in enumerate((x0 + 6, x0 + w // 2 + 3)):
        dw = w // 2 - 9
        caixa(c, dx0, y - h + 18, dw, h - 72, T, face=3)
    # espelho (porta esquerda), bisotado, com reflexo da janela
    mx, my, mw, mh = x0 + 12, y - h + 27, w // 2 - 21, 72
    rect(c, mx - 3, my - 3, mw + 6, mh + 6, T[1]); hl(c, mx - 3, my + mh + 2, mw + 6, T[4])
    for yy in range(my, my + mh):
        for xx in range(mx, mx + mw):
            t = (yy - my) / mh
            px(c, xx, yy, mix((136, 166, 184), (176, 200, 212), 0.5 + 0.4 * math.sin(t * 3)))
    for k in range(-6, 24):                                                                           # faixas de reflexo
        for j in range(6):
            xx = mx + 3 + k + j; yy = my + mh - 6 - int(k * 2.6)
            for d in range(3):
                if mx <= xx < mx + mw and my <= yy + d < my + mh: px(c, xx, yy + d, (214, 232, 240))
    vl(c, mx, my, mh, (226, 240, 246)); hl(c, mx, my, mw, (100, 126, 146)); vl(c, mx + mw - 1, my, mh, (106, 132, 150))
    for _ in range(30): px(c, mx + rg.randint(0, mw - 1), my + mh - rg.randint(1, 12), (112, 130, 140))   # espelho manchado embaixo
    # almofada entalhada (porta direita) com losango
    rx, ry, rw_, rh_ = x0 + w // 2 + 12, y - h + 27, w // 2 - 21, 72
    painel(c, rx, ry, rw_, rh_, T, rg)
    cx_, cy_ = rx + rw_ // 2, ry + rh_ // 2
    for yy in range(-18, 19):
        ww = int(12 * (1 - abs(yy) / 18))
        for xx in range(-ww, ww + 1):
            k = 1 if xx > 0 and yy > 0 else 4 if xx < 0 and yy < 0 else 2
            if abs(xx) == ww: k = 0 if xx > 0 else 5
            px(c, cx_ + xx, cy_ + yy, T[k])
    rect(c, x0 + w // 2 - 3, y - h + 18, 6, h - 72, T[0]); vl(c, x0 + w // 2 - 2, y - h + 18, h - 72, T[2])
    for hx in (x0 + w // 2 - 9, x0 + w // 2 + 6):                                                   # puxadores de latão
        rect(c, hx, y - 102, 3, 15, BR[3]); vl(c, hx, y - 102, 15, BR[5]); px(c, hx + 1, y - 103, BR[6]); px(c, hx + 1, y - 87, BR[1])
    vl(c, x0 + 6, y - 99, 6, T[1]); vl(c, x0 + 6, y - 72, 6, T[1])                                  # dobradiças
    # gavetas
    for i, dx0 in enumerate((x0 + 6, x0 + w // 2 + 3)):
        dw = w // 2 - 9
        caixa(c, dx0, y - 45, dw, 27, T, face=3); veio(c, dx0 + 2, y - 43, dw - 4, 23, T, rg, dens=0.2)
        rect(c, dx0 + dw // 2 - 6, y - 33, 12, 3, BR[3]); hl(c, dx0 + dw // 2 - 6, y - 33, 12, BR[5]); px(c, dx0 + dw // 2, y - 34, BR[6])
    rect(c, x0, y - 15, w, 3, T[0]); hl(c, x0, y - 18, w, T[1])

# ------------------------------------------------------------------ filtro de barro no suporte de madeira (igual ao antigo: pote embaixo, caneca na frente)
def talha(c, x, y):
    w = 66; x0 = x - w // 2; rg = random.Random(4)
    sombra(c, x, y + 1, w + 12, 120, 8)
    for lx in (x0 + 3, x0 + w - 12): poste(c, lx, y - 48, y, 9); hl(c, lx, y - 2, 9, T[0])
    tabua(c, x0 + 9, y - 21, w - 18, 6, T, 3)
    # pote de barro de reserva na prateleira de baixo
    elipse(c, x0 + 22, y - 31, 12, 11, CL, tons=(1, 2, 2, 3, 4))
    elipse(c, x0 + 22, y - 41, 8, 3, CL, borda=False, tons=(1, 1, 2, 2, 3)); hl(c, x0 + 16, y - 42, 12, CL[4])
    for _ in range(14): px(c, x0 + 22 + rg.randint(-9, 9), y - 31 + rg.randint(-8, 8), CL[1])
    tabua(c, x0, y - 57, w, 9, T, 3); hl(c, x0, y - 49, w, T[0])                                     # saia
    tp = rampa7([mix(a, b, .5) for a, b in zip(I.TIMB, I.TIMB[1:] + [I.TIMB[-1]])])
    rect(c, x0 - 3, y - 81, w + 6, 24, tp[3]); veio(c, x0 - 3, y - 80, w + 6, 22, tp, rg, dens=0.35)
    hl(c, x0 - 3, y - 81, w + 6, T[2]); vl(c, x0 - 3, y - 81, 24, T[5]); vl(c, x0 + w + 2, y - 81, 24, T[2]); hl(c, x0 - 3, y - 58, w + 6, T[5])
    # corpo cerâmico (mesmo contorno: ombro largo, afina para baixo), borda e tampa de madeira
    fx = x - 12; fb = y - 72
    for yy in range(fb - 42, fb):
        t = (yy - (fb - 42)) / 42
        hw = 21 + 3 * math.sin(min(1, t * 1.6) * math.pi / 2) - (t > 0.55) * (t - 0.55) * 12
        for xx in range(int(fx - hw), int(fx + hw) + 1):
            u = (xx - fx) / hw
            k = 4 if u < -0.6 else 3 if u < -0.15 else 2 if u < 0.45 else 1
            if -0.5 < u < -0.4 and 0.15 < t < 0.8: k = 5
            px(c, xx, yy, CL[k])
    for xx in range(int(fx - 22), int(fx + 22)): px(c, xx, fb - 24, CL[2]); px(c, xx, fb - 23, CL[4])   # friso do torno
    for _ in range(40):
        xx, yy = fx + rg.randint(-18, 18), fb - rg.randint(3, 40)
        if c[yy, xx, 3]: px(c, xx, yy, mix(tuple(c[yy, xx, :3]), (60, 30, 24), 0.35))
    rect(c, fx - 24, fb - 51, 48, 9, CL[3]); hl(c, fx - 24, fb - 51, 48, CL[5]); hl(c, fx - 24, fb - 50, 48, CL[4]); hl(c, fx - 24, fb - 43, 48, CL[1]); vl(c, fx - 24, fb - 51, 9, CL[5]); vl(c, fx + 23, fb - 51, 9, CL[1])
    elipse(c, fx, fb - 55, 18, 4, T, tons=(3, 4, 4, 5, 6)); rect(c, fx - 18, fb - 57, 36, 6, T[3]); hl(c, fx - 18, fb - 60, 36, T[5]); elipse(c, fx, fb - 60, 18, 3.5, T, borda=False, tons=(4, 5, 5, 6, 6))
    for k in range(3): veio(c, fx - 16, fb - 61, 32, 4, T, rg, dens=0.5)
    caixa(c, fx - 3, fb - 66, 6, 6, T, face=3)                                                      # pegador
    # torneira de latão e gota
    rect(c, fx - 6, fb - 18, 12, 6, BR[3]); hl(c, fx - 6, fb - 18, 12, BR[5]); hl(c, fx - 6, fb - 13, 12, BR[1])
    rect(c, fx - 3, fb - 12, 6, 6, BR[2]); vl(c, fx - 3, fb - 12, 6, BR[4]); px(c, fx, fb - 5, (176, 208, 228)); px(c, fx, fb - 4, (150, 190, 214))
    rect(c, fx - 1, fb - 24, 3, 6, BR[3])
    # caneca esmaltada sob a torneira, na frente
    mx, my = fx - 6, y - 63
    rect(c, mx, my - 15, 15, 15, EN[4]); vl(c, mx, my - 15, 15, EN[5]); vl(c, mx + 1, my - 15, 15, EN[5]); vl(c, mx + 13, my - 15, 15, EN[2]); vl(c, mx + 14, my - 15, 15, EN[1]); hl(c, mx, my - 1, 15, EN[1])
    hl(c, mx, my - 15, 15, EN[6]); hl(c, mx + 1, my - 14, 13, (40, 44, 60))
    for k in range(9): px(c, mx + 15 + (1 if 2 < k < 7 else 0) + (1 if 3 < k < 6 else 0), my - 12 + k, EN[3])
    hl(c, mx, my - 1, 15, IR[1]); px(c, mx + 4, my - 8, (230, 236, 240)); px(c, mx + 9, my - 4, (40, 44, 60))   # esmalte lascado

# ------------------------------------------------------------------ costela-de-adão no vaso de barro, com os furos nas folhas
def planta(c, x, y):
    rg = random.Random(8)
    sombra(c, x, y + 1, 54, 110, 7)
    elipse(c, x, y - 6, 22, 5, CL, tons=(0, 1, 1, 2, 3))                                            # prato
    for yy in range(y - 42, y - 9):
        t = (yy - (y - 42)) / 33; hw = 18 - 3 * t
        for xx in range(int(x - hw), int(x + hw) + 1):
            u = (xx - x) / hw; k = 5 if u < -0.6 else 4 if u < -0.15 else 3 if u < 0.4 else 2 if u < 0.8 else 1
            px(c, xx, yy, CL[k])
    hl(c, x - 15, y - 21, 31, CL[1]); hl(c, x - 15, y - 20, 31, CL[3])
    rect(c, x - 21, y - 51, 43, 12, CL[3]); hl(c, x - 21, y - 51, 43, CL[5]); hl(c, x - 21, y - 40, 43, CL[1]); vl(c, x - 21, y - 51, 12, CL[5]); vl(c, x + 21, y - 51, 12, CL[1])
    rect(c, x - 18, y - 54, 37, 3, (62, 42, 34))
    for _ in range(12): px(c, x + rg.randint(-16, 16), y - 53 + rg.randint(0, 1), (90, 64, 48))
    bx, by = x, y - 54
    folhas = [(-74, 33, 12), (-46, 48, 15), (-20, 63, 15), (4, 72, 15), (28, 60, 15), (52, 45, 12), (74, 30, 12)]
    for ang, L, W in sorted(folhas, key=lambda t: -abs(t[0])):
        a = math.radians(ang); pts = []
        for i in range(31):
            t = i / 30; pxx = bx + math.sin(a) * L * t; pyy = by - math.cos(a) * L * t + (L * .45 * t * t if abs(ang) > 40 else L * .18 * t * t)
            pts.append((pxx, pyy, t))
        # pecíolo
        for (p, q, t) in pts[:10]: px(c, int(p), int(q), LF[2]); px(c, int(p) + 1, int(q), LF[3])
        # limbo: largo, recortado em tiras na borda e com furos perto da nervura
        nx, ny = math.cos(a), math.sin(a)
        for (p, q, t) in pts[8:]:
            tt = (t - 0.25) / 0.75
            wv = W * math.sin(math.pi * min(1, tt * 1.02)) ** .7
            for s in np.linspace(-wv, wv, int(wv * 2.4) + 2):
                xx, yy = int(round(p + nx * s)), int(round(q + ny * s * 0.35))
                frac = abs(s) / max(1, wv)
                corte = frac > 0.62 and int(tt * 14) % 3 == 0                                    # recortes da borda
                furo = 0.28 < frac < 0.42 and int(tt * 11) % 3 == 1                               # fenestras
                if corte or furo: continue
                lado = s < 0
                k = (4 if lado else 3) if ang < 10 else (3 if lado else 2)
                if frac > 0.85: k -= 1
                px(c, xx, yy, LF[max(1, k)])
        for (p, q, t) in pts[8:]: px(c, int(p), int(q), LF[5] if ang < 10 else LF[4])       # nervura

# ------------------------------------------------------------------ cama de solteiro com colcha de retalhos
def cama(c, x, y):
    w, dep = 84, 99; x0 = x - w // 2; top = y - 36; rg = random.Random(2)
    sombra(c, x + 3, y + 1, w + 12, 120, 8)
    # cabeceira com balaústres
    cy0 = top - dep - 60
    caixa(c, x0, cy0, w, 66, T, face=2, borda=False)
    tabua(c, x0 - 3, cy0, w + 6, 9, T, 3)
    for k in range(4): torneado(c, x0 + 9 + k * 21, cy0 + 12, cy0 + 60, 6)
    vl(c, x0, cy0, 66, T[4]); vl(c, x0 + w - 1, cy0, 66, T[1])
    # lençol e travesseiro
    rect(c, x0, top - dep, w, dep, S[2])
    px0, py0, pw, ph = x0 + 9, top - dep + 3, w - 18, 24
    for yy in range(py0, py0 + ph):
        for xx in range(px0, px0 + pw):
            u, v = (xx - px0) / pw, (yy - py0) / ph
            if (u < .06 or u > .94) and (v < .15 or v > .85): continue
            k = 5 if v < .3 else 4 if v < .7 else 3
            if u > .85: k -= 1
            px(c, xx, yy, S[k])
    for k in range(4): px(c, px0 + 20 + k * 3, py0 + 10 + k, S[3]); px(c, px0 + pw - 24 + k * 2, py0 + 14 - k, S[3])   # vincos
    hl(c, px0 + 3, py0 + ph, pw - 6, S[1])
    hl(c, x0 + 6, top - dep + 30, w - 12, S[2])
    # colcha: retalhos de 18 px com estampas, pesponto e queda lateral
    est = [(178, 80, 70), (206, 176, 108), (112, 136, 124), (222, 214, 194), (98, 118, 148), (180, 128, 98)]
    k = 0
    for gy in range(top - dep + 33, top - 3, 15):
        hh = min(15, top - 3 - gy)
        for gx in range(x0 + 6, x0 + w - 6, 18):
            col = mix(est[(k * 5 + k // 3) % 6], (236, 224, 200), .22); k += 1
            R_ = rampa7([mix(col, (30, 20, 40), .35), mix(col, (30, 20, 40), .18), col, mix(col, (255, 244, 220), .15), mix(col, (255, 244, 220), .3)])
            for yy in range(gy, gy + hh):
                for xx in range(gx, gx + 18):
                    u, v = xx - gx, yy - gy; q = k % 4
                    kk = 3
                    if q == 0 and (u + v) % 6 < 2: kk = 4                              # listrado
                    elif q == 1 and u % 6 in (2, 3) and v % 6 in (2, 3): kk = 1        # bolinha
                    elif q == 2 and (u // 3 + v // 3) % 2: kk = 2                      # xadrez
                    if v == 0: kk = 4
                    if v == hh - 1 or u == 17: kk = 1
                    px(c, xx, yy, R_[kk])
            for xx in range(gx + 2, gx + 16, 3): px(c, xx, gy + 2, mix(col, (250, 240, 220), .5))          # pesponto
    for gy in range(top - dep + 33, top - 3):
        px(c, x0, gy, (70, 52, 58)); px(c, x0 + 1, gy, (110, 92, 92)); for_ = None
        for j in range(5): px(c, x0 + w - 6 + j, gy, mix((150, 120, 110), (30, 20, 40), .2 + j * .1))
    hl(c, x0 + 6, top - dep + 32, w - 12, S[2])
    tabua(c, x0, top - 3, w, 9, T, 3)
    rect(c, x0 - 3, top + 6, w + 6, 30, T[2]); hl(c, x0 - 3, top + 6, w + 6, T[5]); hl(c, x0 - 3, top + 7, w + 6, T[4]); hl(c, x0 - 3, y - 2, w + 6, T[0])
    painel(c, x0 + 9, top + 12, w - 18, 18, T, rg)
    for lx in (x0, x0 + w - 9): rect(c, lx, y - 36, 9, 36, T[2]); vl(c, lx, y - 36, 36, T[4]); vl(c, lx + 8, y - 36, 36, T[1])

# ------------------------------------------------------------------ criado-mudo com rádio de pilha e óculos
def criado(c, x, y):
    w = 39; x0 = x - w // 2; rg = random.Random(6)
    sombra(c, x, y + 1, w + 9)
    for lx in (x0 + 3, x0 + w - 9): rect(c, lx, y - 9, 6, 9, T[1]); vl(c, lx, y - 9, 9, T[3])
    caixa(c, x0, y - 51, w, 42, T, face=3)
    caixa(c, x0 + 6, y - 42, w - 12, 15, T, face=4); rect(c, x - 2, y - 36, 4, 3, BR[3]); px(c, x - 1, y - 36, BR[5])
    rect(c, x0 + 6, y - 24, w - 12, 12, T[1]); hl(c, x0 + 6, y - 24, w - 12, T[0])
    tabua(c, x0 - 2, y - 54, w + 4, 4, T, 4)
    # rádio de pilha: caixa escura, tela de alto-falante, dial, antena
    caixa(c, x0 + 3, y - 75, 27, 21, IR, face=2)
    for xx in range(x0 + 6, x0 + 18, 2): vl(c, xx, y - 70, 12, ST[2]); vl(c, xx + 1, y - 70, 12, ST[3])
    elipse(c, x0 + 24, y - 66, 3, 3, IR, tons=(4, 5, 6, 6, 6)); hl(c, x0 + 20, y - 59, 8, ST[4])
    px(c, x0 + 26, y - 59, RD[4])
    for k in range(15): px(c, x0 + 25 + k // 3, y - 76 - k, IR[5])
    # óculos dobrados
    for ox in (x0 + 31, x0 + 37):
        for a in range(0, 360, 30): px(c, int(ox + 2.5 * math.cos(math.radians(a))), int(y - 58 + 1.5 * math.sin(math.radians(a))), IR[4])
    hl(c, x0 + 33, y - 58, 3, IR[4])

# ------------------------------------------------------------------ fogão de quatro bocas
def fogao(c, x, y):
    w = 60; x0 = x - 30
    sombra(c, x, y + 1, w + 9, 120, 7)
    for lx in (x0 + 3, x0 + w - 12): rect(c, lx, y - 9, 9, 9, IR[1]); hl(c, lx, y - 9, 9, IR[3])
    # espelho traseiro esmaltado
    caixa(c, x0, y - 105, w, 15, S, face=3); hl(c, x0 + 3, y - 99, w - 6, S[2])
    # tampo de ferro com quatro queimadores e grelhas
    rect(c, x0, y - 90, w, 27, IR[2]); hl(c, x0, y - 90, w, IR[4]); vl(c, x0, y - 90, 27, IR[3]); vl(c, x0 + w - 1, y - 90, 27, IR[1])
    for bx, by in ((x0 + 15, y - 81), (x0 + 45, y - 81), (x0 + 15, y - 72), (x0 + 45, y - 72)):
        elipse(c, bx, by, 10, 4, IR, tons=(0, 0, 1, 1, 1)); elipse(c, bx, by, 6, 2.5, IR, borda=False, tons=(3, 3, 4, 4, 5)); px(c, bx, by, IR[0])
        for a in (0, 90, 180, 270):
            for r in range(3, 11):
                px(c, int(bx + r * math.cos(math.radians(a + 45))), int(by + r * 0.4 * math.sin(math.radians(a + 45))) - 1, IR[5] if r < 5 else IR[4])
    # frente esmaltada creme
    caixa(c, x0, y - 63, w, 54, S, face=3)
    for i in range(4):                                                                               # botões
        bx = x0 + 10 + i * 13
        elipse(c, bx, y - 57, 3.5, 3.5, IR, tons=(1, 2, 3, 4, 5)); px(c, bx, y - 59, IR[6]); vl(c, bx, y - 59, 3, IR[0])
    hl(c, x0 + 9, y - 51, w - 18, IR[5]); hl(c, x0 + 9, y - 50, w - 18, IR[3])                    # puxador
    caixa(c, x0 + 6, y - 48, w - 12, 33, S, face=2)
    rect(c, x0 + 12, y - 42, w - 24, 18, IR[0]); hl(c, x0 + 12, y - 42, w - 24, IR[1])              # visor do forno
    for k in range(6): px(c, x0 + 15 + k, y - 40 + k, IR[3]); px(c, x0 + 18 + k, y - 40 + k, IR[2])
    hl(c, x0 + 3, y - 12, w - 6, S[1])
    for _ in range(10): px(c, x0 + random.Random(1).randint(3, w - 4), y - 61, IR[1])

def panela(c, x, y):
    rect(c, x - 12, y - 18, 27, 18, AL[3]); vl(c, x - 12, y - 18, 18, AL[5]); vl(c, x - 11, y - 18, 18, AL[4]); vl(c, x + 14, y - 18, 18, AL[1]); vl(c, x + 13, y - 18, 18, AL[2]); hl(c, x - 12, y - 1, 27, AL[1])
    vl(c, x - 7, y - 16, 14, AL[6])
    elipse(c, x + 1, y - 20, 16, 4, AL, tons=(2, 3, 4, 5, 6)); elipse(c, x + 1, y - 23, 3, 2, IR, tons=(2, 3, 4, 4, 4))
    rect(c, x + 18, y - 18, 9, 3, IR[1]); rect(c, x - 24, y - 18, 9, 3, IR[1])

def cafeteira(c, x, y):
    for yy in range(y - 24, y):
        t = (yy - (y - 24)) / 24; hw = 6 + 3 * t
        for xx in range(int(x - hw), int(x + hw) + 1):
            u = (xx - x) / hw; px(c, xx, yy, EN[5 if u < -0.5 else 4 if u < 0 else 3 if u < 0.5 else 2])
    elipse(c, x, y - 25, 7, 2.5, EN, tons=(3, 4, 5, 5, 6)); caixa(c, x - 2, y - 30, 4, 4, IR, face=2, borda=False)
    for k in range(6): px(c, x - 9 - k, y - 22 - k // 2, EN[3]); px(c, x - 9 - k, y - 21 - k // 2, EN[2])
    for k in range(15): px(c, x + 10 + (1 if 3 < k < 12 else 0), y - 21 + k, IR[1])
    hl(c, x - 8, y - 2, 17, EN[1]); px(c, x - 4, y - 12, (240, 246, 248))

# ------------------------------------------------------------------ prateleira de louças
def prateleira(c, x, y):
    x0 = x - 51; rg = random.Random(12)
    tabua(c, x0, y - 9, 102, 9, T, 3, rg, 0.4)
    for bx in (x0 + 12, x0 + 84):
        for k in range(15):
            ww = int(9 * (1 - k / 15)); hl(c, bx, y + k, ww, T[2]); px(c, bx, y + k, T[4])
    sombra(c, x, y + 3, 96, 60, 5)
    for k in range(5): elipse(c, x0 + 15, y - 13 - k * 3, 12, 3, S, tons=(3, 4, 5, 6, 6)); hl(c, x0 + 4, y - 13 - k * 3, 22, S[2])   # pilha de pratos
    for k in range(3):                                                                                # canecas esmaltadas penduradas na beira
        mx = x0 + 39 + k * 15
        caixa(c, mx, y - 21, 12, 12, EN, face=4); hl(c, mx + 1, y - 20, 10, EN[6]); hl(c, mx, y - 10, 12, EN[1])
        for j in range(5): px(c, mx + 12 + (1 if 0 < j < 4 else 0), y - 19 + j, EN[3])
        px(c, mx + 3, y - 15, (232, 236, 240))
    caixa(c, x0 + 84, y - 24, 15, 15, CL, face=3)                                                    # pote com colheres de pau
    for k, col in enumerate((T[4], ST[4], T[5], ST[3])):
        vl(c, x0 + 86 + k * 3, y - 36, 12, col); px(c, x0 + 86 + k * 3, y - 37, col); px(c, x0 + 87 + k * 3, y - 37, col)

# ------------------------------------------------------------------ oratório (porta aberta, estampa do Senhor do Bonfim, fitas, flor)
def oratorio(c, x, y):
    w, h = 72, 108; x0 = x - w // 2; rg = random.Random(14)
    caixa(c, x0, y - h, w, h, T, face=3)
    rect(c, x0 - 3, y - h - 6, w + 6, 9, T[3]); hl(c, x0 - 3, y - h - 6, w + 6, T[5]); hl(c, x0 - 3, y - h + 2, w + 6, T[1])
    for k in range(12):                                                                                # frontão curvo
        ww = int((w // 2) * math.sqrt(1 - (k / 12) ** 2)); hl(c, x - ww, y - h - 7 - k, 2 * ww, T[3] if k < 10 else T[4])
    px(c, x, y - h - 21, BR[5]); vl(c, x, y - h - 26, 5, BR[4]); hl(c, x - 2, y - h - 24, 5, BR[4])  # cruzinha
    rect(c, x0 + 6, y - h + 9, w - 12, h - 36, (88, 112, 128))
    for yy in range(y - h + 9, y - 27):
        for xx in range(x0 + 6, x0 + w - 6):
            d = math.hypot(xx - x, (yy - (y - 50)) * 0.8) / 60
            px(c, xx, yy, mix((60, 80, 100), (120, 140, 150), max(0, 0.7 - d)))
    # estampa: Senhor do Bonfim, manto e braços abertos, moldura dourada
    fx, fy_ = x0 + 21, y - h + 15
    rect(c, fx - 3, fy_ - 3, 36, 51, BR[4]); hl(c, fx - 3, fy_ - 3, 36, BR[6]); vl(c, fx + 32, fy_ - 3, 51, BR[2]); hl(c, fx - 3, fy_ + 47, 36, BR[2])
    for yy in range(fy_, fy_ + 45):
        for xx in range(fx, fx + 30): px(c, xx, yy, mix((226, 210, 170), (200, 180, 140), (yy - fy_) / 45))
    for a in range(0, 360, 20):                                                                         # resplendor
        for r in range(9, 13): px(c, int(fx + 15 + r * math.cos(math.radians(a))), int(fy_ + 9 + r * math.sin(math.radians(a))), (226, 190, 80))
    elipse(c, fx + 15, fy_ + 9, 4, 5, rampa7([(150, 100, 80), (180, 128, 98), (200, 150, 112), (220, 172, 132), (236, 196, 160)]), tons=(1, 2, 3, 4, 4))
    hl(c, fx + 12, fy_ + 4, 7, (90, 60, 50))
    for yy in range(fy_ + 15, fy_ + 42):                                                                 # manto azul abrindo para baixo
        t = (yy - fy_ - 15) / 27; hw = 5 + 9 * t
        for xx in range(int(fx + 15 - hw), int(fx + 15 + hw) + 1):
            u = (xx - fx - 15) / hw; px(c, xx, yy, (70, 100, 150) if u < -0.3 else (92, 124, 168) if u < 0.4 else (64, 88, 136))
    for k in range(10): px(c, fx + 5 + k, fy_ + 17 - k // 3, (200, 150, 112)); px(c, fx + 25 - k, fy_ + 17 - k // 3, (200, 150, 112))   # braços
    rect(c, fx + 13, fy_ + 18, 5, 9, (232, 226, 210))
    # prateleirinha interna
    tabua(c, x0 + 6, y - 30, w - 12, 6, T, 4)
    # porta aberta, vista de lado, com fitas do Bonfim
    for i in range(24):
        t = i / 23; yy0 = y - h + 6 - int(6 * (1 - t)); yy1 = y - 24 + int(6 * (1 - t))
        vl(c, x0 - 21 + i, yy0, yy1 - yy0, T[1] if i < 20 else T[2])
    vl(c, x0 - 21, y - h, h - 18, T[3])
    for k, col in enumerate(((70, 130, 170), (214, 170, 60), (180, 70, 66), (226, 226, 214), (96, 150, 110))):
        x_ = x0 - 18 + k * 3; L = 30 + (k % 3) * 6
        for j in range(L): px(c, x_ + int(math.sin(j / 7 + k)), y - h + 18 + k * 3 + j, col); px(c, x_ + 1 + int(math.sin(j / 7 + k)), y - h + 18 + k * 3 + j, mix(col, (30, 20, 40), .25))
    # prateleira de baixo com vasinho de flor
    rect(c, x0 - 3, y - 24, w + 6, 9, T[3]); hl(c, x0 - 3, y - 24, w + 6, T[5]); hl(c, x0 - 3, y - 16, w + 6, T[0])
    for j in range(9):
        for i in range(w + 6):
            if (i + j) % 2 == 0: px(c, x0 - 3 + i + 3, y - 15 + j, DK, 60 - j * 6)
    caixa(c, x0 + w - 24, y - 42, 15, 18, CL, face=3)
    vl(c, x0 + w - 18, y - 57, 15, LF[2]); px(c, x0 + w - 19, y - 50, LF[3]); px(c, x0 + w - 17, y - 47, LF[3])
    elipse(c, x0 + w - 20, y - 60, 3.5, 3.5, S, tons=(4, 5, 6, 6, 6)); elipse(c, x0 + w - 13, y - 58, 3.5, 3.5, RD, tons=(3, 4, 5, 5, 5))

# ------------------------------------------------------------------ retrato oval da mãe
def retrato(c, x, y):
    cy = y - 32
    elipse(c, x, cy, 27, 34, T, tons=(1, 2, 3, 4, 5))
    for a in range(0, 360, 4):
        r1x, r1y = 25, 32
        px(c, int(x + r1x * math.cos(math.radians(a))), int(cy + r1y * math.sin(math.radians(a))), T[5] if 180 < a < 300 else T[1])
    for yy in range(cy - 28, cy + 29):
        for xx in range(x - 21, x + 22):
            if ((xx - x) / 21) ** 2 + ((yy - cy) / 28) ** 2 <= 1:
                d = math.hypot((xx - x) / 21, (yy - cy) / 28)
                px(c, xx, yy, mix((206, 182, 140), (150, 122, 92), d ** 2))
    # ombros e vestido escuro
    for yy in range(cy + 6, cy + 29):
        t = (yy - cy - 6) / 22; hw = 8 + 12 * t
        for xx in range(int(x - hw), int(x + hw) + 1):
            if ((xx - x) / 21) ** 2 + ((yy - cy) / 28) ** 2 <= 1: px(c, xx, yy, (98, 80, 82) if xx < x + 4 else (80, 64, 68))
    hl(c, x - 5, cy + 7, 11, (226, 214, 190)); px(c, x, cy + 9, (226, 214, 190))                           # gola
    elipse(c, x, cy - 6, 9, 11, rampa7([(120, 84, 66), (150, 108, 82), (172, 128, 96), (190, 148, 112), (206, 168, 130)]), tons=(1, 2, 3, 3, 4))
    for yy in range(cy - 21, cy - 7):                                                                       # lenço branco amarrado
        t = (yy - cy + 21) / 14; hw = 10 + 2 * math.sin(t * 3)
        for xx in range(int(x - hw), int(x + hw) + 1):
            if yy < cy - 12 or abs(xx - x) > 7: px(c, xx, yy, (236, 228, 208) if xx < x + 3 else (214, 202, 178))
    px(c, x - 3, cy - 6, (60, 40, 36)); px(c, x + 3, cy - 6, (60, 40, 36)); px(c, x - 3, cy - 7, (100, 70, 60)); px(c, x + 3, cy - 7, (100, 70, 60))
    vl(c, x, cy - 4, 3, (150, 108, 82)); hl(c, x - 2, cy + 1, 5, (140, 80, 70))
    for xx in range(x - 21, x + 22):                                                                         # vidro: reflexo diagonal
        for k in range(3):
            yy = cy - 20 + (xx - x) // 2 + k * 1
            if ((xx - x) / 21) ** 2 + ((yy - cy) / 28) ** 2 <= 0.9 and xx < x - 6: px(c, xx, yy, (255, 255, 255), 60)
    vl(c, x, y - 70, 6, IR[3]); px(c, x, y - 71, IR[5])

def foto_forno(c, x, y):
    w, h = 45, 33; x0 = x - w // 2
    caixa(c, x0 - 3, y - h - 3, w + 6, h + 6, T, face=3)
    for yy in range(y - h, y):
        for xx in range(x0, x0 + w): px(c, xx, yy, mix((214, 196, 158), (176, 154, 120), ((xx - x0) + (yy - y + h)) / (w + h)))
    hl(c, x0, y - h, w, (236, 226, 200)); vl(c, x0, y - h, h, (236, 226, 200))
    for yy in range(y - 27, y - 5):                                                                            # forno de lenha, boca em arco
        t = (yy - (y - 27)) / 22; hw = 9 + 3 * min(1, t * 2)
        for xx in range(int(x0 + 18 - hw), int(x0 + 18 + hw) + 1): px(c, xx, yy, (110, 84, 70) if t < 0.3 else (96, 72, 60))
    for yy in range(y - 18, y - 5):
        hw = 5 * math.sqrt(max(0, 1 - ((yy - (y - 5)) / 13) ** 2))
        for xx in range(int(x0 + 18 - hw), int(x0 + 18 + hw) + 1): px(c, xx, yy, (50, 36, 32))
    rect(c, x0 + 32, y - 24, 6, 6, (150, 112, 90)); rect(c, x0 + 30, y - 18, 9, 13, (230, 224, 204)); vl(c, x0 + 30, y - 18, 13, (200, 190, 170))  # mulher de avental
    hl(c, x0 + 3, y - 5, w - 6, (120, 96, 80)); hl(c, x0 + 3, y - 4, w - 6, (140, 116, 96))
    vl(c, x, y - h - 9, 6, IR[3])

def sacola(c, x, y):
    rect(c, x - 3, y, 6, 6, IR[4]); px(c, x - 2, y + 1, IR[6]); vl(c, x, y + 6, 3, IR[2])
    BG = rampa7([(92, 72, 56), (128, 102, 76), (160, 132, 96), (186, 160, 120), (206, 184, 146)])
    for k in range(16):
        px(c, x - 12 + k // 3, y + 6 + k, S[2]); px(c, x + 12 - k // 3, y + 6 + k, S[2])
        px(c, x - 11 + k // 3, y + 6 + k, S[3]); px(c, x + 11 - k // 3, y + 6 + k, S[1])
    for yy in range(y + 21, y + 63):
        t = (yy - y - 21) / 42; bulge = int(3 * math.sin(t * math.pi))
        for xx in range(x - 18 - bulge, x + 18 + bulge):
            u = (xx - x) / (18 + bulge); k = 5 if u < -0.6 else 4 if u < 0 else 3 if u < 0.6 else 2
            if (xx + yy) % 5 == 0: k -= 1
            px(c, xx, yy, BG[k])
    hl(c, x - 18, y + 21, 36, BG[5]); hl(c, x - 18, y + 62, 36, BG[1])
    for yy in range(y + 33, y + 48):                                                                            # remendo com pesponto
        for xx in range(x - 9, x + 9): px(c, xx, yy, RD[3] if (xx // 3 + yy // 3) % 2 else RD[2])
    for xx in range(x - 9, x + 9, 2): px(c, xx, y + 32, S[5]); px(c, xx, y + 48, S[5])
    for yy in range(y + 33, y + 48, 2): px(c, x - 10, yy, S[5]); px(c, x + 9, yy, S[5])
    # chapéu de palha no mesmo prego
    elipse(c, x - 36, y + 18, 21, 7, ST, tons=(2, 3, 4, 4, 5))
    for a in range(0, 360, 15): px(c, int(x - 36 + 18 * math.cos(math.radians(a))), int(y + 18 + 5 * math.sin(math.radians(a))), ST[2])
    elipse(c, x - 36, y + 9, 12, 9, ST, tons=(2, 3, 4, 5, 5))
    for yy in range(y + 3, y + 15, 3): hl(c, x - 46, yy, 21, ST[2], 120)
    hl(c, x - 47, y + 12, 23, RD[3]); hl(c, x - 47, y + 13, 23, RD[2])

def cesto(c, x, y):
    elipse(c, x, y - 6, 16, 6, ST, tons=(1, 2, 3, 3, 4))
    for yy in range(y - 9, y - 1):
        for xx in range(x - 15, x + 16):
            if ((xx // 3) + (yy // 2)) % 2 == 0 and c[yy, xx, 3]: px(c, xx, yy, ST[2])
    for k, (dx, dy) in enumerate(((-6, -12), (4, -13), (-1, -16))):
        elipse(c, x + dx, y + dy, 6, 4, BR, tons=(2, 3, 4, 5, 6)); hl(c, x + dx - 3, y + dy - 1, 6, BR[6])
    for xx in range(x + 4, x + 16):                                                                                  # pano xadrez
        for yy in range(y - 12, y - 4):
            if xx - x > (yy - y + 12) // 2 + 4: px(c, xx, yy, RD[4] if ((xx // 3) + (yy // 3)) % 2 else S[5])

def domino(c, x, y):
    caixa(c, x - 9, y - 9, 18, 9, T, face=4)
    hl(c, x - 7, y - 7, 14, T[2])
    for (dx, dy) in ((12, -4), (18, -2), (15, -7)):
        rect(c, x + dx, y + dy, 6, 3, S[5]); hl(c, x + dx, y + dy + 2, 6, S[2]); px(c, x + dx + 1, y + dy + 1, IR[0]); px(c, x + dx + 4, y + dy + 1, IR[0])


# ------------------------------------------------------------------ parede: porta-janela, samambaia, lâmpada, reboco caído
def tijolinho(c, x0, y0, w, h, rg, mask):
    B = rampa7(I.BRICK) if hasattr(I, 'BRICK') else CL
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            if not mask(x, y): continue
            r_ = (y - y0) // 7; off = (r_ % 2) * 9
            junta = (y - y0) % 7 == 6 or (x - x0 + off) % 18 == 17
            px(c, x, y, mix(AM[3], CL[1], .4) if junta else CL[2 + ((x - x0 + off) // 18 + r_) % 3 // 2])

def parede(c, rg):
    YB, YT = K.YB * Z, I.YT * Z
    by = (K.YB - 30) * Z
    # reboco caído deixando o tijolo
    for (cx, cy, rx, ry) in ((100 * Z, (I.YT + 17) * Z, 21, 14), (396 * Z, (I.YT + 24) * Z, 14, 20)):
        borda = {}
        def m(x, y, cx=cx, cy=cy, rx=rx, ry=ry):
            a = math.atan2(y - cy, x - cx); rr = 1 + 0.25 * math.sin(a * 5 + cx) + 0.12 * math.sin(a * 11)
            return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= rr
        tijolinho(c, cx - rx * 2, cy - ry * 2, rx * 4, ry * 4, rg, m)
        for y in range(cy - ry * 2, cy + ry * 2):                                       # borda do reboco: aresta clara em cima, sombra embaixo
            for x in range(cx - rx * 2, cx + rx * 2):
                if m(x, y) and not m(x, y - 2): px(c, x, y - 2, AM[5]); px(c, x, y - 1, AM[4])
                if m(x, y) and not m(x, y + 1): px(c, x, y, mix(CL[0], DK, .3))
    # lâmpada nua: fio, bocal, bulbo com filamento e brilho
    lx = 176 * Z; ly = (I.YT + 6) * Z
    vl(c, lx, ly, 42, IR[1]); vl(c, lx + 1, ly, 42, IR[2])
    caixa(c, lx - 4, ly + 42, 10, 9, IR, face=2)
    for yy in range(ly + 51, ly + 69):
        t = (yy - ly - 51) / 18; hw = 4 + 5 * math.sin(min(1, t * 1.25) * math.pi * 0.75)
        for xx in range(int(lx + .5 - hw), int(lx + .5 + hw) + 1): px(c, xx, yy, (252, 236, 180) if xx < lx + 2 else (240, 214, 150))
    for k in range(5): px(c, lx - 2 + k, ly + 58 + (k % 2), (255, 250, 220))
    for r_, a_ in ((24, 40), (40, 22), (60, 12)):
        for yy in range(ly + 60 - r_, ly + 60 + r_):
            for xx in range(lx - r_, lx + r_):
                if (xx - lx) ** 2 + (yy - ly - 60) ** 2 <= r_ * r_ and (xx + yy) % 2 == 0 and c[yy, xx, 3] == 0: px(c, xx, yy, (255, 232, 170), a_)
    # porta-janela
    wx, ww, wt, wb = 224 * Z, 64 * Z, 46 * Z, (K.YB - 6) * Z; wh = wb - wt; lw = ww // 2
    rect(c, wx - 12, wt - 12, ww + 24, wh + 12, AM[5]); vl(c, wx + ww + 9, wt - 12, wh + 12, AM[2]); hl(c, wx - 12, wt - 12, ww + 24, AM[6]); vl(c, wx - 12, wt - 12, wh + 12, AM[5])
    for yy in range(wt, wb):
        for xx in range(wx, wx + ww): px(c, xx, yy, mix((136, 182, 222), (214, 228, 236), (yy - wt) / wh))
    # nuvem
    for (ncx, ncy, nr) in ((wx + 140, wt + 14, 9), (wx + 152, wt + 10, 11), (wx + 166, wt + 15, 8)):
        for yy in range(ncy - nr, ncy + nr):
            for xx in range(ncx - nr, ncx + nr):
                if (xx - ncx) ** 2 + ((yy - ncy) * 1.6) ** 2 <= nr * nr and yy < ncy + 3 and wx + lw <= xx < wx + ww: px(c, xx, yy, (246, 248, 250) if yy < ncy else (222, 232, 240))
    # sobrado rosa em frente, com telhado, janelas e varal
    fy = wt + 60
    RS = rampa7([(150, 92, 96), (184, 118, 116), (214, 150, 140), (228, 176, 162), (238, 204, 190)])
    for yy in range(fy, wb):
        for xx in range(wx, wx + ww): px(c, xx, yy, RS[3] if (xx * 7 + yy * 3) % 11 else RS[2])
    TL = rampa7([(108, 48, 40), (140, 62, 46), (176, 84, 58), (200, 110, 72), (220, 140, 96)])
    for yy in range(fy - 18, fy):
        for xx in range(wx, wx + ww): px(c, xx, yy, TL[3 if (xx // 6 + (yy - fy) // 4) % 2 else 2] if (yy - fy + 18) % 4 else TL[1])
    hl(c, wx, fy - 18, ww, TL[5]); hl(c, wx, fy, ww, TL[0]); hl(c, wx, fy + 1, ww, RS[1])
    for fxx in (wx + 24, wx + 102, wx + 156):
        caixa(c, fxx - 3, fy + 18, 27, 45, rampa7([(220, 214, 200), (232, 226, 210), (240, 236, 222), (246, 242, 232), (252, 250, 244)]), face=3, borda=False)
        rect(c, fxx, fy + 21, 21, 39, (70, 96, 90)); vl(c, fxx + 10, fy + 21, 39, (46, 66, 62))
        for yy in range(fy + 24, fy + 58, 4): hl(c, fxx + 1, yy, 9, (86, 116, 108)); hl(c, fxx + 11, yy, 9, (86, 116, 108))
    for k in range(ww):                                                                                     # varal com roupa
        yy = fy + 72 + int(6 * math.sin(k / ww * math.pi)); px(c, wx + k, yy, (90, 80, 84))
    for (dx, col, hh) in ((30, (214, 80, 70), 15), (54, (240, 236, 220), 12), (120, (80, 120, 170), 18), (138, (230, 200, 90), 12)):
        yy = fy + 72 + int(6 * math.sin(dx / ww * math.pi))
        rect(c, wx + dx, yy, 12, hh, col); vl(c, wx + dx + 11, yy, hh, mix(col, DK, .3))
    # folha esquerda fechada: veneziana verde de palhetas inclinadas
    VZ = rampa7(I.WOOD)
    rect(c, wx, wt, lw - 3, wh, VZ[3]); vl(c, wx, wt, wh, VZ[5]); vl(c, wx + 1, wt, wh, VZ[4]); vl(c, wx + lw - 4, wt, wh, VZ[1])
    for (y0, y1) in ((wt + 9, wt + wh // 2 - 6), (wt + wh // 2 + 6, wb - 9)):
        rect(c, wx + 9, y0, lw - 21, y1 - y0, VZ[1])
        for yy in range(y0, y1, 6):
            hl(c, wx + 9, yy, lw - 21, VZ[5]); hl(c, wx + 9, yy + 1, lw - 21, VZ[4]); hl(c, wx + 9, yy + 2, lw - 21, VZ[3]); hl(c, wx + 9, yy + 3, lw - 21, VZ[3]); hl(c, wx + 9, yy + 4, lw - 21, VZ[2]); hl(c, wx + 9, yy + 5, lw - 21, VZ[0])
        vl(c, wx + 8, y0, y1 - y0, VZ[0]); vl(c, wx + lw - 12, y0, y1 - y0, VZ[4])
    rect(c, wx, wt + wh // 2 - 6, lw - 3, 12, VZ[3]); hl(c, wx, wt + wh // 2 - 6, lw - 3, VZ[5]); hl(c, wx, wt + wh // 2 + 5, lw - 3, VZ[1])
    vl(c, wx + lw - 3, wt, wh, VZ[0]); vl(c, wx + lw - 2, wt, wh, DK)
    caixa(c, wx + lw - 15, wt + wh // 2 + 8, 6, 15, IR, face=4)                                          # tranqueta
    for yy in range(wt, wb):                                                                               # desgaste: tinta descascando embaixo
        for xx in range(wx + 2, wx + lw - 4):
            if yy > wb - 24 and rg.random() < 0.015: px(c, xx, yy, VZ[2])
    # guarda-corpo de ferro da sacada, visto pelo vão
    g0, g1 = wx + lw + 3, wx + ww - 30
    for gx in range(g0, g1, 12):
        vl(c, gx, wb - 66, 66, IR[1]); vl(c, gx + 1, wb - 66, 66, IR[2])
        for a in range(0, 360, 30):                                                                        # voluta
            px(c, int(gx + 6 + 4 * math.cos(math.radians(a))), int(wb - 40 + 6 * math.sin(math.radians(a))), IR[2])
    for yy, k in ((wb - 69, 4), (wb - 68, 3), (wb - 67, 2), (wb - 24, 2), (wb - 23, 1)): hl(c, g0, yy, g1 - g0, IR[k])
    # folha direita entreaberta, em perfil
    for yy in range(wt, wb):
        t = (yy - wt) / wh; xa = wx + ww - 30; xb = wx + ww
        top_off = int(12 * (1 - t)); 
        for xx in range(xa, xb):
            u = (xx - xa) / 30
            if yy < wt + 12 * u: continue
            if yy > wb - 15 * (1 - u): continue
            k = 2 if u < 0.15 else 1 if u < 0.85 else 0
            px(c, xx, yy, VZ[k])
        if (yy - wt) % 12 < 2:
            for xx in range(xa + 3, xb - 3): px(c, xx, yy + (xx - xa) // 3, VZ[0])
    vl(c, wx + ww - 30, wt, wh - 15, VZ[4]); vl(c, wx + ww - 29, wt, wh - 15, VZ[3])
    # soleira de pedra
    rect(c, wx - 18, wb, ww + 36, 12, PD[4]); hl(c, wx - 18, wb, ww + 36, PD[6]); hl(c, wx - 18, wb + 1, ww + 36, PD[5]); hl(c, wx - 18, wb + 11, ww + 36, PD[1])
    for _ in range(80): px(c, rg.randint(wx - 18, wx + ww + 17), rg.randint(wb + 2, wb + 10), PD[rg.choice((3, 5))])
    # samambaia num vaso de barro pendurado no batente
    sx, sy = wx - 9, wt
    vl(c, sx, sy, 39, IR[3]); px(c, sx - 1, sy, IR[5])
    for k in range(12): px(c, sx - 1 - k // 2, sy + 39 + k // 3, IR[3]); px(c, sx + 1 + k // 2, sy + 39 + k // 3, IR[3])
    elipse(c, sx, sy + 51, 14, 9, CL, tons=(1, 2, 3, 3, 4)); rect(c, sx - 15, sy + 42, 30, 5, CL[4]); hl(c, sx - 15, sy + 42, 30, CL[5]); hl(c, sx - 15, sy + 46, 30, CL[2])
    for k in range(13):
        a = math.radians(-100 + k * 17); L = 27 + (k % 4) * 7
        for i in range(L):
            t = i / L; xx = sx + math.sin(a) * L * t * 1.1; yy = sy + 44 - math.cos(a) * L * t * 0.4 + (t ** 1.8) * L * 0.9
            px(c, xx, yy, LF[3 if k % 2 else 4])
            if i % 3 == 0 and i > 3:                                                                       # folíolos dos dois lados
                ln = int(5 * (1 - t)) + 1
                for j in range(1, ln): px(c, xx + j * math.cos(a), yy - j * 0.5, LF[2 + (k % 2)]); px(c, xx - j * math.cos(a), yy + j * 0.4, LF[2])

def base():
    rg = random.Random(31)
    big = np.asarray(Image.open(OUT + 'base.png').convert('RGBA')).copy()
    by = (K.YB - 30) * Z
    for (xa, wa, ha) in ((K.X0 + 2, 46, 13), (210, 28, 9)):
        xa *= Z; wa *= Z; ha *= Z
        y0 = by - ha - 15
        big[y0:by - 5, xa - 6:xa + wa + 6] = big[y0 - 45:by - 50, xa - 6:xa + wa + 6]
        big[by - 5:by - 3, xa - 6:xa + wa + 6] = big[by - 50:by - 48, xa - 6:xa + wa + 6]          # tapa a mancha antiga com o reboco de cima
        for xx in range(xa, xa + wa):
            u = (xx - xa) / wa
            hh = int(ha * (0.5 + 0.5 * math.sin(u * math.pi)) + 4 * math.sin(xx / 9.0) + 2 * math.sin(xx / 3.7))
            for j in range(max(0, hh)):
                t = j / max(1, hh); f = 0.86 + 0.08 * t
                if j >= hh - 2: f = 0.78
                yy = by - 2 - j; big[yy, xx, :3] = (big[yy, xx, :3] * np.array((f, f * 0.98, f * 0.93))).astype(np.uint8)
    lay = novo(); parede(lay, rg)
    lay[..., :3] = np.clip(lay[..., :3] * np.array(E.AMB_INT), 0, 255).astype(np.uint8)
    out = Image.fromarray(big, 'RGBA'); out.alpha_composite(Image.fromarray(lay, 'RGBA'))
    # o sol da janela volta por cima do que foi redesenhado no piso perto da soleira
    out.save(OUT + 'base.png')

# ------------------------------------------------------------------ montagem
FEITOS = {
    'mesa_casa': mesa, 'cadeira_c_frente': cad_f, 'cadeira_c_costas': cad_b,
    'cadeira_c_dir': lambda c, x, y: cad_s(c, x, y, 'right'), 'cadeira_c_esq': lambda c, x, y: cad_s(c, x, y, 'left'),
    'balanco': balanco, 'armario_casa': armario, 'talha_barro': talha, 'planta_casa': planta, 'cama_casa': cama,
    'criado_radio': criado, 'fogao_casa': fogao, 'panela_casa': panela, 'cafeteira_casa': cafeteira,
    'prateleira_casa': prateleira, 'oratorio': oratorio, 'retrato_mae': retrato, 'foto_forno': foto_forno,
    'sacola_prego': sacola, 'cesto_pao': cesto, 'caixa_domino': domino,
}

def main():
    cat = {a['sprite']: a for a in json.load(open('../assets/objects/catalog_casa.json'))['assets']}
    off = {}
    for key, f in FEITOS.items():
        c = novo(O.CELL[0] * Z, O.CELL[1] * Z + 150); f(c, AX, AY)
        x0, y0 = salvar(c, key)
        anc = cat[key]['ancora']; bx, by = O.AXY[0] - anc[0], O.AXY[1] - anc[1]
        off[key] = [x0 - bx * Z, y0 - by * Z]
    # vela do oratório: sai da frente da estampa e vai para a prateleirinha de dentro, à esquerda do santo
    for k in ('vela_oratorio#0', 'vela_oratorio#1'): off[k] = [-25, 21]
    json.dump(off, open(OUT + 'offsets.json', 'w'))
    base()

if __name__ == '__main__':
    main()
