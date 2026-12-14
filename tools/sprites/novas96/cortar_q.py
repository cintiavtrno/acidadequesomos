"""Folha grande sem grade com as quatro vistas encostadas (saias que se tocam): corta pela coluna mais vazia perto de
cada quarto e reduz cada vista como o cortar96."""
import sys, numpy as np
from PIL import Image
import cortar96 as C
nome, alvo, dest = sys.argv[1], int(sys.argv[2]), sys.argv[3]
a = np.asarray(Image.open(nome + '.png').convert('RGB')); fg = C.mascara(a)
W = a.shape[1]; col = fg.sum(0); j = W // 12
cuts = [0] + [min(range(q - j, q + j), key=lambda x: col[x]) for q in (W // 4, W // 2, 3 * W // 4)] + [W]
pal = C.paleta(a, fg); idx = C.quantizar(a, pal)
ys = np.nonzero(fg.any(1))[0]; f = alvo / (ys.max() - ys.min() + 1); print(nome, cuts, round(f, 3))
for n, v in enumerate(('front', '34', 'side', 'back')):
    c0, c1 = cuts[n], cuts[n + 1]
    r = C.reduzir(idx[ys.min():ys.max() + 1, c0:c1], fg[ys.min():ys.max() + 1, c0:c1], f)
    rgba = np.zeros(r.shape + (4,), np.uint8); m = r >= 0; rgba[m, :3] = pal[r[m]]; rgba[m, 3] = 255
    yy = np.nonzero(m.any(1))[0]; xx = np.nonzero(m.any(0))[0]
    Image.fromarray(rgba[yy.min():, xx.min():xx.max() + 1], 'RGBA').save(f'{dest}/{nome}_{v}.png')
