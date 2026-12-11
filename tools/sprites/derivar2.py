"""Segunda passada nos personagens derivados: cada um ganha cabelo, penteado, acessórios e altura próprios,
para não ser só o corpo de origem com outra roupa.
Bia: pele mais clara, cabelo cacheado solto até os ombros com luzes cor de mel, tiara amarela, bolsinha
atravessada no peito e 6 px mais alta (13 anos). Dona Bela: cabelo pintado de vinho preso em coque com flor
vermelha, argolas douradas, colar de contas vermelhas, sem o óculos na corrente e 5 px mais alta. Dona Zefa:
no lugar do óculos na corrente, as guias de contas. Seu Zé: bigode branco cheio e toalhinha listrada no ombro."""
import math, random, json
import numpy as np
from PIL import Image
from derivar import hsv, rgb, rampa_por_valor, zefa as zefa1, ze as ze1, bia as bia1, bela as bela1

VIEWS = ('front', '34', 'side', 'back')

def esticar(a, linhas):
    """duplica as linhas dadas (de baixo para cima, para os índices não mudarem)"""
    for r in sorted(linhas, reverse=True): a = np.concatenate([a[:r + 1], a[r:]], 0)
    return a

def mapa_y(y, linhas): return y + sum(1 for r in linhas if r < y)

def px(a, x, y, c, al=255):
    x, y = int(round(x)), int(round(y))
    if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]:
        if al >= 255 or a[y, x, 3] == 0: a[y, x] = (*c[:3], al if a[y, x, 3] == 0 else 255)
        else:
            t = al / 255; a[y, x, :3] = [int(a[y, x, i] * (1 - t) + c[i] * t) for i in range(3)]

# ------------------------------------------------------------------ Bia
CACHO = [(28, 16, 14), (50, 30, 22), (78, 48, 32), (116, 76, 44), (160, 112, 62), (200, 150, 86)]
GEOM = {   # cabeça (centro, raios), rabo de cavalo como cadeia de bolotas (x, y, r), rosto (cx, cy, rx, ry), elástico (x, y)
    'front': dict(c=(16.8, 11.5), r=(10.5, 11), rabo=[(16.8, 2.5, 5.5), (19.5, 1.5, 4.0), (14.0, 1.5, 4.0)], rosto=(16.8, 17.2, 7.0, 9.0), elast=None),
    '34':    dict(c=(15.5, 11.5), r=(10.2, 11), rabo=[(8.0, 6.0, 4.5), (6.5, 11.0, 4.5), (5.5, 16.5, 4.5), (5.5, 22.0, 4.0), (6.5, 27.0, 3.2)], rosto=(19.0, 17.2, 6.8, 9.0), elast=(9.5, 5)),
    'side':  dict(c=(13.5, 11.5), r=(9.8, 11), rabo=[(5.0, 6.5, 4.5), (3.8, 12.0, 4.5), (3.2, 17.5, 4.5), (3.5, 23.0, 4.0), (4.5, 28.0, 3.2)], rosto=(20.0, 17.0, 6.2, 9.2), elast=(6.5, 5)),
    'back':  dict(c=(16.5, 12.0), r=(11.0, 12), rabo=[(16.5, 7.0, 5.0), (16.5, 13.0, 5.0), (16.0, 19.0, 4.8), (16.8, 25.0, 4.2), (16.5, 30.0, 3.4)], rosto=None, elast=(16.5, 4)),
}

