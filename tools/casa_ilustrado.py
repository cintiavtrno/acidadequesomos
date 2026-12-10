"""Casa de Seu Raimundo na linguagem ilustrada: sol pela porta-janela (folha direita aberta, guarda-corpo
desenhando listras no assoalho), sombra projetada dos móveis, ambiente frio, lâmpada quente e tapete oval
de retalhos no lugar do tapete de losangos. Grava só assets/casa_interior_base.png (objetos e cena não mudam).
Rodar de tools/: python3 casa_ilustrado.py"""
import json, math, random
from PIL import Image
import casa as K
import estilo as E
from pxl import mix

KX, KY = 0.15, 0.78
WX, WW, WT = 224, 64, 46
WB = K.YB - 6; LW = WW // 2

RETALHOS = [(176, 66, 58), (226, 182, 78), (72, 110, 150), (222, 212, 192), (98, 132, 92), (198, 112, 138), (124, 84, 62), (232, 140, 70)]
def tapete_retalhos(c, rx0, ry0, rw, rh, seed=5):
    """Tapete oval de retalhos trançados: anéis concêntricos de tira de pano, cada tira com a torção marcada."""
    rng = random.Random(seed)
    cx, cy = rx0 + rw / 2.0, ry0 + rh / 2.0 + 1
    rx, ry = rw * 0.42, rh * 0.45
    nring = 14
    ring_col = [mix(rng.choice(RETALHOS), (150, 120, 100), 0.30) for _ in range(nring)]
    ring_col[-1] = (110, 74, 58)                                     # barra externa mais escura (onde pisa)
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            r = math.hypot((x + .5 - cx) / rx, (y + .5 - cy) / ry)
            if r > 1: continue
            k = min(nring - 1, int(r * nring)); col = ring_col[k]
            ang = math.atan2((y - cy) / ry, (x - cx) / rx)
            twist = int((ang * 18 + k * 1.7) % 2)                     # torção da tira: um pixel claro, um escuro
            col = mix(col, (255, 240, 210), 0.12) if twist else mix(col, (30, 18, 36), 0.14)
            if r * nring - k < 0.18: col = mix(col, (30, 18, 36), 0.30)   # costura entre anéis
            c.pset(x, y, col)
    # sombra de contato na borda de baixo (o tapete tem espessura)
    for x in range(int(cx - rx), int(cx + rx) + 1):
        u = (x + .5 - cx) / rx
        if abs(u) < 1:
            y = int(cy + ry * math.sqrt(1 - u * u)) + 1
            r_, g_, b_, a_ = c.get(x, y); c.pset(x, y, tuple(round(v * f) for v, f in zip((r_, g_, b_), (0.70, 0.72, 0.86))))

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
def piso(c, rng):
    """Vermelhão (cimento pigmentado queimado e encerado): massa única, sem junta. Manchas largas da queima,
    marcas de desempenadeira, cera acumulada junto às paredes, gasto no caminho da porta, reflexo da porta-janela."""
    import numpy as np, math
    X0, X1, YB, YF = K.X0, K.X1, K.YB, K.YF; w, h = X1 - X0, YF - YB
    n = 0.55 * _ruido(w, h, 34, 1) + 0.30 * _ruido(w, h, 13, 2) + 0.15 * _ruido(w, h, 5, 3)      # queima irregular
    yy, xx = np.mgrid[0:h, 0:w]
    borda = np.minimum(np.minimum(xx, w - 1 - xx), yy) 
    n -= np.clip(1 - borda / 10.0, 0, 1) * 0.22                                                   # cera escura nos cantos
    dx = (xx + X0 - 240) / 30.0; dy = (yy - h) / 70.0
    gasto = np.clip(1 - (dx * dx + dy * dy), 0, 1)                                                # caminho porta -> mesa/fogão
    refl = ((xx + X0 >= 238) & (xx + X0 < 276) & (yy < 40)) * np.clip(1 - yy / 40.0, 0, 1)       # reflexo da porta-janela no encerado
    for y in range(h):
        for x in range(w):
            v = n[y, x] + 0.10 * refl[y, x]
            d = ((x * 5 + y * 3) % 7) / 7.0 - 0.5                                                 # pontilhado na fronteira dos tons
            k = int(np.clip((v - 0.12) / 0.20 + d * 0.45, 0, 3)) + 1
            col = VERMELHAO[k]
            if gasto[y, x] > 0 and ((x + y) % 2 == 0 or gasto[y, x] > 0.55):
                col = mix(col, (168, 120, 104), 0.22 * gasto[y, x] + 0.08)                         # cera gasta: o cimento aparece
            c.pset(X0 + x, YB + y, col)
    for _ in range(7):                                                                             # marcas de desempenadeira (arcos)
        cx, cy, r = rng.randint(X0 + 20, X1 - 20), rng.randint(YB + 10, YF - 6), rng.randint(8, 16)
        a0 = rng.uniform(0, math.pi)
        for t in range(14):
            a = a0 + t * 0.09; x, y = int(cx + math.cos(a) * r), int(cy + math.sin(a) * r * 0.5)
            if X0 < x < X1 and YB < y < YF:
                r_, g_, b_, _ = c.get(x, y); c.pset(x, y, mix((r_, g_, b_), VERMELHAO[5], 0.18))
    for _ in range(3):                                                                             # trincas de cabelo
        x, y = rng.randint(X0 + 30, X1 - 60), rng.randint(YB + 20, YF - 20)
        for i in range(rng.randint(10, 22)):
            x += rng.choice((1, 1, 2)); y += rng.choice((-1, 0, 0, 1))
            if X0 < x < X1 and YB < y < YF: c.pset(x, y, VERMELHAO[0])
    c.shade(X0, YB, X1 - X0, 2, K.SH3); c.shade(X0, YB + 2, X1 - X0, 3, K.SH2)

