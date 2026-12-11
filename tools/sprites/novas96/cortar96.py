"""Folhas de 1996 (geradas sem grade de pixel fixa): tira o magenta, separa fileiras e figuras, reduz a paleta e
reamostra cada figura pela cor de maior área até a altura do jogo. Fileira de cima = 4 vistas; de baixo = quadros de ação."""
import sys, json
import numpy as np
from PIL import Image
from collections import Counter
from scipy import ndimage

def mascara(a):
    r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
    mag = (r > 150) & (b > 150) & (g < 110) & (r - g > 100) & (b - g > 100)
    fg = ~mag
    fg = ndimage.binary_opening(fg, iterations=1)
    return fg

def faixas(v, gap, minlen):
    idx = np.nonzero(v)[0]; out = []
    if not len(idx): return out
    s = idx[0]; p = idx[0]
    for i in idx[1:]:
        if i - p > gap: out.append((s, p + 1)); s = i
        p = i
    out.append((s, p + 1))
    return [o for o in out if o[1] - o[0] >= minlen]

def figuras(fg):
    rows = faixas(fg.sum(1) > 2, 20, 80)
    res = []
    for (y0, y1) in rows:
        cols = faixas(fg[y0:y1].sum(0) > 0, 14, 25)
        # funde pedaços estreitos (baqueta solta, cabo) ao vizinho mais próximo
        cols = sorted(cols)
        m = []
        if len(cols) >= 2 and len(rows) > 1 and (y0, y1) != rows[0]:
            pass
        for c in cols:
            if m and (c[1] - c[0] < 70 or m[-1][1] - m[-1][0] < 70) and c[0] - m[-1][1] < 40: m[-1] = (m[-1][0], c[1])
            else: m.append(c)
        # pedaço largo demais = dois quadros ligados (cabo do microfone): corta na coluna mais vazia do meio
        if len(m) > 2:
            med = float(np.median([c[1] - c[0] for c in m])); m2 = []
            for c in m:
                if c[1] - c[0] > 1.6 * med:
                    cnt = fg[y0:y1, c[0]:c[1]].sum(0); a_, b_ = int(len(cnt) * .3), int(len(cnt) * .7)
                    cut = c[0] + a_ + int(np.argmin(cnt[a_:b_])); m2 += [(c[0], cut), (cut, c[1])]
                else: m2.append(c)
            m = m2
        res.append(((y0, y1), m))
    return res

def paleta(a, fg, n=40):
    from PIL import Image as I
    px = a[fg].reshape(-1, 1, 3)
    im = I.fromarray(px.astype(np.uint8)).quantize(colors=n, method=I.Quantize.MEDIANCUT, dither=I.Dither.NONE)
    pal = np.array(im.getpalette()[:n * 3]).reshape(-1, 3)
    return pal

def quantizar(a, pal):
    d = ((a[..., None, :].astype(int) - pal[None, None]) ** 2).sum(-1)
    return d.argmin(-1)

def reduzir(idx, fg, f):
    H, W = idx.shape; h, w = max(1, round(H * f)), max(1, round(W * f))
    out = np.full((h, w), -1, int)
    for j in range(h):
        y0, y1 = int(j / f), max(int(j / f) + 1, int((j + 1) / f))
        for i in range(w):
            x0, x1 = int(i / f), max(int(i / f) + 1, int((i + 1) / f))
            blk = fg[y0:y1, x0:x1]
            if blk.mean() < 0.45: continue
            v = idx[y0:y1, x0:x1][blk]
            out[j, i] = Counter(v.tolist()).most_common(1)[0][0]
    return out

if __name__ == '__main__':
    nome, alvo = sys.argv[1], int(sys.argv[2]); dest = sys.argv[3]
    a = np.asarray(Image.open(nome + '.png').convert('RGB'))
    fg = mascara(a)
    figs = figuras(fg)
    pal = paleta(a, fg); idx = quantizar(a, pal)
    (ty0, ty1), top = figs[0]
    alt = max(np.nonzero(fg[ty0:ty1, c0:c1].any(1))[0].max() - np.nonzero(fg[ty0:ty1, c0:c1].any(1))[0].min() + 1 for c0, c1 in top)
    f = alvo / alt
    info = {'fator': f, 'vistas': len(top), 'acao': 0}
    nomes = ('front', '34', 'side', 'back')
    # fileira de ação: o gerador costuma desenhar menor; acerta pela altura dos quadros sem braço levantado
    alts = []
    for k, (row, cols) in enumerate(figs[:2]):
        y0, y1 = row; hs = []
        for c0, c1 in cols:
            ys = np.nonzero(fg[y0:y1, c0:c1].any(1))[0]; hs.append(ys.max() - ys.min() + 1)
        alts.append(hs)
    fator_linha = [f, f]
    if len(figs) > 1:
        ref = alts[0][2]                                                                     # vista de lado
        fator_linha[1] = f * min(1.14, max(1.0, ref / np.median(alts[1])))
        info['fator_acao'] = fator_linha[1]
    for k, (row, cols) in enumerate(figs[:2]):
        f = fator_linha[k]
        y0, y1 = row
        base = max(np.nonzero(fg[y0:y1, c0:c1].any(1))[0].max() for c0, c1 in cols) + y0 + 1
        for n, (c0, c1) in enumerate(cols):
            sub = fg[y0:base, c0:c1]; ys = np.nonzero(sub.any(1))[0]
            yy0 = y0 + ys.min() if k == 0 else y0
            r = reduzir(idx[yy0:base, c0:c1], fg[yy0:base, c0:c1], f)
            rgba = np.zeros(r.shape + (4,), np.uint8); m = r >= 0
            rgba[m, :3] = pal[r[m]]; rgba[m, 3] = 255
            yy = np.nonzero(m.any(1))[0]; xx = np.nonzero(m.any(0))[0]
            if k == 0:
                rgba = rgba[yy.min():, xx.min():xx.max() + 1]
                if n < 4: Image.fromarray(rgba, 'RGBA').save(f'{dest}/{nome}_{nomes[n]}.png')
            else:
                rgba = rgba[:, xx.min():xx.max() + 1]                                       # mantém a base comum (pulo continua pulo)
                Image.fromarray(rgba, 'RGBA').save(f'{dest}/{nome}_acao_{n}.png'); info['acao'] += 1
    print(nome, round(f, 3), [len(c) for _, c in figs], info)
