"""Folha nativa colada (vistas encostadas): corta em quatro pela coluna mais vazia perto de cada quarto."""
import sys, numpy as np
from PIL import Image
sys.path.insert(0, 'novas'); import cortar as C
nome, alvo = sys.argv[1], int(sys.argv[2])
n = np.asarray(Image.open(f'novas/{nome}_nativo.png').convert('RGB')).copy()
bg = C.fundo_magenta(n)
for y in range(n.shape[0]):
    for x in range(n.shape[1]):
        if bg[y, x]:
            viz = [(y+dy, x+dx) for dy in (-1,0,1) for dx in (-1,0,1) if (dy or dx) and 0 <= y+dy < n.shape[0] and 0 <= x+dx < n.shape[1]]
            if sum(1 for p in viz if not bg[p]) >= 6: p = next(p for p in viz if not bg[p]); n[y, x] = n[p]; bg[y, x] = False
fg = ~bg; W = n.shape[1]; col = fg.sum(0)
cuts = [0] + [min(range(q - 6, q + 7), key=lambda x: (col[x], abs(x - q))) for q in (W // 4, W // 2, 3 * W // 4)] + [W]
rgba = np.dstack([n, np.where(bg, 0, 255).astype(np.uint8)]); rgba[bg] = 0
ys = np.nonzero(fg.any(1))[0]; f = alvo / (ys.max() - ys.min() + 1); print(nome, cuts, round(f, 3))
for i, v in enumerate(('front', '34', 'side', 'back')):
    c = rgba[ys.min():ys.max() + 1, cuts[i]:cuts[i + 1]].copy()
    # tira o que pertence à vista vizinha: fica só o maior bloco conectado de colunas
    r = C.reamostrar(c, f); yy = np.nonzero(r[..., 3].any(1))[0]; xx = np.nonzero(r[..., 3].any(0))[0]
    Image.fromarray(r[yy.min():yy.max() + 1, xx.min():xx.max() + 1], 'RGBA').save(f'in/{nome}_{v}.png')
