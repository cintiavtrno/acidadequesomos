"""Tira a franja magenta/marsala que o fundo deixa no contorno: o pixel de borda com matiz entre 285° e 8° vira a cor
do vizinho interno mais próximo, escurecida (contorno colorido, como no resto do elenco)."""
import sys, colorsys
import numpy as np
from PIL import Image
def suspeito(c):
    h, s, v = colorsys.rgb_to_hsv(*(int(x) / 255 for x in c[:3])); h *= 360
    return (h >= 285 or h <= 8) and s > 0.45 and v > 0.12
def limpar(a):
    a = a.copy(); H, W = a.shape[:2]
    for passo in range(2):
        al = a[..., 3] > 0
        borda = al & ~(np.roll(al, 1, 0) & np.roll(al, -1, 0) & np.roll(al, 1, 1) & np.roll(al, -1, 1))
        alvo = [(y, x) for y, x in zip(*np.nonzero(borda)) if suspeito(a[y, x])]
        S = set(alvo); b = a.copy()
        for y, x in alvo:
            cand = []
            for r in (1, 2, 3):
                for dy in range(-r, r + 1):
                    for dx in range(-r, r + 1):
                        yy, xx = y + dy, x + dx
                        if 0 <= yy < H and 0 <= xx < W and al[yy, xx] and (yy, xx) not in S and not borda[yy, xx] and not suspeito(a[yy, xx]):
                            cand.append((abs(dy) + abs(dx), tuple(a[yy, xx, :3])))
                if cand: break
            if not cand: b[y, x, 3] = 0; continue
            c = min(cand)[1]; f = 0.55 if passo == 0 else 0.75
            b[y, x, :3] = [int(v * f) for v in c]
        a = b
    return a
if __name__ == '__main__':
    for w in sys.argv[1:]:
        for v in ('front', '34', 'side', 'back'):
            a = np.asarray(Image.open(f'in/{w}_{v}.png').convert('RGBA'))
            Image.fromarray(limpar(a), 'RGBA').save(f'limpo/{w}_{v}.png')
