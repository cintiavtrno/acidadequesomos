"""Balcão da padaria (1991) redesenhado em alta (3x): tampo de mármore, frente de madeira verde almofadada
com pintura gasta, vitrine com pão francês e bolos, cesto de vime com pano, caixa registradora, caderneta do
fiado com lápis, garrafa térmica e xícaras. Mesmo lugar e mesmo tamanho do balcão de interior.py."""
import random
import numpy as np
from PIL import Image
import interior as I
from hibit import *

def desenhar():
    c = novo(); rg = random.Random(19)
    Z = 3
    WOODr = rampa7(I.WOOD); CALr = rampa7(I.CAL); TIMBr = rampa7(I.TIMB); BREADr = rampa7(I.BREAD)
    STRAWr = rampa7(I.STRAW); IRONr = rampa7(I.IRON); REDr = rampa7(I.RED); STONEr = rampa7(I.STONE if hasattr(I, 'STONE') else I.IRON)
    cx0, cx1 = I.X0 * Z, 252 * Z
    f1 = I.fy(3.3) * Z; f0 = f1 - 24 * Z; t0 = f0 - 13 * Z
    W = cx1 - cx0
    # ---------- sombra no chão
    sombra_contato(c, cx0, f1, W + 9, 14, 120)
    # ---------- frente de madeira
    rect(c, cx0, f0, W, f1 - f0, WOODr[3])
    veio(c, cx0, f0, W, f1 - f0, WOODr, rg, vertical=True, dens=0.05)
    hl(c, cx0, f0, W, WOODr[6]); hl(c, cx0, f0 + 1, W, WOODr[5]); hl(c, cx0, f0 + 2, W, WOODr[4])      # aresta de cima
    for i, x in enumerate(range(cx0 + 18, cx1 - 42, 108)):
        painel(c, x, f0 + 12, 96, 42, WOODr, rg)
        if i == 3:                                                                                        # gaveta com puxador de ferro
            caixa(c, x + 38, f0 + 22, 18, 8, IRONr, face=4); hl(c, x + 40, f0 + 30, 14, (18, 10, 28))
    rect(c, cx0, f1 - 12, W, 12, WOODr[1]); hl(c, cx0, f1 - 12, W, WOODr[0]); hl(c, cx0, f1 - 11, W, WOODr[2])   # rodapé
    for k in range(70):                                                                                  # pintura gasta: arranhões e lascas
        x = rg.randint(cx0 + 4, cx1 - 8); y = rg.randint(f1 - 30, f1 - 3)
        if rg.random() < 0.6: hl(c, x, y, rg.randint(2, 7), WOODr[1])
        else: px(c, x, y, TIMBr[3]); px(c, x + 1, y, TIMBr[2])
    vl(c, cx1 - 1, f0, f1 - f0, WOODr[1]); vl(c, cx1 - 2, f0, f1 - f0, WOODr[2])
    rect(c, cx1, f0 + 3, 7, f1 - f0 - 3, WOODr[1]); vl(c, cx1 + 6, f0 + 3, f1 - f0 - 3, WOODr[0])         # lateral
    # ---------- tampo de mármore
    rect(c, cx0, t0, W, f0 - t0 - 9, CALr[4])
    for k in range(9):                                                                                   # veios cinza do mármore
        x = rg.randint(cx0, cx1 - 40); y = rg.randint(t0 + 3, f0 - 14); L = rg.randint(25, 70); dy = rg.uniform(-0.25, 0.25)
        for i in range(L):
            yy = int(y + i * dy + 1.2 * np.sin(i * 0.2)); xx = x + i
            if t0 < yy < f0 - 10 and rg.random() < 0.85: px(c, xx, yy, mix(CALr[4], STONEr[3], 0.35))
    for k in range(260):                                                                                 # grão
        px(c, rg.randint(cx0, cx1 - 1), rg.randint(t0, f0 - 11), CALr[3] if rg.random() < 0.5 else CALr[5])
    hl(c, cx0, t0, W, CALr[6]); hl(c, cx0, t0 + 1, W, CALr[5])
    # boleado da frente do tampo
    for j, k in enumerate((6, 5, 4, 3, 2, 2, 1, 1, 0)):
        hl(c, cx0, f0 - 9 + j, W + 3, CALr[k])
    vl(c, cx1 - 1, t0, f0 - t0 - 9, CALr[3])
    # ---------- vitrine
    vx, vw = 88 * Z, 64 * Z; vb = f0 - 12; vt = vb - 26 * Z
    rect(c, vx + 4, vt + 4, vw - 8, vb - vt - 10, (205, 222, 232))                                       # fundo claro atrás do vidro
    for sh_y, kind in ((vb - 30, 'pao'), (vb - 52, 'bolo')):
        rect(c, vx + 5, sh_y, vw - 10, 4, CALr[3]); hl(c, vx + 5, sh_y, vw - 10, CALr[6]); hl(c, vx + 5, sh_y + 3, vw - 10, CALr[1])
        if kind == 'pao':
            for k in range(9):                                                                            # pão francês: casca, pestana e farinha
                px_ = vx + 14 + k * 19 + rg.randint(-1, 1); py_ = sh_y - 6
                elipse(c, px_, py_, 9, 5.5, BREADr, tons=(2, 3, 4, 5, 6))
                for t in range(-5, 6):
                    if rg.random() < 0.8: px(c, px_ + t, py_ - 1 + (1 if abs(t) > 3 else 0), BREADr[6] if t % 2 else BREADr[5])
                px(c, px_ - 2, py_ - 3, (246, 236, 214)); px(c, px_ + 3, py_ - 2, (246, 236, 214))
        else:
            for k in range(3):                                                                            # bolos: corpo, cobertura, fatia cortada
                bx = vx + 18 + k * 58; by = sh_y
                caixa(c, bx, by - 17, 44, 17, BREADr, face=4)
                rect(c, bx + 1, by - 23, 42, 7, CALr[5]); hl(c, bx + 1, by - 23, 42, CALr[6]); hl(c, bx + 1, by - 17, 42, CALr[2])
                for i in range(0, 42, 4): px(c, bx + 2 + i, by - 16, CALr[5])                             # cobertura escorrendo
                rect(c, bx + 30, by - 23, 13, 22, (205, 222, 232))                                       # fatia faltando
                rect(c, bx + 30, by - 17, 2, 16, BREADr[5]); px(c, bx + 31, by - 21, CALr[6])
                for i in range(3): px(c, bx + 8 + i * 9, by - 25, REDr[4]); px(c, bx + 9 + i * 9, by - 25, REDr[5])
                rect(c, bx + 8, by - 3, 14, 5, CALr[6]); hl(c, bx + 8, by + 1, 14, CALr[2])               # etiqueta de preço
                for i in range(4): px(c, bx + 10 + i * 3, by - 1, IRONr[2])
    # vidro: reflexo do céu, faixas brilhantes, borda
    for y in range(vt + 4, vb - 6):
        for x in range(vx + 4, vx + vw - 4):
            b = c[y, x]
            if b[3]: c[y, x, :3] = [int(b[i] * 0.86 + (228, 238, 246)[i] * 0.14) for i in range(3)]
    for k, (ox, w_) in enumerate(((14, 7), (24, 3), (118, 5))):
        for y in range(vt + 6, vb - 10):
            x0 = vx + ox + int((vb - y) * 0.35)
            for i in range(w_):
                if vx + 4 <= x0 + i < vx + vw - 4: px(c, x0 + i, y, (255, 255, 255), 70 if k != 1 else 110)
    # moldura de madeira escura
    for x0, y0, w_, h_, face in ((vx, vt, vw, 6, 4), (vx, vb - 8, vw, 8, 3), (vx, vt, 6, vb - vt, 4), (vx + vw - 6, vt, 6, vb - vt, 2)):
        caixa(c, x0, y0, w_, h_, TIMBr, face=face)
    caixa(c, vx + vw // 2 - 2, vt, 4, vb - vt, TIMBr, face=3, borda=False)                                  # montante central
    # ---------- cesto de vime com pano xadrez
    kx, ky = 170 * Z, f0 - 26
    elipse(c, kx, ky + 8, 26, 13, STRAWr, tons=(2, 3, 3, 4, 5))
    for y in range(ky, ky + 20):
        for x in range(kx - 26, kx + 26):
            if (x - kx) ** 2 / 26 ** 2 + (y - ky - 8) ** 2 / 13 ** 2 <= 1 and y > ky + 3:
                if ((x // 3) + (y // 2)) % 2 == 0: px(c, x, y, STRAWr[2])                                    # trama
    for i in range(-22, 23, 4): elipse(c, kx + i, ky - 2 + abs(i) // 7, 7, 4.5, BREADr, tons=(2, 3, 4, 5, 6))
    for i in range(-16, 6):                                                                                  # ponta do pano caindo
        for j in range(0, 10 - abs(i + 5) // 2):
            px(c, kx + 22 + i // 2 + j // 3, ky + 2 + j, REDr[4] if ((i // 2 + j // 2) % 2) else CALr[6])
    # ---------- caixa registradora
    rx, ry = 206 * Z, f0 - 36
    caixa(c, rx, ry + 14, 66, 26, IRONr, face=3)
    caixa(c, rx + 6, ry - 6, 42, 22, IRONr, face=2)
    rect(c, rx + 9, ry - 3, 36, 11, (40, 52, 44)); hl(c, rx + 9, ry - 3, 36, (20, 26, 22))                    # visor
    for i, d in enumerate('0,00'):
        if d != ',': rect(c, rx + 22 + i * 5, ry + 1, 3, 4, (170, 220, 150))
    for row in range(2):
        for k in range(7):
            x = rx + 6 + k * 8; y = ry + 20 + row * 7
            rect(c, x, y, 5, 4, CALr[5]); hl(c, x, y + 3, 5, CALr[2]); px(c, x + 1, y + 1, CALr[6])
    rect(c, rx + 66, ry + 18, 4, 3, IRONr[4]); rect(c, rx + 69, ry + 12, 3, 10, IRONr[5])                    # manivela
    hl(c, rx + 2, ry + 38, 62, IRONr[1]); px(c, rx + 33, ry + 35, IRONr[6])
    # ---------- caderneta do fiado com lápis
    nx, ny = 231 * Z, f0 - 22
    caixa(c, nx, ny, 32, 16, REDr, face=3)
    hl(c, nx + 2, ny + 13, 28, CALr[5]); hl(c, nx + 2, ny + 12, 28, CALr[4])                                 # folhas
    for i in range(5): px(c, nx + 2, ny + 3 + i * 2, CALr[2])
    for i in range(26): px(c, nx + 4 + i, ny + 5 - i // 9, (226, 182, 72)); px(c, nx + 4 + i, ny + 6 - i // 9, (180, 130, 50))   # lápis
    px(c, nx + 30, ny + 2, (60, 40, 30))
    # ---------- garrafa térmica e xícaras
    gx, gy = 243 * Z, f0 - 52
    caixa(c, gx, gy + 6, 15, 42, CALr, face=4)
    vl(c, gx + 3, gy + 9, 36, CALr[6]); vl(c, gx + 11, gy + 9, 36, CALr[2])
    caixa(c, gx + 1, gy, 13, 8, REDr, face=4); hl(c, gx + 2, gy + 30, 11, REDr[3]); hl(c, gx + 2, gy + 31, 11, REDr[2])
    for k in range(2):
        xx = 149 * Z + k * 13; yy = f0 - 14
        elipse(c, xx + 4, yy + 11, 8, 2.5, CALr, tons=(3, 4, 5, 5, 6))
        caixa(c, xx, yy, 9, 9, CALr, face=5); rect(c, xx + 1, yy + 1, 7, 2, (70, 42, 30)); px(c, xx + 9, yy + 3, CALr[3]); px(c, xx + 10, yy + 4, CALr[3])
    # recorte no retângulo do prop original
    x0, y0 = 72 * Z, 128 * Z
    return Image.fromarray(c[y0:y0 + 62 * Z, x0:x0 + 183 * Z].copy(), 'RGBA')

if __name__ == '__main__':
    im = desenhar(); im.save('../assets/hires/prop_counter.png'); print(im.size)
