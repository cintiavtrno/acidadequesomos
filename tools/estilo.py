"""Linguagem ilustrada (dez. 2026): uma luz principal por cena, sombra projetada, ambiente frio, fontes quentes.
Regras que valem para todas as cenas:
- a luz multiplica a cor (ganho), nunca mistura com uma cor chapada: o desenho por baixo continua legível;
- a sombra projetada é um degrau frio (multiplica), com borda dura;
- nada de gradiente liso nem elipse borrada: transições em degraus ou pontilhado ordenado;
- piso de interior em ladrilho hidráulico (roseta de 4 peças).
"""
import math
from pxl import mix

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
def bayer(x, y): return (BAYER[y % 4][x % 4] + 0.5) / 16.0

AMB_INT = (0.80, 0.83, 1.00)      # ambiente de interior (sem sol direto)
SUN = (1.36, 1.20, 0.94)          # ganho do sol
SUN_EDGE = (1.15, 1.08, 0.98)     # penumbra de 1 px
SUN_OBJ = (1.22, 1.12, 0.97)      # objeto tocado pelo sol
CAST = (0.80, 0.82, 1.02)         # sombra projetada dentro do sol
WARM = (255, 150, 70)             # brasa / lâmpada

def gain(px, x, y, g):
    r, gg, b, a = px[x, y]
    if a == 0: return
    px[x, y] = (min(255, round(r * g[0])), min(255, round(gg * g[1])), min(255, round(b * g[2])), a)

def toward(px, x, y, col, amt):
    r, g, b, a = px[x, y]
    if a == 0: return
    px[x, y] = (*mix((r, g, b), col, amt), a)

def ambient(im, box, g, skip=None):
    px = im.load(); x0, y0, x1, y1 = box
    for y in range(max(0, y0), min(im.height, y1)):
        for x in range(max(0, x0), min(im.width, x1)):
            if px[x, y][3] and not (skip and px[x, y][:3] == skip): gain(px, x, y, g)

def glow(im, cx, cy, rings, col=WARM):
    """Calor de fonte quente em anéis elípticos de borda dura (rx, ry, intensidade)."""
    px = im.load()
    for rx, ry, amt in rings:
        for y in range(int(cy - ry), int(cy + ry) + 1):
            for x in range(int(cx - rx), int(cx + rx) + 1):
                if 0 <= x < im.width and 0 <= y < im.height and ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                    toward(px, x, y, col, amt)

