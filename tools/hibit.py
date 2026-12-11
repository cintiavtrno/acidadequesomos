"""Ferramentas para desenhar direto na escala alta (3x), pixel a pixel, com rampas longas e luz de cima.
Canvas é um array numpy (H, W, 4) uint8 em coordenadas da cena grande (1440x810)."""
import math, random
import numpy as np
from pxl import mix

def novo(w=1440, h=810): return np.zeros((h, w, 4), np.uint8)

def rampa7(r5, frio=(52, 40, 86), quente=(255, 238, 200)):
    """5 tons da paleta do jogo -> 7 tons: sombra funda puxando para o violeta e luz quente."""
    r = [tuple(c) for c in r5]
    return [mix(r[0], frio, 0.30)] + r + [mix(r[-1], quente, 0.35)]

def px(c, x, y, col, a=255):
    x, y = int(x), int(y)
    if 0 <= x < c.shape[1] and 0 <= y < c.shape[0]:
        if a >= 255: c[y, x] = (*col[:3], 255)
        else:
            t = a / 255.0; b = c[y, x]
            if b[3] == 0: c[y, x] = (*col[:3], a)
            else: c[y, x, :3] = [int(b[i] * (1 - t) + col[i] * t) for i in range(3)]; c[y, x, 3] = max(b[3], a)

def rect(c, x, y, w, h, col, a=255):
    if a >= 255:
        c[max(0, y):max(0, y + h), max(0, x):max(0, x + w)] = (*col[:3], 255)
    else:
        for yy in range(y, y + h):
            for xx in range(x, x + w): px(c, xx, yy, col, a)
def hl(c, x, y, w, col, a=255): rect(c, x, y, w, 1, col, a)
def vl(c, x, y, h, col, a=255): rect(c, x, y, 1, h, col, a)

def caixa(c, x, y, w, h, R, face=3, borda=True, luz=True):
    """Caixa chanfrada: face, luz no topo e à esquerda, sombra embaixo e à direita, contorno fundo."""
    rect(c, x, y, w, h, R[face])
    if luz: hl(c, x + 1, y + 1, w - 2, R[min(6, face + 2)]); vl(c, x + 1, y + 1, h - 2, R[min(6, face + 1)])
    hl(c, x + 1, y + h - 2, w - 2, R[max(0, face - 1)]); vl(c, x + w - 2, y + 1, h - 2, R[max(0, face - 1)])
    if borda:
        hl(c, x, y, w, R[0]); hl(c, x, y + h - 1, w, R[0]); vl(c, x, y, h, R[0]); vl(c, x + w - 1, y, h, R[0])

def painel(c, x, y, w, h, R, rg):
    """Almofada de marcenaria rebaixada: moldura chanfrada (luz em cima/esquerda do rebaixo invertida) e campo com veio."""
    rect(c, x, y, w, h, R[2])
    hl(c, x, y, w, R[0]); vl(c, x, y, h, R[0])                       # rebaixo: sombra em cima e à esquerda
    hl(c, x + 1, y + 1, w - 1, R[1]); vl(c, x + 1, y + 1, h - 1, R[1])
    hl(c, x, y + h - 1, w, R[5]); vl(c, x + w - 1, y, h, R[4])       # quina de baixo/direita pega luz
    hl(c, x + 1, y + h - 2, w - 2, R[4])
    # campo central levantado
    cx0, cy0, cw, ch = x + 5, y + 5, w - 10, h - 10
    rect(c, cx0, cy0, cw, ch, R[3]); hl(c, cx0, cy0, cw, R[4]); vl(c, cx0, cy0, ch, R[4]); hl(c, cx0, cy0 + ch - 1, cw, R[2]); vl(c, cx0 + cw - 1, cy0, ch, R[2])
    for i in range(4):                                                 # chanfro diagonal nos cantos
        px(c, x + 2 + i, y + 2 + i, R[1]); px(c, x + w - 3 - i, y + h - 3 - i, R[4])
        px(c, x + w - 3 - i, y + 2 + i, R[2]); px(c, x + 2 + i, y + h - 3 - i, R[3])
    veio(c, cx0 + 1, cy0 + 1, cw - 2, ch - 2, R, rg, vertical=True, dens=0.07)

def veio(c, x, y, w, h, R, rg, vertical=False, dens=0.16):
    """Veio de madeira: fios de 1 px, levemente ondulados, um tom abaixo; alguns pontos de luz."""
    n = max(1, int((w if vertical else h) * dens))
    for k in range(n):
        if vertical:
            x0 = x + rg.randint(0, max(0, w - 1)); fase = rg.random() * 6
            for yy in range(y, y + h):
                if rg.random() < 0.82:
                    xx = int(x0 + 0.8 * math.sin(yy * 0.09 + fase))
                    if x <= xx < x + w: b = c[yy, xx]; c[yy, xx, :3] = (b[:3] * 0.95).astype(np.uint8)
        else:
            y0 = y + rg.randint(0, max(0, h - 1)); fase = rg.random() * 6
            for xx in range(x, x + w):
                if rg.random() < 0.82:
                    yy = int(y0 + 0.8 * math.sin(xx * 0.07 + fase))
                    if y <= yy < y + h: b = c[yy, xx]; c[yy, xx, :3] = (b[:3] * 0.95).astype(np.uint8)

def elipse(c, cx, cy, rx, ry, R, luz=(-0.5, -0.8), borda=True, tons=(1, 2, 3, 4, 5)):
    """Volume arredondado (pão, bolo, cesto): sombreado por normal de elipse com luz de cima/esquerda."""
    lx, ly = luz; n = math.hypot(lx, ly); lx, ly = lx / n, ly / n
    pts = {}
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            u, v = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            d = u * u + v * v
            if d <= 1: pts[(x, y)] = (u, v, d)
    for (x, y), (u, v, d) in pts.items():
        nz = math.sqrt(max(0, 1 - d)); s = max(0, -(u * lx + v * ly)) * 0.8 + nz * 0.45
        k = tons[min(len(tons) - 1, int(s * len(tons) * 0.85))]
        if borda and any((x + a, y + b) not in pts for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): k = 0 if v > -0.2 else tons[0]
        px(c, x, y, R[k])
    return pts

def sombra_contato(c, x, y, w, h, a=90):
    for j in range(h):
        aa = int(a * (1 - j / h) ** 1.4)
        for i in range(w):
            if (i + j) % 2 == 0 or j < h // 2: px(c, x + i, y + j, (18, 10, 28), aa)
