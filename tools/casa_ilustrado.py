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

def piso(c, rng):
    E.cimento_queimado(c, (K.X0, K.YB, K.X1, K.YF), rng, E.VERMELHAO, gasto_x=240, refl=(238, 276), sh=(K.SH2, K.SH3))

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
