"""Padaria de 1991 redesenhada em alta (3x): forno de lenha, pilha de lenha, janela do quintal com a mangueira,
bancada de trabalho, estante, mesas e cadeiras. Cada objeto ocupa exatamente o lugar e o tamanho do original
(as colisões de layout.json continuam valendo). Desenha por cima de ../assets/hires/bakery_interior_base.png
(gerado por padaria_hires.py) e grava os props em ../assets/hires/. Rodar depois de padaria_hires.py e balcao_hibit.py."""
import math, random, json
import numpy as np
from PIL import Image
import interior as I
import estilo as E
from hibit import *

Z = 3
R = {k: rampa7(getattr(I, k)) for k in ('WOOD', 'TIMB', 'CAL', 'BRICK', 'STONE', 'IRON', 'BREAD', 'STRAW', 'SACK', 'RED', 'LEAF', 'CLAY')}
OUT = '../assets/hires/'

def tijolos(c, x0, y0, w, h, rg, bw=16, bh=6, fuligem=None):
    """Alvenaria de tijolo aparente: 1 px de rejunte, tom por peça, quina lascada, fuligem opcional (cx, cy, raio)."""
    B = R['BRICK']; rej = mix(R['CAL'][2], B[1], 0.45)
    rect(c, x0, y0, w, h, rej)
    for r_, y in enumerate(range(y0, y0 + h, bh + 1)):
        off = (r_ % 2) * (bw // 2)
        for x in range(x0 - off, x0 + w, bw + 1):
            k = rg.choice((2, 3, 3, 4, 2, 1)); xa, xb = max(x0, x), min(x0 + w, x + bw); ya, yb = y, min(y0 + h, y + bh)
            if xb <= xa or yb <= ya: continue
            rect(c, xa, ya, xb - xa, yb - ya, B[k])
            hl(c, xa, ya, xb - xa, B[min(6, k + 1)])                              # aresta de cima pega luz
            hl(c, xa, yb - 1, xb - xa, B[max(0, k - 1)])
            for _ in range(rg.randint(0, 3)): px(c, rg.randint(xa, xb - 1), rg.randint(ya, yb - 1), B[max(0, k - 1)])
            if rg.random() < 0.18: px(c, xa, ya, rej); px(c, xb - 1, yb - 1, rej)   # quina lascada
    if fuligem:
        fx, fy, fr = fuligem
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                d = math.hypot((x - fx) / 1.3, y - fy) / fr
                if d < 1 and c[y, x, 3]:
                    t = (1 - d) * 0.75
                    if bayer2(x, y) < t: c[y, x, :3] = (c[y, x, :3] * (1 - 0.45 * t)).astype(np.uint8)

def bayer2(x, y): return ((x & 1) * 2 + (y & 1) * 3) % 4 / 4 + 0.125

def arco(cx, base, w, h):
    """Máscara de arco abatido (semi-elipse sobre retângulo)."""
    r = w / 2; ry = min(h, r * 0.9)
    def m(x, y):
        if y >= base or abs(x + 0.5 - cx) > r: return False
        top = base - h
        if y >= top + ry: return True
        return ((x + 0.5 - cx) / r) ** 2 + ((y + 0.5 - (top + ry)) / ry) ** 2 <= 1
    return m

def forno(c, rg):
    ox, ow, depth = 122 * Z, 80 * Z, 16 * Z
    top_front = (I.YB + 16 - 48) * Z; bot = top_front + 48 * Z
    cx = ox + ow // 2
    # chaminé que afina para cima
    yt, yb = (I.YT + 6) * Z, top_front - depth + 2 * Z
    for y in range(yt, yb):
        t = (y - yt) / (yb - yt); w = int((26 + 26 * t) * Z)
        rect(c, cx - w // 2, y, w, 1, (0, 0, 0))
    lay = novo(); tijolos(lay, cx - 26 * Z, yt, 52 * Z, yb - yt, rg, fuligem=(cx, yt, 60))
    for y in range(yt, yb):
        t = (y - yt) / (yb - yt); w = int((26 + 26 * t) * Z); xa = cx - w // 2
        c[y, xa:xa + w] = lay[y, xa:xa + w]
        px(c, xa, y, R['BRICK'][4]); px(c, xa + w - 1, y, R['BRICK'][1])
    # coifa de cal
    hx0, hy0, hw, hh = ox - 6, top_front - depth, ow + 12, depth
    rect(c, hx0, hy0, hw, hh, R['CAL'][4])
    for _ in range(500): px(c, rg.randint(hx0, hx0 + hw - 1), rg.randint(hy0, hy0 + hh - 1), R['CAL'][rg.choice((3, 5))])
    hl(c, hx0, hy0, hw, R['CAL'][6]); hl(c, hx0, hy0 + 1, hw, R['CAL'][5]); vl(c, hx0, hy0, hh, R['CAL'][5]); vl(c, hx0 + hw - 1, hy0, hh, R['CAL'][2])
    hl(c, hx0, hy0 + hh - 3, hw, R['CAL'][3]); hl(c, hx0, hy0 + hh - 2, hw, R['CAL'][2]); hl(c, hx0, hy0 + hh - 1, hw, R['CAL'][1])
    for x in range(cx - 33, cx + 33):                                              # fuligem na borda de baixo da coifa
        t = 1 - abs(x - cx) / 33
        for j in range(int(5 * t) + 1): px(c, x, hy0 + hh - 4 - j, mix(R['CAL'][2], R['IRON'][2], 0.35 * t))
    # frente de tijolo com fuligem sobre a boca
    mx, mw, mh = (ox // Z + ow // Z // 2 - 17) * Z, 34 * Z, 25 * Z; my = top_front + 48 * Z - 9 * Z
    tijolos(c, ox, top_front, ow, 48 * Z - 18, rg, fuligem=(mx + mw // 2, my - mh, 70))
    vl(c, ox, top_front, 48 * Z - 18, R['BRICK'][5]); vl(c, ox + ow - 1, top_front, 48 * Z - 18, R['BRICK'][0])
    # boca do forno: aro de ferro, interior escuro, lenha e brasa
    mo = arco(mx + mw / 2, my, mw + 8, mh + 6); mi = arco(mx + mw / 2, my, mw, mh)
    for y in range(my - mh - 8, my):
        for x in range(mx - 6, mx + mw + 6):
            if mo(x, y) and not mi(x, y):
                d = (x - (mx + mw / 2)) / (mw / 2 + 4); px(c, x, y, R['IRON'][4 if d < -0.3 else 3 if d < 0.4 else 2])
            elif mi(x, y):
                depth_t = (y - (my - mh)) / mh
                px(c, x, y, mix((14, 10, 14), (46, 22, 18), depth_t ** 2))
    for i in range(5):                                                            # toras dentro
        lx0 = mx + 12 + i * 15 + rg.randint(-2, 2); ly = my - 8 - (i % 2) * 5
        for k in range(16):
            px(c, lx0 + k, ly, (64, 34, 24)); px(c, lx0 + k, ly + 1, (44, 24, 20)); px(c, lx0 + k, ly - 1, (86, 46, 30))
    for _ in range(140):                                                          # brasa
        x = rg.randint(mx + 6, mx + mw - 6); y = rg.randint(my - 12, my - 2)
        if mi(x, y): px(c, x, y, rg.choice(((255, 150, 60), (255, 196, 90), (230, 90, 40), (255, 220, 130), (200, 70, 40))))
    for y in range(my - 30, my):                                                  # brilho da brasa no fundo
        for x in range(mx + 4, mx + mw - 4):
            if mi(x, y) and bayer2(x, y) < 0.25 * (1 - (my - y) / 30): px(c, x, y, (180, 70, 36))
    # soleira e base de pedra
    rect(c, mx - 18, my, mw + 36, 9, R['STONE'][4]); hl(c, mx - 18, my, mw + 36, R['STONE'][6]); hl(c, mx - 18, my + 8, mw + 36, R['STONE'][1])
    for _ in range(80): px(c, rg.randint(mx - 18, mx + mw + 17), rg.randint(my + 1, my + 7), R['STONE'][rg.choice((3, 5))])
    rect(c, ox, bot - 18, ow, 18, R['STONE'][3]); hl(c, ox, bot - 18, ow, R['STONE'][5]); hl(c, ox, bot - 1, ow, R['STONE'][1])
    for x in range(ox, ox + ow, 40): vl(c, x, bot - 17, 16, R['STONE'][1])
    for _ in range(200): px(c, rg.randint(ox, ox + ow - 1), rg.randint(bot - 17, bot - 2), R['STONE'][rg.choice((2, 4))])
    for y in range(bot - 4, bot):                                                 # cinza caída na base
        for x in range(mx, mx + mw):
            if rg.random() < 0.3: px(c, x, y, (120, 112, 112))

def lenha(c, rg):
    lx, ly = 203 * Z, (I.YB + 14) * Z
    T = R['TIMB']
    for (dx, dy) in [(0, 0), (6, 0), (12, 0), (3, -5), (9, -5), (6, -10)]:
        cx, cy = lx + (dx + 3) * Z, ly + (dy - 3) * Z
        elipse(c, cx, cy, 9.5, 9, T, tons=(1, 2, 2, 3, 3))                            # casca
        elipse(c, cx + 0.5, cy + 0.3, 7, 6.6, R['STRAW'], borda=False, tons=(2, 3, 3, 4, 4))   # topo cortado
        for rr in (2.2, 4.4):
            for a in range(0, 360, 12):
                x = int(cx + 0.5 + rr * math.cos(math.radians(a))); y = int(cy + 0.3 + rr * 0.95 * math.sin(math.radians(a)))
                px(c, x, y, R['STRAW'][2])
        px(c, int(cx), int(cy), T[2])
        for k in range(3): px(c, int(cx + rg.randint(-3, 3)), int(cy + rg.randint(-3, 3)), R['STRAW'][1])   # rachadura

def janela(c, rg):
    wx, wy, ww, wh = 238 * Z, (I.YB - 29 - 41) * Z, 36 * Z, 41 * Z
    # vão com moldura de cal
    rect(c, wx - 9, wy - 9, ww + 18, wh + 18, R['CAL'][4]); hl(c, wx - 9, wy - 9, ww + 18, R['CAL'][6]); vl(c, wx + ww + 8, wy - 9, wh + 18, R['CAL'][2])
    # céu e mangueira lá fora
    for y in range(wy, wy + wh):
        t = (y - wy) / wh
        for x in range(wx, wx + ww): px(c, x, y, mix((150, 196, 226), (214, 230, 236), t))
    rect(c, wx, wy + 70, ww, wh - 70, mix((200, 190, 170), (214, 222, 222), 0.3))           # muro do quintal
    hl(c, wx, wy + 70, ww, (226, 218, 200))
    L = R['LEAF']
    for (cx_, cy_, rr) in [(wx + 24, wy + 90, 33), (wx + 69, wy + 81, 39), (wx + 96, wy + 102, 27), (wx + 42, wy + 114, 30), (wx + 6, wy + 66, 18)]:
        for y in range(cy_ - rr, cy_ + rr):                                                  # copa da mangueira: massas de folhagem
            for x in range(cx_ - rr, cx_ + rr + 1):
                d = ((x - cx_) ** 2 + (y - cy_) ** 2) ** 0.5 / rr
                if d <= 1 and wx <= x < wx + ww and wy <= y < wy + wh:
                    t = ((y - cy_) / rr + (x - cx_) / rr) * 0.5
                    k = 4 if t < -0.4 else 3 if t < 0.0 else 2 if t < 0.45 else 1
                    if bayer2(x, y) < 0.5 and k > 1 and abs(t + 0.2) < 0.08: k -= 1
                    px(c, x, y, L[k])
    for _ in range(420):                                                                     # folhas de mangueira: lança de 5 a 8 px
        cx = rg.randint(wx - 6, wx + ww + 6); cy = rg.randint(wy + 46, wy + wh + 6)
        ang = rg.uniform(-0.9, 0.9) + math.pi / 2 * rg.choice((0, 1)); ln = rg.randint(5, 9)
        tone = 4 if cy < wy + 66 and cx < wx + ww * 0.6 else rg.choice((2, 3, 3, 4))
        for k in range(ln):
            x = int(cx + k * math.cos(ang)); y = int(cy + k * math.sin(ang) * 0.7)
            if wx <= x < wx + ww and wy <= y < wy + wh:
                px(c, x, y, L[tone] if k < ln - 2 else L[tone - 1])
                if 1 < k < ln - 2 and wx <= x < wx + ww and wy <= y + 1 < wy + wh: px(c, x, y + 1, L[tone - 1])
    # caixilho de madeira verde
    W_ = R['WOOD']
    for (x0, y0, w_, h_, f) in ((wx, wy, ww, 6, 4), (wx, wy + wh - 6, ww, 6, 2), (wx, wy, 6, wh, 4), (wx + ww - 6, wy, 6, wh, 2),
                                 (wx + ww // 2 - 3, wy, 6, wh, 3), (wx, wy + 45, ww, 6, 3)):
        caixa(c, x0, y0, w_, h_, W_, face=f)
    for (x0, x1) in ((wx + 9, wx + 21), (wx + ww // 2 + 8, wx + ww // 2 + 16)):           # reflexo no vidro
        for y in range(wy + 8, wy + 42):
            for x in range(x0 + (wy + 42 - y) // 3, x0 + (wy + 42 - y) // 3 + 3): px(c, x, y, (255, 255, 255), 80)
    # peitoril de pedra
    sy = wy + wh + 6
    rect(c, wx - 15, sy, ww + 30, 9, R['STONE'][4]); hl(c, wx - 15, sy, ww + 30, R['STONE'][6]); hl(c, wx - 15, sy + 8, ww + 30, R['STONE'][1])
    sombra_contato(c, wx - 12, sy + 9, ww + 24, 8, 80)

def bancada(c, rg):
    bx0, bw = 224 * Z, 78 * Z
    btop_b = (I.YB - 22) * Z; btop_f = (I.YB + 13 - 22) * Z; base = (I.YB + 13) * Z
    T = R['TIMB']
    # tampo de madeira gasta (visto de cima)
    rect(c, bx0, btop_b, bw, btop_f - btop_b, T[4]); veio(c, bx0, btop_b, bw, btop_f - btop_b, T, rg, dens=0.4)
    for _ in range(120): px(c, rg.randint(bx0, bx0 + bw - 1), rg.randint(btop_b, btop_f - 1), (232, 222, 204))   # farinha
    hl(c, bx0, btop_b, bw, T[6]); vl(c, bx0, btop_b, btop_f - btop_b, T[5]); vl(c, bx0 + bw - 1, btop_b, btop_f - btop_b, T[3])
    # frente: borda do tampo e prateleira aberta
    rect(c, bx0, btop_f, bw, 9, T[3]); hl(c, bx0, btop_f, bw, T[5]); hl(c, bx0, btop_f + 8, bw, T[1])
    rect(c, bx0 + 3, btop_f + 9, bw - 6, base - btop_f - 9, T[0])
    for y in range(btop_f + 9, btop_f + 24):
        for x in range(bx0 + 3, bx0 + bw - 3):
            if bayer2(x, y) < 0.5: px(c, x, y, mix(T[0], (10, 6, 12), 0.4))
    for x0 in (bx0, bx0 + bw - 9, bx0 + 114):
        caixa(c, x0, btop_f + 9, 9 if x0 != bx0 + 114 else 6, base - btop_f - 9, T, face=3)
    caixa(c, bx0 + 9, (I.YB + 7) * Z, bw - 18, 6, T, face=3)
    # sacos de farinha com letreiro
    S = R['SACK']
    for sx in (bx0 + 24, bx0 + 66):
        sy = (I.YB - 2) * Z
        rect(c, sx, sy, 33, 36, S[4]); vl(c, sx, sy, 36, S[5]); vl(c, sx + 32, sy, 36, S[2]); hl(c, sx, sy + 35, 33, S[1])
        for k in range(6): vl(c, sx + 6 + k * 4, sy + 2, 30, S[3])                         # trama do saco
        rect(c, sx + 9, sy - 9, 15, 10, S[4]); hl(c, sx + 9, sy - 9, 15, S[5]); hl(c, sx + 9, sy - 1, 15, S[2])  # boca amarrada
        hl(c, sx + 8, sy - 2, 17, R['STRAW'][3])
        for i, w_ in enumerate((3, 1, 3, 3, 1, 3, 2)):                                     # "faixa vermelha" com marca impressa
            rect(c, sx + 5 + i * 3, sy + 14, 2, 6, R['RED'][3] if w_ > 1 else R['RED'][2])
        hl(c, sx + 4, sy + 22, 25, R['RED'][2]); hl(c, sx + 4, sy + 12, 25, R['RED'][2])
    # cesto
    elipse(c, bx0 + 162, (I.YB + 6) * Z, 24, 11, R['STRAW'], tons=(1, 2, 3, 3, 4))
    for y in range((I.YB + 6) * Z, (I.YB + 10) * Z):
        for x in range(bx0 + 140, bx0 + 186):
            if ((x // 3) + (y // 2)) % 2 == 0 and c[y, x, 3]: px(c, x, y, R['STRAW'][2])
    # sobre o tampo: tabuleiro de pães, tigela com massa, rolo
    tx, ty = bx0 + 9, btop_b + 6
    caixa(c, tx, ty, 78, 27, R['IRON'], face=4)
    rect(c, tx + 3, ty + 3, 72, 21, R['IRON'][2])
    for k in range(4):
        elipse(c, tx + 13 + k * 17, ty + 13, 7.5, 5, R['BREAD'], tons=(2, 3, 4, 5, 6))
        for t in range(-4, 5): px(c, tx + 13 + k * 17 + t, ty + 12 + (abs(t) > 2), R['BREAD'][5 if t % 2 else 6])
    gx, gy = bx0 + 126, btop_b + 18
    elipse(c, gx, gy, 21, 10, R['CAL'], tons=(1, 2, 3, 4, 5)); elipse(c, gx, gy - 3, 17, 6.5, R['SACK'], borda=False, tons=(3, 4, 5, 5, 6))
    for k in range(5): px(c, gx - 8 + k * 4, gy - 4 + k % 2, R['SACK'][3])
    rx, ry = bx0 + 162, btop_b + 18
    rect(c, rx, ry, 48, 6, T[5]); hl(c, rx, ry, 48, T[6]); hl(c, rx, ry + 5, 48, T[2])
    caixa(c, rx - 6, ry + 1, 7, 4, T, face=3); caixa(c, rx + 47, ry + 1, 7, 4, T, face=3)
    sombra_contato(c, bx0 + 3, base, bw + 6, 9, 110)

def estante(c, rg):
    ex, ew, eh = 308 * Z, 38 * Z, 60 * Z; y0 = (I.YB - 60) * Z
    T = R['TIMB']
    caixa(c, ex, y0, ew, eh, T, face=3)
    caixa(c, ex - 3, y0 - 15, ew + 6, 15, T, face=4)
    hl(c, ex - 3, y0 - 5, ew + 6, T[2])                                                    # friso da cornija
    cbs = []
    for k in range(4):
        ct = y0 + 6 + k * 42; cb = ct + 36; cbs.append(cb)
        rect(c, ex + 6, ct, ew - 12, 36, T[1])
        for y in range(ct, ct + 9):
            for x in range(ex + 6, ex + ew - 6):
                if bayer2(x, y) < (1 - (y - ct) / 9) * 0.9: px(c, x, y, T[0])
        veio(c, ex + 6, ct + 9, ew - 12, 27, T, rg, dens=0.08)
        caixa(c, ex + 6, cb, ew - 12, 6, T, face=4)
    # 1) rádio de pilha, caixa de bolo, lata
    cb = cbs[0]
    caixa(c, ex + 12, cb - 24, 39, 24, R['IRON'], face=3)
    rect(c, ex + 17, cb - 19, 15, 12, R['STRAW'][3])
    for i in range(0, 15, 2): vl(c, ex + 17 + i, cb - 19, 12, R['STRAW'][2])                   # tela do alto-falante
    elipse(c, ex + 42, cb - 15, 3, 3, R['IRON'], tons=(4, 5, 6, 6, 6)); elipse(c, ex + 42, cb - 7, 2, 2, R['RED'], tons=(3, 4, 5, 5, 5))
    for k in range(9): px(c, ex + 45 + k // 2, cb - 25 - k, R['IRON'][5])                       # antena
    caixa(c, ex + 60, cb - 21, 30, 21, R['CAL'], face=5)
    hl(c, ex + 63, cb - 12, 24, R['RED'][3]); hl(c, ex + 63, cb - 11, 24, R['RED'][2])
    caixa(c, ex + 96, cb - 15, 12, 15, R['RED'], face=3); hl(c, ex + 96, cb - 15, 12, R['CAL'][5])
    # 2) potes de vidro com mantimentos
    cb = cbs[1]
    for k, col in enumerate(('RED', 'STRAW', 'SACK', 'BREAD', 'CLAY')):
        x = ex + 12 + k * 18; y = cb - 27
        Rk = R[col]
        rect(c, x, y + 6, 15, 21, mix(Rk[3], (206, 222, 228), 0.25))
        for yy in range(y + 6, y + 13): hl(c, x + 1, yy, 13, mix((206, 222, 228), Rk[4], 0.2))            # ar no topo do pote
        for _ in range(18): px(c, rg.randint(x + 1, x + 13), rg.randint(y + 13, y + 25), Rk[rg.choice((2, 4, 5))])
        vl(c, x + 2, y + 7, 19, (240, 246, 248)); vl(c, x + 13, y + 7, 19, mix(Rk[1], (120, 140, 150), 0.4))
        caixa(c, x - 1, y, 17, 7, R['TIMB'] if k % 2 else R['IRON'], face=4)
    # 3) latas de café com rótulo
    cb = cbs[2]
    for k, col in enumerate(('RED', 'BREAD', 'STRAW', 'RED')):
        x = ex + 12 + k * 24; y = cb - 30
        Rk = R[col]
        rect(c, x, y, 21, 30, Rk[3]); vl(c, x + 2, y, 30, Rk[5]); vl(c, x + 3, y, 30, Rk[4]); vl(c, x + 18, y, 30, Rk[2]); vl(c, x + 20, y, 30, Rk[1])
        hl(c, x, y, 21, R['CAL'][5]); hl(c, x, y + 1, 21, R['CAL'][4])
        rect(c, x + 2, y + 10, 17, 10, R['CAL'][5]); hl(c, x + 2, y + 10, 17, R['CAL'][6]); hl(c, x + 2, y + 19, 17, R['CAL'][2])
        for i in range(4): rect(c, x + 5 + i * 3, y + 13, 2, 3, Rk[1])                                # marca no rótulo
    # 4) cestos de pão
    cb = cbs[3]
    for k in range(2):
        x = ex + 9 + k * 51
        caixa(c, x, cb - 18, 45, 18, R['STRAW'], face=3)
        for yy in range(cb - 16, cb - 2, 3):
            for xx in range(x + 2, x + 43):
                if (xx // 3 + yy // 3) % 2: px(c, xx, yy, R['STRAW'][2])
        for q in range(3): elipse(c, x + 11 + q * 12, cb - 20, 7, 5, R['BREAD'], tons=(2, 3, 4, 5, 6))
    sombra_contato(c, ex + 3, (I.YB) * Z, ew + 9, 9, 110)


def aparador_filtro(c):
    T = R['TIMB']; CL = R['CLAY']
    x0, x1, yb = 74 * Z, 100 * Z, I.fy(6.4) * Z; w = x1 - x0; h, d = 18 * Z, 10 * Z
    top_f = yb - h; top_b = top_f - d
    sombra_contato(c, x0, yb, w + 9, 9, 110)
    rect(c, x0, top_b, w, d, T[4]); veio(c, x0, top_b, w, d, T, random.Random(4), dens=0.35); hl(c, x0, top_b, w, T[6])
    caixa(c, x0, top_f, w, 6, T, face=4)
    caixa(c, x0, top_f + 6, w, h - 6, T, face=3)
    for dx in (x0 + 6, x0 + 42):
        painel(c, dx, top_f + 9, 30, h - 24, T, random.Random(dx))
    caixa(c, x0 + 33, top_f + 26, 3, 3, R['IRON'], face=5, borda=False); caixa(c, x0 + 42, top_f + 26, 3, 3, R['IRON'], face=5, borda=False)
    rect(c, x0, yb - 9, w, 9, T[1]); hl(c, x0, yb - 9, w, T[2])
    filtro(c, (74 + 11) * Z + 1, (I.fy(6.4) - 18 - 10 + 5 + 2) * Z)

def filtro(c, cx, cy):
    """O mesmo filtro de antes (suporte de 3 pés, bojo de baixo, corpo de cima com faixa vitrificada, tampa em cúpula,
    torneira de latão para a direita), redesenhado em 3x com volume de cilindro e marcas de queima."""
    F = rampa7(I.FILT); TB = R['TIMB']; LT = R['STRAW']; rg = random.Random(11)
    def tom(u, y=0):
        t = 0.5 - 0.62 * u                                  # luz da esquerda
        if u > 0.78: t += 0.18                               # luz rebatida na borda direita
        return max(0, min(6, int(round(1 + t * 4.6))))
    def cilindro(perfil, y_bot, ry):
        n = len(perfil); y_top = y_bot - n + 1
        for k, w in enumerate(perfil):
            for x in range(-int(w), int(w) + 1):
                u = x / w; k_ = tom(u)
                if -0.5 < u < -0.36 and k % 7 not in (0, 6): k_ = 6       # brilho da cerâmica úmida
                px(c, cx + x, y_top + k, F[k_])
        w = perfil[-1]
        for x in range(-int(w), int(w) + 1):                               # fundo arredondado em 3/4
            u = x / w; e = int(round(ry * math.sqrt(max(0, 1 - u * u))))
            for q in range(1, e + 1): px(c, cx + x, y_bot + q, F[max(0, tom(u) - (1 if q > e - 2 else 0))])
        for k, w in enumerate(perfil):                                     # contorno escuro só do lado da sombra
            px(c, cx + int(w), y_top + k, F[1]); px(c, cx - int(w), y_top + k, F[3])
        return y_top
    def perfil(pts, n):
        out = []
        for i in range(n):
            t = i / (n - 1) * (len(pts) - 1); j = min(len(pts) - 2, int(t)); f = t - j
            out.append(Z * (pts[j] * (1 - f) + pts[j + 1] * f))
        return out
    # suporte de madeira escura: tampo elíptico e três pés
    sy = cy - 7 * Z
    for (lx, ll) in ((cx - 21, 24), (cx + 21, 24), (cx, 30)):
        rect(c, lx - 3, sy + 3, 6, ll, TB[1]); vl(c, lx - 3, sy + 3, ll, TB[3]); hl(c, lx - 3, sy + 2 + ll, 6, TB[0])
    elipse(c, cx, sy + 6, 31.5, 11.4, TB, borda=False, tons=(0, 0, 1, 1, 1))
    elipse(c, cx, sy + 3, 31.5, 11.4, TB, tons=(2, 2, 3, 3, 4))
    elipse(c, cx, sy + 2, 24.6, 8.1, TB, borda=False, tons=(2, 2, 2, 3, 3))
    # bojo de baixo (água filtrada)
    low = perfil([6, 7, 8, 8, 8, 8, 8, 7, 7, 6], 30)
    y_low_bot = sy - 9
    y_low_top = cilindro(low, y_low_bot, 9)
    # torneira de latão: flange, cano, cotovelo, registro e gota
    ty = y_low_top + 18
    caixa(c, cx + 21, ty - 6, 6, 15, LT, face=3)
    rect(c, cx + 27, ty - 3, 15, 6, LT[4]); hl(c, cx + 27, ty - 3, 15, LT[6]); hl(c, cx + 27, ty + 2, 15, LT[1])
    rect(c, cx + 39, ty + 3, 6, 12, LT[3]); vl(c, cx + 39, ty + 3, 12, LT[5]); vl(c, cx + 44, ty + 3, 12, LT[1])
    rect(c, cx + 31, ty - 12, 3, 9, LT[3]); rect(c, cx + 27, ty - 15, 11, 3, LT[5]); hl(c, cx + 27, ty - 15, 11, LT[6])
    px(c, cx + 41, ty + 17, (176, 208, 228)); px(c, cx + 41, ty + 18, (150, 190, 214)); px(c, cx + 42, ty + 17, (230, 242, 248))
    # sombra do corpo de cima sobre o de baixo
    for x in range(-24, 25):
        for j in range(1, 6):
            if c[y_low_top + j, cx + x, 3]: c[y_low_top + j, cx + x, :3] = (c[y_low_top + j, cx + x, :3] * (0.6 + j * 0.06)).astype(np.uint8)
    # corpo de cima, com o ressalto que encaixa no bojo
    up = perfil([8, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9], 33)
    y_up_bot = y_low_top
    elipse(c, cx, y_up_bot - 3, 28.8, 9.9, F, borda=False, tons=(0, 0, 1, 1, 1))
    elipse(c, cx, y_up_bot - 6, 28.8, 9.9, F, borda=False, tons=(2, 3, 3, 4, 4))
    y_up_top = cilindro(up, y_up_bot - 9, 9)
    # faixa vitrificada logo abaixo da boca, escura e com reflexo
    for k in range(9, 18):
        for x in range(-26, 27):
            u = x / 27; col = mix(F[tom(u)], (46, 20, 22), 0.55 if 11 < k < 16 else 0.32)
            if -0.5 < u < -0.38 and 11 < k < 16: col = mix(col, (240, 220, 210), 0.45)
            px(c, cx + x, y_up_top + k, col)
    # marcas de torno em trechos, como desgaste (não listras inteiras)
    for (yy, a_, b_) in ((y_up_top + 25, -18, 3), (y_up_top + 28, -3, 18), (y_low_top + 12, -18, 0), (y_low_top + 21, 3, 18)):
        for x in range(a_, b_ + 1):
            if c[yy, cx + x, 3]: c[yy, cx + x, :3] = (c[yy, cx + x, :3] * 0.82).astype(np.uint8)
    for _ in range(70):                                                     # queima irregular e engobo
        x = cx + rg.randint(-22, 22); y = rg.randint(y_up_top + 18, y_low_bot - 2)
        if c[y, x, 3]:
            col = tuple(int(v) for v in c[y, x, :3])
            px(c, x, y, mix(col, (36, 18, 16), .4) if rg.random() < .55 else mix(col, (214, 150, 120), .3))
            if rg.random() < 0.4: px(c, x + 1, y, mix(col, (36, 18, 16), .3))
    # boca: aro elíptico, borda interna escura
    elipse(c, cx, y_up_top, 28.8, 9.9, F, borda=False, tons=(4, 5, 5, 6, 6))
    elipse(c, cx, y_up_top + 1, 24.6, 7.8, F, borda=False, tons=(1, 1, 1, 2, 2))
    elipse(c, cx, y_up_top + 2, 21, 5.7, F, borda=False, tons=(0, 0, 0, 0, 1))
    # tampa em cúpula com botão
    for dy in range(-5, 16):
        t = max(0, dy) / 15; w = (22 if dy >= 0 else 22 - (dy + 5) * 0 ) * math.sqrt(max(0, 1 - t ** 1.6))
        if dy < 0: w = 22 * math.sqrt(max(0, 1 - ((dy) / 6) ** 2))
        for x in range(-int(w), int(w) + 1):
            u = x / max(1, w); k_ = tom(u)
            if t > 0.55 and u < 0.2: k_ = min(6, k_ + 1)
            px(c, cx + x, y_up_top - dy, F[k_])
    for x in range(-21, 22): px(c, cx + x, y_up_top + 5 - int(round(4 * (x / 22) ** 2)), F[1])
    rect(c, cx - 4, y_up_top - 21, 9, 7, F[4]); hl(c, cx - 4, y_up_top - 21, 9, F[6]); vl(c, cx + 4, y_up_top - 21, 7, F[1])
    elipse(c, cx, y_up_top - 22, 6, 2.5, F, borda=False, tons=(5, 6, 6, 6, 6))
    # copo embaixo da torneira
    gx, gy = cx + 38, y_low_bot + 12
    rect(c, gx - 4, gy - 15, 10, 15, (206, 224, 232)); hl(c, gx - 4, gy - 15, 10, (240, 246, 248)); rect(c, gx - 3, gy - 8, 8, 7, (150, 190, 214)); vl(c, gx - 3, gy - 14, 13, (250, 252, 252)); hl(c, gx - 4, gy, 10, (120, 150, 170))

def nicho(c):
    nx, nw, nh = 353 * Z, 22 * Z, 44 * Z; nb = (I.YB - 31 - 6) * Z
    mo = arco(nx + nw / 2, nb + 9, nw + 18, nh + 9); mi = arco(nx + nw / 2, nb, nw, nh)
    for y in range(nb - nh - 12, nb + 9):
        for x in range(nx - 9, nx + nw + 9):
            if mo(x, y) and not mi(x, y): px(c, x, y, R['CAL'][5 if x < nx + nw / 2 else 3])
            elif mi(x, y):
                d = ((x - (nx + 9)) ** 2 + (y - (nb - 30)) ** 2) ** 0.5                       # luz da vela no azul do nicho
                base = mix((86, 116, 140), (255, 206, 140), max(0, 0.35 - d / 120))
                if x < nx + 8 or y < nb - nh + 14: base = tuple(int(v * 0.8) for v in base)
                px(c, x, y, base)
    # quadro de São Jorge
    fx, fy_, fw, fh = nx + 18, nb - 99, 30, 57
    caixa(c, fx, fy_, fw, fh, R['TIMB'], face=4)
    rect(c, fx + 4, fy_ + 4, fw - 8, fh - 8, (178, 198, 214)); rect(c, fx + 4, fy_ + 40, fw - 8, 13, (92, 112, 82))
    elipse(c, fx + 20, fy_ + 8, 3, 3, R['SACK'], tons=(5, 6, 6, 6, 6))                                  # lua
    elipse(c, fx + 15, fy_ + 31, 9, 6, R['SACK'], tons=(3, 4, 5, 6, 6))                                  # cavalo branco
    rect(c, fx + 20, fy_ + 19, 5, 10, R['SACK'][5]); vl(c, fx + 9, fy_ + 34, 9, R['SACK'][3]); vl(c, fx + 21, fy_ + 34, 9, R['SACK'][3])
    rect(c, fx + 12, fy_ + 15, 5, 11, R['RED'][3]); elipse(c, fx + 14, fy_ + 13, 2.5, 2.5, R['CLAY'], tons=(3, 4, 5, 5, 5))  # cavaleiro e capa
    for k in range(26): px(c, fx + 19 - k // 2, fy_ + 9 + k, R['IRON'][5])                               # lança
    for k in range(10): px(c, fx + 6 + k, fy_ + 45 + (k % 3 == 0), R['LEAF'][3])                         # dragão
    # fitinhas do Bonfim
    for xx, col in ((nx + 6, (70, 130, 170)), (nx + 9, (214, 170, 60)), (nx + 54, (180, 70, 66)), (nx + 57, (226, 226, 214))):
        px(c, xx, nb - 93, R['IRON'][3]); vl(c, xx, nb - 92, 33, col); vl(c, xx + 1, nb - 92, 33, tuple(int(v * 0.8) for v in col))
    # prateleira de pedra
    rect(c, nx - 15, nb, nw + 24, 9, R['STONE'][4]); hl(c, nx - 15, nb, nw + 24, R['STONE'][6]); hl(c, nx - 15, nb + 8, nw + 24, R['STONE'][1])
    # vela, copo d'água, vasinho com flores
    caixa(c, nx + 6, nb - 24, 8, 24, R['SACK'], face=5); px(c, nx + 9, nb - 26, R['IRON'][1])
    for (dy, col) in ((-28, (255, 150, 60)), (-30, (255, 196, 90)), (-32, (255, 230, 150)), (-29, (255, 210, 120))): px(c, nx + 9 + (dy == -29), nb + dy, col)
    rect(c, nx + 27, nb - 15, 12, 15, (206, 224, 232)); hl(c, nx + 27, nb - 15, 12, (240, 246, 248)); rect(c, nx + 28, nb - 9, 10, 8, (150, 190, 214))
    caixa(c, nx + 48, nb - 18, 15, 18, R['CLAY'], face=3)
    for xx, hh in ((nx + 51, 15), (nx + 54, 21), (nx + 57, 18)): vl(c, xx, nb - 18 - hh, hh, R['LEAF'][2])
    for (xx, yy, col) in ((nx + 48, nb - 36, R['RED'][4]), (nx + 53, nb - 41, R['SACK'][5]), (nx + 58, nb - 34, R['RED'][4]), (nx + 56, nb - 39, R['SACK'][4])):
        elipse(c, xx + 2, yy + 2, 3, 3, [col] * 7 if False else R['RED'] if col[0] > 150 and col[1] < 120 else R['SACK'], tons=(4, 5, 6, 6, 6))

def porta(c, rg):
    dx, dw, dh = 382 * Z, 22 * Z, 60 * Z; top = (I.YB - 60) * Z
    W_ = R['WOOD']
    rect(c, dx - 9, top - 9, dw + 18, dh + 9, R['CAL'][4]); vl(c, dx + dw + 8, top - 9, dh + 9, R['CAL'][2]); hl(c, dx - 9, top - 9, dw + 18, R['CAL'][6])
    rect(c, dx, top, dw, 30, (28, 22, 28))                                                             # bandeira com grade
    for bx in range(dx + 6, dx + dw, 12):
        vl(c, bx, top, 30, R['IRON'][3]); vl(c, bx + 1, top, 30, R['IRON'][4])
    for k in range(3): hl(c, dx, top + 4 + k * 10, dw, R['IRON'][2])
    caixa(c, dx, top + 30, dw, dh - 48, W_, face=3)
    for (yy, hh) in ((top + 48, 42), (top + 102, 42)):
        painel(c, dx + 9, yy, dw - 18, hh, W_, rg)
    caixa(c, dx + dw - 18, top + 84, 6, 9, R['IRON'], face=5)
    rect(c, dx - 12, (I.YB - 6) * Z, dw + 24, 9, R['STONE'][4]); hl(c, dx - 12, (I.YB - 6) * Z, dw + 24, R['STONE'][6]); hl(c, dx - 12, (I.YB - 6) * Z + 8, dw + 24, R['STONE'][1])

def lousa(c):
    lx0, ly0, lw, lh = 208 * Z, 58 * Z, 22 * Z, 25 * Z
    caixa(c, lx0 - 6, ly0 - 6, lw + 12, lh + 12, R['TIMB'], face=4)
    rect(c, lx0, ly0, lw, lh, (30, 42, 38))
    rg = random.Random(2)
    for _ in range(160): px(c, rg.randint(lx0, lx0 + lw - 1), rg.randint(ly0, ly0 + lh - 1), (44, 58, 52))   # giz apagado
    FONT = {'F': ['111', '100', '110', '100', '100'], 'I': ['1', '1', '1', '1', '1'], 'A': ['010', '101', '111', '101', '101'],
            'D': ['110', '101', '101', '101', '110'], 'O': ['010', '101', '101', '101', '010'], 'T': ['111', '010', '010', '010', '010'],
            'É': ['111', '100', '110', '100', '111'], 'S': ['011', '100', '010', '001', '110'], 'E': ['111', '100', '110', '100', '111'],
            'X': ['101', '101', '010', '101', '101']}
    def escrever(txt, x, y, s=2):
        for ch in txt:
            g = FONT[ch]
            for j, row in enumerate(g):
                for i, b in enumerate(row):
                    if b == '1':
                        for a in range(s):
                            for b_ in range(s):
                                if rg.random() < 0.88: px(c, x + i * s + a, y + j * s + b_, (230, 230, 218))
            if ch == 'É':
                for a in range(s): px(c, x + 2 * s + a, y - 3, (230, 230, 218)); px(c, x + s + a, y - 2, (230, 230, 218))
            x += (len(g[0]) + 1) * s
    escrever('FIADO', lx0 + 9, ly0 + 9); escrever('ATÉ', lx0 + 19, ly0 + 29); escrever('SEXTA', lx0 + 7, ly0 + 49)
    for k in range(20): px(c, lx0 + 12 + k, ly0 + 65 + (k % 5 == 0), (210, 210, 200))                  # sublinhado
    caixa(c, lx0 + 40, ly0 + lh - 6, 12, 4, R['SACK'], face=6, borda=False)                           # toco de giz

# ---------------------------------------------------------------- props: cadeiras e mesas
def cadeira(c, x, y, view, flip=False):
    T = R['TIMB']; x, y = x * Z, y * Z
    if view == 'front':
        caixa(c, x - 15, y - 84, 30, 36, T, face=3)
        for k in range(3): caixa(c, x - 12, y - 80 + k * 10, 24, 6, T, face=4)                    # ripas do encosto
        caixa(c, x - 16, y - 51, 32, 18, T, face=5)                                                # assento visto de cima
        veio(c, x - 15, y - 50, 30, 16, T, random.Random(x), dens=0.3)
        caixa(c, x - 16, y - 33, 32, 6, T, face=2)
        caixa(c, x - 15, y - 27, 6, 27, T, face=3); caixa(c, x + 9, y - 27, 6, 27, T, face=2)
        hl(c, x - 9, y - 12, 18, T[1])                                                             # travessa
    elif view == 'back':
        caixa(c, x - 15, y - 69, 30, 39, T, face=3)
        for k in range(3): caixa(c, x - 12, y - 65 + k * 12, 24, 7, T, face=4)
        caixa(c, x - 15, y - 30, 30, 6, T, face=2)
        caixa(c, x - 15, y - 24, 6, 24, T, face=3); caixa(c, x + 9, y - 24, 6, 24, T, face=2)
    else:
        d = -1 if flip else 1; bx = x - 15 * d
        caixa(c, bx - 4, y - 84, 9, 60, T, face=3 if d > 0 else 2)                                 # montante do encosto
        for q in range(3): caixa(c, bx - 4 + (3 if d > 0 else -3), y - 78 + q * 18, 6, 6, T, face=4)
        caixa(c, x - 18, y - 48, 36, 18, T, face=5)
        veio(c, x - 17, y - 47, 34, 16, T, random.Random(x + 7), dens=0.3)
        caixa(c, x - 18, y - 30, 36, 6, T, face=2)
        caixa(c, x - 18, y - 24, 6, 24, T, face=3); caixa(c, x + 12, y - 24, 6, 24, T, face=2)
        hl(c, x - 12, y - 10, 24, T[1])
    sombra_contato(c, x - 18, y, 36, 6, 90)

def mesa(c, cx, yb, toalha=False):
    T = R['TIMB']; cx, yb = cx * Z, yb * Z
    sombra_contato(c, cx - 18, yb - 3, 36, 8, 110)
    elipse(c, cx, yb - 3, 21, 7, T, tons=(1, 1, 2, 2, 3))                                           # pé em cruz visto de cima
    caixa(c, cx - 6, yb - 51, 12, 46, T, face=3); vl(c, cx - 4, yb - 50, 44, T[5])
    elipse(c, cx, yb - 48, 36, 19, T, tons=(1, 1, 2, 2, 2))                                         # espessura do tampo
    if not toalha:
        pts = elipse(c, cx, yb - 54, 36, 19, T, tons=(3, 4, 4, 5, 6))
        for k in range(5):                                                                          # tábuas do tampo
            for x in range(cx - 34, cx + 35):
                y = yb - 66 + k * 6 + (x - cx) // 18
                if (x, y) in pts: px(c, x, y, T[2])
    else:
        pts = elipse(c, cx, yb - 54, 37, 20, R['CAL'], tons=(4, 5, 5, 6, 6))
        for (x, y) in pts:                                                                          # xadrez vermelho e branco
            if ((x - cx + 60) // 9 + (y - yb + 90) // 6) % 2 == 0: px(c, x, y, R['RED'][4] if (x + y) % 7 else R['RED'][3])
        for x in range(cx - 36, cx + 37):                                                           # barra caindo
            u = (x - cx) / 37; dy = int(19 * math.sqrt(max(0, 1 - u * u)))
            for j in range(5): px(c, x, yb - 54 + dy + j, R['RED'][2] if ((x // 9) % 2) else R['CAL'][3])
    # xícara e açucareiro
    caixa(c, cx - 15, yb - 66, 12, 9, R['CAL'], face=5); rect(c, cx - 14, yb - 65, 10, 2, (70, 42, 30)); px(c, cx - 3, yb - 63, R['CAL'][3])
    elipse(c, cx - 9, yb - 57, 9, 2.5, R['CAL'], tons=(3, 4, 5, 5, 6))
    caixa(c, cx + 6, yb - 68, 12, 12, R['CAL'], face=4); caixa(c, cx + 9, yb - 71, 6, 4, R['CAL'], face=5)

def props(rg):
    L = json.load(open('../assets/layout.json'))
    pos = {p['name']: p for p in L['props']}
    tA = (312, I.fy(3.9)); tB = (376, I.fy(5.0))
    feitos = {
        'chair_a_back': lambda c: cadeira(c, tA[0], tA[1] - 8, 'front'),
        'chair_b_back': lambda c: cadeira(c, tB[0], tB[1] - 8, 'front'),
        'table_a': lambda c: mesa(c, tA[0], tA[1]),
        'table_b': lambda c: mesa(c, tB[0], tB[1], toalha=True),
        'chair_a_l': lambda c: cadeira(c, tA[0] - 19, tA[1] + 4, 'side'),
        'chair_a_r': lambda c: cadeira(c, tA[0] + 19, tA[1] + 4, 'side', True),
        'chair_b_l': lambda c: cadeira(c, tB[0] - 19, tB[1] + 4, 'side'),
        'chair_b_f': lambda c: cadeira(c, tB[0], tB[1] + 17, 'back'),
        'aparador': lambda c: aparador_filtro(c),
    }
    for n, f in feitos.items():
        c = novo(); f(c)
        p = pos[n]; w, h = Image.open('../assets/prop_%s.png' % n).size
        x0, y0 = p['x'] * Z - 9, p['y'] * Z - 12                                                    # margem: o desenho novo pode ser um pouco maior
        Image.fromarray(c[y0:y0 + h * Z + 24, x0:x0 + w * Z + 18].copy(), 'RGBA').save(OUT + 'prop_%s.png' % n)
        pos[n]['hx'], pos[n]['hy'] = x0, y0
    json.dump({n: [p.get('hx'), p.get('hy')] for n, p in pos.items() if 'hx' in p}, open(OUT + 'offsets_hibit.json', 'w'))

def main():
    rg = random.Random(23)
    base = np.asarray(Image.open(OUT + 'bakery_interior_base.png').convert('RGBA')).copy()
    lay = novo()
    forno(lay, rg); lenha(lay, rg); janela(lay, rg); bancada(lay, rg); estante(lay, rg); nicho(lay); porta(lay, rg); lousa(lay)
    lay[..., :3] = np.clip(lay[..., :3] * np.array(E.AMB_INT), 0, 255).astype(np.uint8)              # mesma luz ambiente fria da cena
    out = Image.fromarray(base, 'RGBA'); out.alpha_composite(Image.fromarray(lay, 'RGBA'))
    out.save(OUT + 'bakery_interior_base.png')
    props(rg)

if __name__ == '__main__':
    main()