def cabelo_cacheado(a, v, rg):
    g = GEOM[v]; H, W = a.shape[:2]; cx, cy = g['c']; rx, ry = g['r']
    cap = np.zeros((H, W), bool); rabo = np.zeros((H, W), bool)
    for y in range(0, 40):
        for x in range(W):
            if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1 and y < cy + 3: cap[y, x] = True
            for (bx, by, br) in g['rabo']:
                if ((x + .5 - bx) / br) ** 2 + ((y + .5 - by) / (br * 0.95)) ** 2 <= 1: rabo[y, x] = True
    if g['rosto']:
        fx, fy, frx, fry = g['rosto']
        for y in range(H):
            for x in range(W):
                if y >= 9 and ((x + .5 - fx) / frx) ** 2 + ((y + .5 - fy) / fry) ** 2 <= 1: cap[y, x] = False
    # o rabo fica atrás da cabeça e do corpo: só onde não há corpo nem touca
    if v != 'back':
        rabo &= ~cap; rabo &= (a[..., 3] == 0) | (np.arange(H)[:, None] < 6)
    m = cap | rabo
    borda = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1))
    for y, x in zip(*np.nonzero(borda)):
        if rg.random() < (0.3 if rabo[y, x] else 0.15) and y < 30: m[y, x] = False
    for y, x in zip(*np.nonzero(m)):
        if cap[y, x]:
            u, w = (x + .5 - cx) / rx, (y + .5 - cy) / ry
            luz = 0.20 - 0.18 * u - 0.22 * w
            k = luz + (0.12 if (x * 2 + y) % 5 == 0 else -0.05 if (x + y) % 4 == 0 else 0) + rg.uniform(-0.05, 0.05)       # puxado: fios na direção do rabo
        else:
            bx, by, br = min(g['rabo'], key=lambda t: (x - t[0]) ** 2 + (y - t[1]) ** 2)
            u, w = (x + .5 - bx) / br, (y + .5 - by) / br
            q = ((x + (y // 3) % 2 * 2) % 4, y % 3)
            anel = 0.2 if q in ((1, 0), (2, 0)) else -0.14 if q in ((3, 2), (2, 2)) else 0
            k = 0.26 - 0.22 * u - 0.22 * w + anel + rg.uniform(-0.06, 0.06)
        a[y, x] = (*rampa_por_valor(max(0, min(1, k)), CACHO), 255)
    e = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1))
    for y, x in zip(*np.nonzero(e)): a[y, x, :3] = CACHO[0]
    if not g['elast']: return m
    ex, ey = g['elast']                                                                  # xuxa amarela na base do rabo
    for dx in range(-2, 3):
        for dy in range(-1, 2):
            if abs(dx) + abs(dy) <= 2: px(a, ex + dx, ey + dy, (246, 206, 74) if dy < 1 else (204, 156, 40))
    return m

def bia(v):
    a = np.asarray(bia1(v)).copy(); H, W = a.shape[:2]; rg = random.Random(7 + len(v))
    # tira o cabelo antigo (os dois puffs) fora do rosto
    g = GEOM[v]
    for y in range(0, 26):
        for x in range(W):
            if a[y, x, 3] == 0: continue
            h, s, val = hsv(a[y, x])
            fora = True
            if g['rosto']:
                fx, fy, frx, fry = g['rosto']; fora = ((x + .5 - fx) / frx) ** 2 + ((y + .5 - fy) / fry) ** 2 > 1
            if fora and val < 0.48 and (h < 0.05 or h > 0.93) and y < 22: a[y, x, 3] = 0
    # pele ainda mais clara
    for y in range(H):
        for x in range(W):
            if a[y, x, 3] == 0: continue
            h, s, val = hsv(a[y, x])
            if 0.03 <= h < 0.1 and s > 0.4 and val > 0.3: a[y, x, :3] = rgb(h + 0.006, s * 0.86, min(1, val * 1.1))
    # cabelo atrás do corpo nas costas e mechas por cima dos ombros
    cabelo_cacheado(a, v, rg)
    # bolsinha atravessada: alça do ombro ao quadril e a bolsa
    alca = {'front': ((7, 29), (24, 55)), '34': ((6, 29), (22, 55)), 'side': ((14, 29), (15, 55)), 'back': ((26, 29), (9, 55))}[v]
    (x0, y0), (x1, y1) = alca; n = y1 - y0
    for i in range(n + 1):
        t = i / n; x = x0 + (x1 - x0) * t; y = y0 + i
        if a[y, int(round(x)), 3]: px(a, x, y, (168, 96, 40)); px(a, x + 1, y, (120, 64, 30))
    if v in ('front', '34', 'side'):
        bx, by = (x1 - 3, y1 - 2)
        for yy in range(by, by + 8):
            for xx in range(bx, bx + 8):
                k = (196, 120, 52) if yy < by + 3 else (170, 98, 40)
                if xx == bx + 7 or yy == by + 7: k = (110, 58, 26)
                px(a, xx, yy, k)
        px(a, bx + 3, by + 3, (240, 210, 120)); px(a, bx + 4, by + 3, (240, 210, 120))
    # 6 px mais alta: estica as pernas
    return esticar(a, BIA_LINHAS)

BIA_LINHAS = [80, 83, 86, 89, 92, 95]

# ------------------------------------------------------------------ Bela
VINHO = [(34, 12, 20), (58, 20, 32), (86, 30, 44), (118, 44, 58), (150, 66, 78)]
BELA_TOPO = 7
BELA_LINHAS = [100, 104, 108, 112, 115]

def bela(v):
    b = np.asarray(bela1(v)).copy(); H0, W = b.shape[:2]
    a = np.zeros((H0 + BELA_TOPO, W, 4), np.uint8); a[BELA_TOPO:] = b; T = BELA_TOPO
    # cabelo branco pintado de vinho escuro, puxado (mesma forma, mais rente: corta 2 px da volta de cima)
    for y in range(T, T + 24):
        for x in range(W):
            if a[y, x, 3] == 0: continue
            h, s, val = hsv(a[y, x])
            if s < 0.22 and val > 0.5:
                a[y, x, :3] = rampa_por_valor(min(1, (val - 0.5) * 2.0), VINHO)
    # coque no alto, com a flor vermelha
    cxs = {'front': 22.5, '34': 21.0, 'side': 9.0, 'back': 22.5}[v]
    cy = T + 2
    for y in range(cy - 6, cy + 6):
        for x in range(int(cxs - 8), int(cxs + 8)):
            d = ((x + .5 - cxs) / 6.5) ** 2 + ((y + .5 - cy) / 5) ** 2
            if d <= 1:
                luz = 0.8 - (x - cxs) * 0.07 - (y - cy) * 0.09
                col = rampa_por_valor(max(0, min(1, luz)), VINHO)
                if (x + 2 * y) % 5 == 0 and d < 0.7: col = VINHO[2]
                if d > 0.8: col = VINHO[0]
                a[y, x] = (*col, 255)
    if v != 'back':
        fx = int(cxs + (5 if v != 'side' else -5)); fy = cy + 2
        for (dx, dy) in ((0, -2), (-2, 0), (2, 0), (0, 2), (-1, -1), (1, 1), (1, -1), (-1, 1)): px(a, fx + dx, fy + dy, (214, 48, 52))
        px(a, fx, fy, (250, 214, 90))
    # argolas douradas
    orelhas = {'front': [(12, 19), (33, 19)], '34': [(14, 19)], 'side': [(13, 20)], 'back': []}[v]
    for (ex, ey) in orelhas:
        for k in range(0, 360, 30):
            px(a, ex + 1.6 * math.cos(math.radians(k)), T + ey + 3 + 2.2 * math.sin(math.radians(k)), (232, 186, 70) if k < 180 else (190, 140, 40))
    # referência: a Áurea original, para saber onde era vestido, avental e óculos
    o = np.asarray(Image.open(f'limpo/aurea_{v}.png').convert('RGBA'))
    vestido = lambda y, x: o[y, x, 3] and (lambda c: 0.52 < c[0] < 0.70 and c[1] > 0.28)(hsv(o[y, x]))
    avental = lambda y, x: y > 40 and o[y, x, 3] and (lambda c: 0.05 < c[0] < 0.2 and c[1] < 0.32 and c[2] > 0.55)(hsv(o[y, x]))
    box = {'front': (13, 32, 34, 45), '34': (15, 36, 34, 45), 'side': (21, 32, 33, 45), 'back': None}[v]
    if box:
        x0, x1, y0, y1 = box
        lisa = rgb(0.95, 0.45, 0.62)
        for y in range(y0, y1):
            for x in range(x0, x1):
                if not o[y, x, 3]: continue
                c = hsv(o[y, x])
                vest_claro = 0.52 < c[0] < 0.70 and c[1] > 0.3 and c[2] > 0.42
                if not vest_claro:
                    a[y + T, x, :3] = lisa if (x + y) % 7 else rgb(0.95, 0.45, 0.56)
    # o avental some: vira a frente do vestido, rosa liso com as dobras do pano
    for y in range(o.shape[0]):
        for x in range(W):
            if avental(y, x):
                val = hsv(o[y, x])[2]; a[y + T, x, :3] = rgb(0.95, 0.40, min(1, val * 0.78))
    # colar de contas vermelhas
    if v in ('front', '34'):
        c0 = {'front': (22.5, 29), '34': (24, 29)}[v]
        for i in range(-7, 8):
            x = c0[0] + i * 1.1; y = T + c0[1] + 0.09 * i * i
            px(a, x, y, (200, 40, 44) if i % 2 else (250, 230, 220))
    return esticar(a, [r + T for r in BELA_LINHAS])

# ------------------------------------------------------------------ Zefa e Zé: acessórios
def zefa(v):
    a = np.asarray(zefa1(v)).copy(); T = 6
    box = {'front': (14, 31, 35, 44), '34': (16, 35, 35, 44), 'side': (22, 31, 34, 44), 'back': None}[v]
    if box:
        x0, x1, y0, y1 = box
        for y in range(T + y0, T + y1):
            for x in range(x0, x1):
                if a[y, x, 3] == 0: continue
                h, s, val = hsv(a[y, x])
                if not (0.4 < h < 0.55 and s > 0.25): a[y, x] = a[y - 7, x]
    if v in ('front', '34'):                                                            # guias: três fios de contas
        c0 = {'front': 22.5, '34': 24}[v]
        for j, cores in enumerate((((250, 250, 244), (60, 110, 200)), ((246, 206, 74), (246, 206, 74)), ((200, 40, 44), (250, 250, 244)))):
            for i in range(-8 + j, 9 - j):
                x = c0 + i * 1.05; y = T + 30 + j * 2.6 + 0.10 * i * i
                px(a, x, y, cores[i % 2])
    if v == 'side':
        for j, col in enumerate(((60, 110, 200), (246, 206, 74), (200, 40, 44))):
            for i in range(6): px(a, 24 + i * 0.6, T + 31 + j * 2.5 + i, col)
    return a

def ze(v):
    a = np.asarray(ze1(v)).copy()
    BR = [(206, 206, 200), (230, 230, 224), (248, 248, 242)]
    bigode = {'front': [(23, 31, 17)], '34': [(27, 33, 17)], 'side': [(27, 30, 17)], 'back': []}[v]
    for (x0, x1, y) in bigode:
        for x in range(x0, x1):
            u = (x - x0) / max(1, x1 - x0 - 1)
            px(a, x, y, BR[2] if u < 0.4 else BR[1])
            if 0.1 < u < 0.9: px(a, x, y + 1, BR[0])
            if u < 0.1 or u > 0.9: px(a, x, y + 1, BR[0]); px(a, x, y + 2, (150, 146, 140))
    return a


# ------------------------------------------------------------------ Júnior e Tonho
def junior(v):
    """Júnior (menino da rua), do corpo da Lia: cabelo crespo baixinho, camiseta vermelha com número, bermuda azul-marinho,
    pele mais escura e a bola de futebol debaixo do braço"""
    a = np.asarray(Image.open(f'limpo/lia_{v}.png').convert('RGBA')).copy(); H, W = a.shape[:2]; rg = random.Random(31 + len(v))
    g = GEOM[v]
    for y in range(0, 26):                                                               # tira os puffs
        for x in range(W):
            if a[y, x, 3] == 0: continue
            h, s, val = hsv(a[y, x]); fora = True
            if g['rosto']:
                fx, fy, frx, fry = g['rosto']; fora = ((x + .5 - fx) / frx) ** 2 + ((y + .5 - fy) / fry) ** 2 > 1
            if fora and val < 0.48 and (h < 0.05 or h > 0.93) and y < 22: a[y, x, 3] = 0
    MAR = [(18, 22, 44), (28, 34, 66), (40, 50, 92), (58, 72, 122), (86, 102, 156)]
    short = None
    from derivar import flood
    short = flood(a, 68, lambda c: (c[0] < 0.045 or c[0] > 0.95) and c[1] > 0.35); short[75:] = False
    cols = np.nonzero(short[69:73].any(0))[0]
    if len(cols): short[:, :cols.min() - 1] = False; short[:, cols.max() + 2:] = False
    for y in range(H):
        for x in range(W):
            if a[y, x, 3] == 0: continue
            h, s, val = hsv(a[y, x])
            if 0.42 < h < 0.6 and s > 0.3 and y < 64: a[y, x, :3] = rgb(0.995, min(1, s * 1.35), min(1, val * 1.05)); continue
            if short[y, x]: a[y, x, :3] = rampa_por_valor(min(1, val * 1.05), MAR); continue
            if 0.42 < h < 0.6 and y > 90: a[y, x, :3] = rgb(0.0, 0.0, val * 0.35 + 0.2); continue     # chinelo preto
            if 0.03 <= h < 0.1 and s > 0.4: a[y, x, :3] = rgb(h - 0.005, min(1, s * 1.05), val * 0.86)
    # cabelo crespo baixo, rente à cabeça
    cx, cy = g['c'][0], 11.5; rx, ry = {'front': (9.6, 10), '34': (9.4, 10), 'side': (9.0, 10), 'back': (10.0, 11)}[v]
    if v == '34': cx = 15.5
    if v == 'side': cx = 13.5
    for y in range(0, 24):
        for x in range(W):
            if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 > 1: continue
            if g['rosto']:
                fx, fy, frx, fry = g['rosto']
                if y >= 8 and ((x + .5 - fx) / frx) ** 2 + ((y + .5 - fy) / fry) ** 2 <= 1: continue
            if v != 'back' and y > 15 and not a[y, x, 3]: continue
            u, w = (x + .5 - cx) / rx, (y + .5 - cy) / ry
            k = 0.20 - 0.2 * u - 0.25 * w + (0.12 if (x * 3 + y * 2) % 5 == 0 else 0) + rg.uniform(-0.04, 0.04)
            a[y, x] = (*rampa_por_valor(max(0, min(1, k)), CACHO[:4]), 255)
    m = np.zeros((H, W), bool); m[:24] = a[:24, :, 3] > 0
    # número 10 nas costas / escudo no peito
    if v == 'back':
        for (dx, dy) in ((0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (2, 0), (4, 0), (2, 4), (4, 4), (2, 1), (2, 2), (2, 3), (4, 1), (4, 2), (4, 3)):
            if dx == 2 and dy in (1, 2, 3): continue
            px(a, 13 + dx + (1 if dx else 0), 38 + dy, (250, 246, 236))
    elif v in ('front', '34'):
        x0 = 20 if v == 'front' else 21
        for (dx, dy) in ((0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (1, 2)): px(a, x0 + dx, 35 + dy, (250, 246, 236))
    # bola de futebol debaixo do braço
    bx, by = {'front': (29, 58), '34': (27, 58), 'side': (19, 58), 'back': (4, 58)}[v]
    for y in range(-5, 6):
        for x in range(-5, 6):
            if x * x + y * y <= 26:
                d = x * x + y * y
                c = (244, 242, 236) if (x + y) < 3 else (212, 210, 204)
                if d > 20: c = (150, 148, 144)
                if (abs(x) <= 1 and abs(y) <= 1) or (abs(x - 3) <= 1 and abs(y + 3) <= 0) or (abs(x + 3) <= 0 and abs(y - 3) <= 1): c = (34, 32, 36)
                px(a, bx + x, by + y, c)
    return a

def tonho(v):
    """Tonho, do corpo de Seu Raimundo: boné vermelho, camisa listrada de azul e branco, calça jeans e a caixa de isopor
    de vendedor pendurada na alça"""
    LIST = lambda y, x, val: rampa_por_valor(min(1, val), [(40, 64, 110), (60, 92, 150), (84, 120, 180), (110, 146, 200), (140, 172, 214)]) if (y // 3) % 2 == 0 else rampa_por_valor(min(1, val), [(160, 160, 160), (200, 200, 196), (226, 226, 220), (240, 240, 236), (252, 252, 248)])
    BONE = lambda y, x, val: rampa_por_valor(min(1, val * 1.8), [(90, 20, 22), (140, 32, 32), (190, 48, 44), (220, 80, 70), (240, 130, 120)])
    JEANS = [(22, 30, 56), (34, 48, 86), (52, 72, 122), (78, 102, 156), (120, 142, 190)]
    a = np.asarray(ze1(v, aba=False, camisa_cor=LIST, boina_cor=BONE, calca_rampa=JEANS)).copy(); H, W = a.shape[:2]
    # mais novo: cabelo, sobrancelha e barba brancos viram pretos (barba curta de rapaz)
    PRETO = [(14, 10, 12), (26, 18, 18), (40, 28, 26), (58, 40, 34), (78, 56, 46)]
    ys_ = np.nonzero(a[..., 3].any(1))[0]; top = ys_.min()
    lim = top + (21 if v in ('front', '34') else 20)
    for y in range(top, lim):
        for x in range(W):
            if a[y, x, 3] == 0: continue
            h, s, val = hsv(a[y, x])
            if s < 0.22 and val > 0.38: a[y, x, :3] = rampa_por_valor(min(1, (val - 0.38) * 1.4), PRETO)
    # caixa de isopor branca com tampa azul, pendurada na alça que atravessa o peito
    alca = {'front': ((34, 26), (12, 58)), '34': ((32, 26), (12, 58)), 'side': ((18, 26), (14, 56)), 'back': ((14, 26), (34, 58))}[v]
    (x0, y0), (x1, y1) = alca
    for i in range(y1 - y0 + 1):
        x = x0 + (x1 - x0) * i / (y1 - y0); y = y0 + i
        if a[y, int(round(x)), 3]: px(a, x, y, (48, 40, 36)); px(a, x + 1, y, (80, 66, 56))
    cx, cy = x1, y1
    bw, bh = (16, 13) if v != 'side' else (12, 13)
    bx = cx - bw // 2 - (6 if v in ('front', '34') else -6 if v == 'back' else 0)
    for yy in range(cy, cy + bh):
        for xx in range(bx, bx + bw):
            u = (xx - bx) / bw
            c = (244, 244, 240) if u < 0.4 else (222, 224, 222) if u < 0.8 else (190, 194, 196)
            if (xx * 7 + yy * 3) % 11 == 0: c = tuple(cc - 14 for cc in c)                     # isopor granulado
            if yy < cy + 3: c = (70, 118, 196) if u < 0.6 else (48, 90, 160)
            if yy == cy + 3: c = (40, 70, 130)
            px(a, xx, yy, c)
    for xx in range(bx, bx + bw): px(a, xx, cy + bh, (60, 50, 50), 120)
    return a


# ------------------------------------------------------------------ Cícera e Davi
OURO = [(96, 60, 18), (150, 98, 28), (204, 146, 40), (236, 184, 70), (250, 214, 128)]
CORAL = [(110, 30, 30), (160, 48, 44), (200, 72, 60), (226, 104, 84), (242, 146, 122)]
MOST = [(92, 62, 22), (140, 96, 34), (186, 132, 46), (214, 164, 68), (236, 198, 116)]

def cicera(v):
    """Cícera, do corpo da Vó Áurea: lenço dourado amarrado na nuca (pontas caindo atrás), vestido mostarda de saia
    comprida até o tornozelo, avental xadrez marrom, sem o óculos na corrente"""
    o = np.asarray(Image.open(f'limpo/aurea_{v}.png').convert('RGBA')); a = o.copy(); H, W = a.shape[:2]
    top = int(np.nonzero(a[..., 3].any(1))[0].min())
    for y in range(H):
        for x in range(W):
            if a[y, x, 3] == 0: continue
            h, s, val = hsv(a[y, x])
            if y < top + 22 and s < 0.22 and val > 0.5:                                        # cabelo vira lenço
                c = rampa_por_valor(min(1, (val - 0.5) * 2.2), CORAL)
                if (x * 3 + y * 5) % 9 == 0: c = (246, 236, 220)                                   # bolinhas brancas do pano
                a[y, x, :3] = c
            elif 0.52 < h < 0.70 and s > 0.28: a[y, x, :3] = rampa_por_valor(min(1, val * 1.35), MOST)
            elif 0.05 < h < 0.2 and s < 0.32 and val > 0.55 and y > 40:                         # avental xadrez
                q = ((x // 2) + (y // 2)) % 2; r = ((x // 2) % 2) and ((y // 2) % 2)
                a[y, x, :3] = (150, 96, 60) if r else (226, 208, 180) if not q else (196, 160, 120)
                if val < 0.72: a[y, x, :3] = tuple(int(c * 0.85) for c in a[y, x, :3])
            elif (0.0 <= h < 0.12 or h > 0.96) and 0.22 < s < 0.85 and val < 0.85 and y > top + 6:
                a[y, x, :3] = rgb(h, min(1, s * 1.04), val * 0.88)
    # sem óculos
    box = {'front': (13, 32, 34, 45), '34': (15, 36, 34, 45), 'side': (21, 32, 33, 45), 'back': None}[v]
    if box:
        x0, x1, y0, y1 = box
        for y in range(y0, y1):
            for x in range(x0, x1):
                if not o[y, x, 3]: continue
                c = hsv(o[y, x])
                if not (0.52 < c[0] < 0.70 and c[1] > 0.3 and c[2] > 0.42) and not (0.05 < c[0] < 0.2 and c[1] < 0.32 and c[2] > 0.55):
                    a[y, x, :3] = MOST[3] if (x + y) % 6 else MOST[2]
    # nó do lenço na nuca e as duas pontas
    if v in ('side', '34', 'back'):
        nx = {'side': 5, '34': 7, 'back': 22}[v]; ny = top + 15
        for (dx, dy, r) in ((0, 0, 2.6),):
            for yy in range(-3, 4):
                for xx in range(-3, 4):
                    if xx * xx + yy * yy <= r * r: px(a, nx + dx + xx, ny + dy + yy, CORAL[3] if xx + yy < 0 else CORAL[2])
        for k, d_ in ((0, -1), (1, 1)):
            for i in range(10):
                x = nx + d_ * (1 + i // 4) if v == 'back' else nx - 1 - i // 5 + k * 2
                for w in range(3): px(a, x + w - 1, ny + 3 + i, CORAL[2] if w < 2 else CORAL[1])
    # saia comprida até o meio da canela, inteira, abrindo um pouco na barra
    hem = 96; fim = 105
    xs = np.nonzero(a[hem - 3, :, 3])[0]
    if len(xs):
        x0, x1 = xs.min(), xs.max()
        for y in range(hem - 3, fim):
            ab = max(0, (y - hem) // 3)
            for x in range(x0 - ab, x1 + 1 + ab):
                u = (x - (x0 - ab)) / max(1, (x1 - x0 + 2 * ab))
                t = 0.78 - 0.5 * u
                if (x - x0) % 7 == 3 and y > hem: t -= 0.22                                       # pregas
                if y == fim - 1: t = 0.12
                a[y, x] = (*rampa_por_valor(max(0, t), MOST), 255)
    return a

def davi(v):
    """Davi, do corpo de Seu Raimundo, bem mais novo: cabelo preto crespo no lugar da boina, rosto sem barba,
    óculos de armação preta, camisa verde-oliva, calça azul-marinho e mochila"""
    OLIVA = lambda y, x, val: rampa_por_valor(min(1, val), [(40, 50, 28), (60, 76, 42), (84, 104, 60), (112, 136, 84), (150, 176, 120)])
    CAB = lambda y, x, val: rampa_por_valor(min(1, val * 1.2 + (0.12 if (x * 2 + y) % 4 == 0 else 0)), [(12, 8, 10), (22, 16, 16), (34, 24, 22), (50, 36, 32), (70, 52, 44)])
    MAR = [(16, 24, 46), (26, 38, 72), (40, 58, 104), (60, 84, 140), (96, 120, 172)]
    a = np.asarray(ze1(v, aba=False, camisa_cor=OLIVA, boina_cor=CAB, calca_rampa=MAR)).copy(); H, W = a.shape[:2]
    top = int(np.nonzero(a[..., 3].any(1))[0].min())
    PELE = [(54, 30, 22), (84, 50, 34), (116, 72, 48), (146, 96, 66), (172, 120, 86)]
    lim = top + (21 if v in ('front', '34') else 20)
    for y in range(top, lim):
        for x in range(W):
            if a[y, x, 3] == 0: continue
            h, s, val = hsv(a[y, x])
            if s < 0.22 and val > 0.38:
                a[y, x, :3] = rampa_por_valor(min(1, (val - 0.38) * 1.2), [(12, 8, 10), (26, 18, 18), (40, 28, 26), (56, 40, 34)]) if y < top + 13 else rampa_por_valor(min(1, val * 0.75), PELE)
    # manchas verdes soltas nos braços e no queixo voltam a ser pele
    from scipy import ndimage
    verde = np.zeros((H, W), bool)
    for y in range(H):
        for x in range(W):
            if a[y, x, 3]:
                h, s, val = hsv(a[y, x]); verde[y, x] = 0.18 < h < 0.42 and s > 0.15
    lab, n = ndimage.label(verde)
    if n:
        tam = ndimage.sum(verde, lab, range(1, n + 1)); maior = 1 + int(np.argmax(tam))
        for y, x in zip(*np.nonzero(verde & (lab != maior))):
            val = hsv(a[y, x])[2]; a[y, x, :3] = rampa_por_valor(min(1, val * 0.9), PELE)
    # óculos de armação preta
    olhos = {'front': [(20, 12), (27, 12)], '34': [(24, 12), (31, 12)], 'side': [(29, 12)], 'back': []}[v]
    for (ex, ey) in olhos:
        y = top + ey
        for x in range(ex, ex + 5): px(a, x, y, (20, 16, 18)); px(a, x, y + 3, (20, 16, 18))
        for yy in range(y, y + 4): px(a, ex, yy, (20, 16, 18)); px(a, ex + 4, yy, (20, 16, 18))
        px(a, ex + 1, y + 1, (190, 210, 220))
    if len(olhos) == 2: px(a, olhos[0][0] + 5, top + olhos[0][1] + 1, (20, 16, 18)); px(a, olhos[0][0] + 6, top + olhos[0][1] + 1, (20, 16, 18))
    if v == 'side':
        for x in range(20, 29): px(a, x, top + 13, (20, 16, 18))                                  # haste
    # mochila: alças na frente, a bolsa nas costas e o volume de lado
    MOC = [(24, 30, 40), (40, 50, 66), (58, 72, 94), (84, 100, 126)]
    if v in ('front', '34'):
        for sx in ({'front': (13, 31), '34': (12, 28)}[v]):
            for y in range(top + 24, top + 46):
                if a[y, sx, 3]: px(a, sx, y, MOC[1]); px(a, sx + 1, y, MOC[0])
    if v == 'back':
        x0, x1, y0, y1 = 13, 34, top + 25, top + 50
        for y in range(y0, y1):
            for x in range(x0, x1):
                u = (x - x0) / (x1 - x0)
                c = MOC[3] if u < 0.2 else MOC[2] if u < 0.75 else MOC[1]
                if y in (y0, y1 - 1) or x in (x0, x1 - 1): c = MOC[0]
                if y0 + 12 <= y <= y0 + 20 and x0 + 4 <= x <= x1 - 5: c = MOC[1] if y in (y0 + 12, y0 + 20) else (c[0] - 12, c[1] - 6, c[2] - 6)
                px(a, x, y, c)
        for x in range(x0 + 8, x0 + 13): px(a, x, y0 + 15, (220, 210, 190))
    if v == 'side':
        for y in range(top + 25, top + 48):
            for x in range(3, 11):
                if a[y, x, 3] == 0 or x < 9:
                    px(a, x, y, MOC[2] if x > 5 else MOC[1])
            px(a, 3, y, MOC[0])
    return a

MARCAS = {
    'cicera': dict(gancho=76, joelho=98, barra=109, peito=48, saia=True),
    'davi': dict(gancho=75, joelho=99, barra=75, peito=46),
    'junior': dict(gancho=66, joelho=82, barra=72, peito=40),
    'tonho': dict(gancho=75, joelho=99, barra=75, peito=46),
    'bia': dict(gancho=66, joelho=mapa_y(82, BIA_LINHAS), barra=72, peito=40),
    'bela': dict(gancho=76 + BELA_TOPO, joelho=mapa_y(98 + BELA_TOPO, [r + BELA_TOPO for r in BELA_LINHAS]), barra=mapa_y(96 + BELA_TOPO, [r + BELA_TOPO for r in BELA_LINHAS]), peito=48 + BELA_TOPO, saia=True),
}

if __name__ == '__main__':
    for v in VIEWS:
        bia(v); Image.fromarray(bia(v), 'RGBA').save(f'limpo/bia_{v}.png')
        Image.fromarray(bela(v), 'RGBA').save(f'limpo/bela_{v}.png')
        Image.fromarray(zefa(v), 'RGBA').save(f'limpo/zefa_{v}.png')
        Image.fromarray(ze(v), 'RGBA').save(f'limpo/ze_{v}.png')
        Image.fromarray(junior(v), 'RGBA').save(f'limpo/junior_{v}.png');
        Image.fromarray(cicera(v), 'RGBA').save(f'limpo/cicera_{v}.png')
    print(MARCAS)
    for w in ('bia', 'bela', 'zefa', 'ze', 'junior', 'cicera'):
        ims = [Image.open(f'limpo/{w}_{v}.png') for v in VIEWS]
        Wt = sum(i.width + 12 for i in ims); Ht = max(i.height for i in ims) + 8
        o = Image.new('RGBA', (Wt, Ht), (120, 110, 100, 255)); x = 6
        for i in ims: o.alpha_composite(i, (x, Ht - 4 - i.height)); x += i.width + 12
        o.resize((Wt * 4, Ht * 4), Image.NEAREST).save(f'/tmp/{w}_4vistas.png')
