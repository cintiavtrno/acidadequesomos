"""Corta uma folha de turnaround (4 vistas, pixel art ampliada) nas quatro vistas no tamanho do jogo.
1) acha a grade (6 px na folha = 1 pixel de arte) e a fase dela; 2) reduz cada célula à cor mais frequente;
3) tira o fundo (magenta, ou o degradê escuro da folha da Lúcia por inundação a partir das bordas);
4) separa as vistas pelas colunas vazias; 5) reamostra para a altura alvo pela cor de maior área coberta."""
import sys, json
import numpy as np
from PIL import Image
from collections import Counter

def fase(a, s):
    best = None
    for ox in range(s):
        sc = np.abs(np.diff(a[:, ox::s][:, :-1].astype(int) - a[:, ox + s - 1::s][:, :a[:, ox::s].shape[1] - 1].astype(int), axis=0)).sum() if False else 0
    # fase pela posição das bordas de cor: as trocas caem quase sempre no mesmo resto da divisão por s
    d = np.abs(np.diff(a.astype(int), axis=1)).sum(2) > 40
    cx = Counter((np.nonzero(d)[1] + 1) % s).most_common(1)[0][0]
    d = np.abs(np.diff(a.astype(int), axis=0)).sum(2) > 40
    cy = Counter((np.nonzero(d)[0] + 1) % s).most_common(1)[0][0]
    return cx, cy

def reduzir(a, s, ox, oy):
    H, W = a.shape[:2]; h, w = (H - oy) // s, (W - ox) // s
    out = np.zeros((h, w, 3), np.uint8)
    for j in range(h):
        for i in range(w):
            c = a[oy + j * s + 1:oy + j * s + s - 1, ox + i * s + 1:ox + i * s + s - 1].reshape(-1, 3)
            q = Counter(map(tuple, (c // 4) * 4)).most_common(1)[0][0]
            out[j, i] = q
    return out

def magenta(c):
    r, g, b = int(c[0]), int(c[1]), int(c[2])
    return r > 150 and b > 150 and g < 120 and r - g > 90 and b - g > 90

def fundo_magenta(n):
    H, W = n.shape[:2]; bg = np.zeros((H, W), bool)
    for y in range(H):
        for x in range(W): bg[y, x] = magenta(n[y, x])
    return bg

def fundo_degrade(n, tol=34):
    """inundação a partir da borda: o fundo é liso, passo a passo muda pouco; o contorno do personagem é um salto"""
    H, W = n.shape[:2]; bg = np.zeros((H, W), bool); from collections import deque
    q = deque([(y, x) for y in range(H) for x in (0, W - 1)] + [(y, x) for x in range(W) for y in (0, H - 1)])
    for y, x in q: bg[y, x] = True
    nn = n.astype(int)
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < H and 0 <= xx < W and not bg[yy, xx]:
                if np.abs(nn[yy, xx] - nn[y, x]).sum() < tol: bg[yy, xx] = True; q.append((yy, xx))
    return bg

def vistas(fg):
    col = fg.sum(0) > 0; grupos = []; x = 0; W = len(col)
    while x < W:
        if col[x]:
            x0 = x
            while x < W and col[x]: x += 1
            grupos.append([x0, x])
        else: x += 1
    # junta pedaços separados por vãos pequenos (mão solta, ponta de prancheta)
    j = [grupos[0]]
    for g in grupos[1:]:
        if g[0] - j[-1][1] <= 6: j[-1][1] = g[1]
        else: j.append(g)
    j = sorted(j, key=lambda g: -(fg[:, g[0]:g[1]].sum()))[:4]
    return sorted(j)

def reamostrar(rgba, f):
    H, W = rgba.shape[:2]; h, w = max(1, round(H * f)), max(1, round(W * f))
    out = np.zeros((h, w, 4), np.uint8)
    for j in range(h):
        y0, y1 = j / f, (j + 1) / f
        for i in range(w):
            x0, x1 = i / f, (i + 1) / f; peso = Counter()
            for yy in range(int(y0), min(H, int(np.ceil(y1)))):
                wy = min(y1, yy + 1) - max(y0, yy)
                for xx in range(int(x0), min(W, int(np.ceil(x1)))):
                    wx = min(x1, xx + 1) - max(x0, xx)
                    peso[tuple(rgba[yy, xx])] += wy * wx * (1.25 if rgba[yy, xx, 3] and int(rgba[yy, xx, 0]) + int(rgba[yy, xx, 1]) + int(rgba[yy, xx, 2]) < 200 else 1)   # contorno escuro não some
            out[j, i] = max(peso.items(), key=lambda t: t[1])[0]
    return out

if __name__ == '__main__':
    nome, alvo = sys.argv[1], int(sys.argv[2]); s = 6
    a = np.asarray(Image.open(f'{nome}.png').convert('RGB'))
    ox, oy = fase(a, s); n = reduzir(a, s, ox, oy)
    Image.fromarray(n).save(f'{nome}_nativo.png')
    bg = fundo_degrade(n) if nome == 'lucia' else fundo_magenta(n)
    # magenta solto dentro do corpo (respingo do gerador) vira o vizinho
    for y in range(n.shape[0]):
        for x in range(n.shape[1]):
            if bg[y, x] and nome != 'lucia':
                viz = [(y + dy, x + dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy or dx) and 0 <= y + dy < n.shape[0] and 0 <= x + dx < n.shape[1]]
                if sum(1 for p in viz if not bg[p]) >= 6:
                    p = next(p for p in viz if not bg[p]); n[y, x] = n[p]; bg[y, x] = False
    rgba = np.dstack([n, np.where(bg, 0, 255).astype(np.uint8)]); rgba[bg] = 0
    gs = vistas(~bg)
    ys = np.nonzero((~bg).any(1))[0]
    alt = ys.max() - ys.min() + 1
    f = alvo / alt
    print(nome, 'nativo', n.shape, 'altura', alt, 'vistas', gs, 'fator', round(f, 3))
    for g, v in zip(gs, ('front', '34', 'side', 'back')):
        c = rgba[ys.min():ys.max() + 1, g[0]:g[1]]
        r = reamostrar(c, f)
        yy = np.nonzero(r[..., 3].any(1))[0]; xx = np.nonzero(r[..., 3].any(0))[0]
        r = r[yy.min():yy.max() + 1, xx.min():xx.max() + 1]
        Image.fromarray(r, 'RGBA').save(f'../in/{nome}_{v}.png')