def sun_patch(im, mask, shadow):
    """Recorte de sol no piso: ganho no miolo, penumbra pontilhada de 1 px, sombra projetada fria."""
    px = im.load()
    for (x, y) in mask:
        if not (0 <= x < im.width and 0 <= y < im.height): continue
        if (x, y) in shadow: gain(px, x, y, CAST); continue
        edge = any((x + dx, y + dy) not in mask for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        gain(px, x, y, SUN_EDGE if edge and (x + y) % 2 else SUN)

def ladrilho(c, box, cols, rng, TW=24, TH=14, wear=None, VOID=None):
    """Ladrilho hidráulico em 3/4. cols = fundo, roseta, centro, rejunte, miolo. wear = (x0, x1, y0, y1, cx) trilho de uso."""
    X0, YB, X1, YF = box
    bg, ros, cen, grout, core = cols
    for y in range(YB, YF):
        for x in range(X0, X1):
            u = (x - X0) % TW; v = (y - YB) % TH
            du = min(u, TW - 1 - u) / (TW / 2.0); dv = min(v, TH - 1 - v) / (TH / 2.0)
            cu = abs(u - (TW - 1) / 2.0) / (TW / 2.0); cv = abs(v - (TH - 1) / 2.0) / (TH / 2.0)
            rc = math.hypot(du, dv); col = bg
            if rc < 0.52: col = ros
            if rc < 0.24: col = core
            if cu + cv < 0.36: col = cen
            if 0.36 <= cu + cv < 0.46 and (x + y) % 2 == 0: col = cen
            if u == 0 or v == 0: col = grout
            c.pset(x, y, col)
    if wear:
        wx0, wx1, wy0, wy1, wcx = wear
        for y in range(wy0, wy1):
            for x in range(wx0, wx1):
                k = (1 - abs(x - wcx) / ((wx1 - wx0) / 2.0)) * (y - wy0) / float(wy1 - wy0)
                if k > 0 and bayer(x, y) < k * 0.9:
                    r, g, b, a = c.get(x, y); c.pset(x, y, mix((r, g, b), bg, 0.45))
        for _ in range(26):
            x = rng.randint(X0 + 6, X1 - 8); y = rng.randint(YB + 6, YF - 4)
            if (x - X0) % TW and (y - YB) % TH:
                c.pset(x, y, mix(grout, bg, 0.3)); c.pset(x + 1, y, mix(grout, bg, 0.5))

def window_sun(win, yb, kx, ky, box, mull_v=True, mull_h=None, frame=2):
    """Projeção no piso da luz que passa por uma janela da parede de fundo (3/4 oblíquo).
    win = (x, y, w, h) da abertura; yb = linha do piso na parede; por 1 px de altura o raio anda ky em profundidade e kx em x."""
    wx, wy, ww, wh = win; X0, Y0, X1, Y1 = box
    m = set()
    for wyy in range(wy, wy + wh):
        h = yb - wyy
        for wxx in range(wx, wx + ww):
            lx, ly = wxx - wx, wyy - wy
            if lx < frame or lx >= ww - frame or ly < frame or ly >= wh - frame: continue
            if mull_v and ww // 2 - 1 <= lx <= ww // 2: continue
            if mull_h and mull_h[0] <= ly <= mull_h[1]: continue
            fx = wxx + kx * h; fy = yb + ky * h
            for ox in (0, 1):
                for oy in (0, 1): m.add((int(fx) + ox, int(fy) + oy))
    return {(x, y) for (x, y) in m if X0 <= x < X1 and Y0 <= y < Y1}

def cast(props, kx, ky, clip):
    """Sombra projetada de objetos (silhueta achatada na direção do raio), recortada pela área de luz."""
    sh = set()
    for p in props:
        im = p['im']; al = im.split()[3].load()
        for yy in range(im.height):
            for xx in range(im.width):
                if al[xx, yy] < 200: continue
                sx, sy = p['x'] + xx, p['y'] + yy; h = p['base'] - sy
                if h < 0: continue
                fx = int(round(sx + kx * h)); fy = int(round(p['base'] + ky * h))
                sh.add((fx, fy)); sh.add((fx, fy + 1))
    return {q for q in sh if q in clip}

def light_props(props, kx, ky, lit, shadow=None):
    """Ganho de sol nos pixels de objeto que o raio alcança: o ponto do piso alinhado ao raio cai no recorte
    e não está na sombra de OUTRO objeto (a sombra do próprio objeto não conta)."""
    own = [cast([p], kx, ky, lit) for p in props]
    for i, p in enumerate(props):
        others = set().union(*[own[j] for j in range(len(props)) if j != i]) if len(props) > 1 else set()
        im = p['im']; px = im.load()
        for yy in range(im.height):
            for xx in range(im.width):
                if px[xx, yy][3] < 128: continue
                sx, sy = p['x'] + xx, p['y'] + yy; h = p['base'] - sy
                q = (int(round(sx + kx * h)), int(round(p['base'] + ky * h)))
                if q in lit and q not in others: gain(px, xx, yy, SUN_OBJ)

def _ruido(w, h, escala, seed):
    """Ruído de valor suave (bilinear) em grade grossa: manchas orgânicas, sem padrão repetido."""
    import numpy as np
    rg = np.random.default_rng(seed)
    gw, gh = int(w / escala) + 2, int(h / escala) + 2
    g = rg.random((gh, gw))
    ys, xs = np.mgrid[0:h, 0:w] / escala
    x0, y0 = xs.astype(int), ys.astype(int); fx, fy = xs - x0, ys - y0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b_, c, d = g[y0, x0], g[y0, x0 + 1], g[y0 + 1, x0], g[y0 + 1, x0 + 1]
    return a * (1 - fx) * (1 - fy) + b_ * fx * (1 - fy) + c * (1 - fx) * fy + d * fx * fy

VERMELHAO = [(96, 34, 30), (122, 44, 36), (142, 54, 42), (160, 66, 50), (178, 84, 62), (196, 112, 86)]
VERDE = [(44, 84, 66), (60, 108, 84), (72, 124, 96), (84, 140, 108), (98, 156, 120), (128, 180, 146)]

def cimento_queimado(c, box, rng, ramp=None, gasto_x=240, refl=(238, 276), sh=None):
    """Cimento pigmentado queimado e encerado (vermelhão ou verde): massa única, sem junta. Manchas largas da queima,
    marcas de desempenadeira, cera acumulada junto às paredes, gasto no caminho da porta, reflexo da janela."""
    import numpy as np, math
    ramp = ramp or VERMELHAO
    X0, YB, X1, YF = box; w, h = X1 - X0, YF - YB
    n = 0.55 * _ruido(w, h, 34, 1) + 0.30 * _ruido(w, h, 13, 2) + 0.15 * _ruido(w, h, 5, 3)      # queima irregular
    yy, xx = np.mgrid[0:h, 0:w]
    borda = np.minimum(np.minimum(xx, w - 1 - xx), yy) 
    n -= np.clip(1 - borda / 10.0, 0, 1) * 0.22                                                   # cera escura nos cantos
    dx = (xx + X0 - gasto_x) / 30.0; dy = (yy - h) / 70.0
    gasto = np.clip(1 - (dx * dx + dy * dy), 0, 1)                                                # caminho porta -> mesa/fogão
    refl = ((xx + X0 >= refl[0]) & (xx + X0 < refl[1]) & (yy < 40)) * np.clip(1 - yy / 40.0, 0, 1)       # reflexo da porta-janela no encerado
    for y in range(h):
        for x in range(w):
            v = n[y, x] + 0.10 * refl[y, x]
            d = ((x * 5 + y * 3) % 7) / 7.0 - 0.5                                                 # pontilhado na fronteira dos tons
            k = int(np.clip((v - 0.12) / 0.20 + d * 0.45, 0, 3)) + 1
            col = ramp[k]
            if gasto[y, x] > 0 and ((x + y) % 2 == 0 or gasto[y, x] > 0.55):
                col = mix(col, mix(ramp[4], (176, 168, 156), 0.5), 0.22 * gasto[y, x] + 0.08)                         # cera gasta: o cimento aparece
            c.pset(X0 + x, YB + y, col)
    for _ in range(7):                                                                             # marcas de desempenadeira (arcos)
        cx, cy, r = rng.randint(X0 + 20, X1 - 20), rng.randint(YB + 10, YF - 6), rng.randint(8, 16)
        a0 = rng.uniform(0, math.pi)
        for t in range(14):
            a = a0 + t * 0.09; x, y = int(cx + math.cos(a) * r), int(cy + math.sin(a) * r * 0.5)
            if X0 < x < X1 and YB < y < YF:
                r_, g_, b_, _ = c.get(x, y); c.pset(x, y, mix((r_, g_, b_), ramp[5], 0.18))
    for _ in range(3):                                                                             # trincas de cabelo
        x, y = rng.randint(X0 + 30, X1 - 60), rng.randint(YB + 20, YF - 20)
        for i in range(rng.randint(10, 22)):
            x += rng.choice((1, 1, 2)); y += rng.choice((-1, 0, 0, 1))
            if X0 < x < X1 and YB < y < YF: c.pset(x, y, mix(ramp[1], ramp[2], 0.4))
    if sh: c.shade(X0, YB, X1 - X0, 2, sh[1]); c.shade(X0, YB + 2, X1 - X0, 3, sh[0])