def abertura(wxx, wyy):
    """A luz passa entre a folha fechada (esquerda) e a folha aberta (direita), menos onde está o guarda-corpo."""
    if not (WX + LW + 1 <= wxx < WX + WW - 10 and WT + 2 <= wyy < WB): return False
    if wyy >= WB - 22:
        if (wxx - (WX + LW + 1)) % 4 == 0: return False               # barras de ferro
        if wyy in (WB - 22, WB - 21, WB - 8): return False             # corrimão e travessa
    return True

def sol(box):
    X0, Y0, X1, Y1 = box; m = set()
    for wyy in range(WT, WB):
        h = K.YB - wyy
        for wxx in range(WX, WX + WW):
            if not abertura(wxx, wyy): continue
            fx, fy = wxx + KX * h, K.YB + KY * h
            for ox in (0, 1): m.add((int(fx) + ox, int(fy)))
    return {(x, y) for (x, y) in m if X0 <= x < X1 and Y0 <= y < Y1}

def instancias():
    sheet = Image.open('../assets/objects/casa_objetos.png').convert('RGBA')
    cat = {a['sprite']: a for a in json.load(open('../assets/objects/catalog_casa.json'))['assets']}
    out = []
    for i in json.load(open('../assets/objects/scene_casa.json'))['instancias']:
        if i['layer'] != 'floor': continue
        x, y, w, h = cat[i['sprite']]['rect']
        out.append(dict(im=sheet.crop((x, y, x + w, y + h)), x=i['sx'], y=i['sy'], base=int(i['base'])))
    return out

def main():
    K.draw_rug = tapete_retalhos; K.PISO = piso
    rng = random.Random(3)
    base = K.build_base(); K.frame_room(base); im = base.im
    E.ambient(im, (K.X0 - 12, K.CAP, K.X1 + 12, K.YF + 12), E.AMB_INT, skip=K.VOID)
    sun = sol((K.X0, K.YB + 2, K.X1, K.YF))
    sh = E.cast(instancias(), KX, KY, sun)
    E.sun_patch(im, sun, sh)
    px = im.load()
    for _ in range(18):                                                                  # poeira no ar, abaixo do batente
        fx, fy = rng.choice(sorted(sun)); s = rng.randint(4, max(5, int((fy - K.YB) / KY) - 1))
        x, y = int(fx - KX * s), int(fy - (KY + 1) * s)
        if WB - 40 < y < K.YF: E.toward(px, x, y, (255, 244, 210), 0.5)
    im.save('../assets/casa_interior_base.png')

if __name__ == '__main__':
    main()
