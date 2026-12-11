"""Remove o resíduo marsala (franja avermelhada do fundo recortado) dos sprites.
Critério: pixel até 2 px da borda, matiz entre 325° e 6°, saturação > 0,38, e que não faça parte de uma área vermelha
legítima (suspensório, elástico: precisa de 3+ vizinhos internos do mesmo tom). Vira a cor do vizinho interno mais
próximo escurecida (contorno colorido)."""
import sys, glob, colorsys, os
from PIL import Image
def hsv(c): return colorsys.rgb_to_hsv(*[v / 255 for v in c[:3]])
def marsala(c):
    h, s, v = hsv(c); h *= 360
    return (h >= 325 or h <= 6) and s > 0.38
def limpar(im):
    im = im.convert('RGBA'); p = im.load(); W, H = im.size
    def alpha(x, y): return p[x, y][3] if 0 <= x < W and 0 <= y < H else 0
    dist = {}
    for y in range(H):
        for x in range(W):
            if not p[x, y][3]: continue
            d = 9
            for r in (1, 2):
                if any(alpha(x + dx, y + dy) == 0 for dx in range(-r, r + 1) for dy in range(-r, r + 1)): d = r; break
            dist[(x, y)] = d
    alvo = []
    for (x, y), d in dist.items():
        if d > 2 or not marsala(p[x, y]): continue
        iguais = sum(1 for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx or dy) and alpha(x + dx, y + dy) and dist.get((x + dx, y + dy), 0) > 2 and marsala(p[x + dx, y + dy]))
        if iguais >= 3: continue
        alvo.append((x, y))
    novo = im.copy(); q = novo.load()
    for (x, y) in alvo:
        cand = []
        for r in (1, 2, 3):
            for dx in range(-r, r + 1):
                for dy in range(-r, r + 1):
                    xx, yy = x + dx, y + dy
                    if alpha(xx, yy) and (xx, yy) not in alvo and not marsala(p[xx, yy]): cand.append((abs(dx) + abs(dy), p[xx, yy]))
            if cand: break
        if not cand: q[x, y] = (0, 0, 0, 0); continue
        c = min(cand)[1]
        f = 0.62 if dist[(x, y)] == 1 else 0.85
        q[x, y] = (int(c[0] * f), int(c[1] * f), int(c[2] * f), 255)
    return novo, alvo
if __name__ == '__main__':
    os.makedirs('limpo', exist_ok=True)
    for f in sorted(glob.glob('in/*.png')):
        n, a = limpar(Image.open(f)); n.save('limpo/' + os.path.basename(f)); print(os.path.basename(f), len(a))
