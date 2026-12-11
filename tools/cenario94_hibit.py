"""O que muda no cenário em 1994, redesenhado em alta (3x): as mesmas intervenções de game/cenario94.js, nos mesmos
lugares, com o detalhe da escala nova. Rua: janela do sobrado tapada com tábuas, rachadura, aviso de vistoria com fita
zebrada, X de spray, plaquinha BREAD/PÃO, faixa AQUI MORA GENTE, casa verde tapada com andaime, tela e placa da obra.
Padaria: plaqueta BREAD/PÃO e aviso de ALUGUEL NOVO na vidraça. Casa: aviso na parede, caixas amarradas em cima do
guarda-roupa e a mala sobre a cama. Também a gaiola do canário na sacada do sobrado, que vale para todos os anos.
Saída em ../assets/hires/c94_rua.png, c94_padaria.png, c94_casa.png, c94_mala.png e gaiola_rua.png."""
import math, random
import numpy as np
from PIL import Image
from pxl import mix, ramp
from hibit import novo, rampa7, px, rect, hl, vl, caixa, veio, elipse
from rua_hibit import letras, miuda, ganho_da_luz

Z = 3
OUT = '../assets/hires/'
MAD = [rampa7([mix(c, (40, 26, 16), .45), mix(c, (40, 26, 16), .25), c, mix(c, (255, 230, 190), .18), mix(c, (255, 230, 190), .32)]) for c in ((138, 106, 67), (124, 94, 58), (149, 116, 73))]
PAPEL = (241, 235, 219); TINTA = (168, 50, 42); DK = (40, 24, 10)
FE = rampa7([(92, 98, 108), (120, 126, 136), (141, 147, 156), (170, 176, 184), (196, 200, 208)])

def tabua(c, x, y, w, h, i, rg, vertical=False):
    """tábua pregada às pressas: cor de cada uma, veio, quina clara, borda escura e dois pregos"""
    R = MAD[i % 3]
    rect(c, x, y, w, h, R[3]); veio(c, x, y + 1, w, h - 2, R, rg, vertical=vertical, dens=0.5)
    hl(c, x, y, w, R[5]); hl(c, x, y + h - 1, w, R[1]); vl(c, x, y, h, R[4]); vl(c, x + w - 1, y, h, R[1])
    for _ in range(max(1, (w * h) // 400)): px(c, rg.randint(x + 2, x + w - 3), rg.randint(y + 2, y + h - 3), R[1])   # nó
    for (px_, py_) in (((x + 3, y + h // 2 - 1), (x + w - 5, y + h // 2 - 1)) if not vertical else ((x + w // 2 - 1, y + 4), (x + w // 2 - 1, y + h - 6))):
        rect(c, px_, py_, 2, 2, (45, 34, 24)); px(c, px_, py_, (110, 100, 92))
        for k in range(3): px(c, px_ + 2 + k, py_ + 2 + k // 2, (90, 60, 40))                    # ferrugem escorrida do prego

def sombra_papel(c, x, y, w, h):
    for yy in range(y + 3, y + h + 4):
        for xx in range(x + 3, x + w + 3):
            if not (x <= xx < x + w and y <= yy < y + h): px(c, xx, yy, DK, 60)

def aviso(c, x, y, w, h, rg, titulo='AVISO'):
    sombra_papel(c, x, y, w, h)
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            col = PAPEL
            if (xx - x) > w - 4 and (yy - y) % 7 < 2: col = mix(PAPEL, (200, 190, 170), .5)           # papel ondulado da cola
            px(c, xx, yy, col)
    hl(c, x, y, w, (255, 253, 244)); hl(c, x, y + h - 1, w, (207, 199, 179))
    miuda(c, x + w // 2, y + 5, titulo, TINTA)
    for k, L in enumerate((w - 12, w - 20, w - 12, w - 16, w - 24)):
        hl(c, x + 6, y + 15 + k * 5, L, (141, 133, 122))
    sx, sy = x + w // 2 - 12, y + h - 15                                                          # carimbo
    for yy in range(sy, sy + 10):
        for xx in range(sx, sx + 24):
            borda = yy in (sy, sy + 9) or xx in (sx, sx + 23)
            if (borda or (yy - sy) in (3, 6) and 3 < xx - sx < 20) and rg.random() < 0.85: px(c, xx, yy, (181, 57, 46))
    for (cx, cy) in ((x - 3, y - 3), (x + w - 3, y - 3)):                                         # fita crepe
        for yy in range(cy, cy + 6):
            for xx in range(cx, cx + 8): px(c, xx + (yy - cy) // 2, yy, (202, 168, 74), 220)

def fita(c, x0, x1, y, sag):
    """fita zebrada de interdição: listra diagonal, leve caimento, borda escura embaixo"""
    for x in range(x0, x1 + 1):
        t = (x - x0) / (x1 - x0); yy = int(round(y + sag * 4 * t * (1 - t)))
        for j in range(7):
            amarelo = ((x - x0) + j) // 6 % 2 == 0
            col = (226, 185, 48) if amarelo else (43, 42, 46)
            if j == 0: col = mix(col, (255, 255, 255), .25)
            if j == 6: col = mix(col, (0, 0, 0), .3)
            px(c, x, yy + j, col)
    for (ex, d) in ((x0, -1), (x1, 1)):                                                          # nó amarrado e pontas soltas
        rect(c, ex - 3, y - 2, 7, 10, (226, 185, 48)); rect(c, ex - 1, y, 3, 6, (43, 42, 46))
        for k in range(9): px(c, ex + d * (2 + k // 3), y + 8 + k, (226, 185, 48) if (k // 3) % 2 == 0 else (43, 42, 46))

def spray_x(c, x, y, n, rg):
    X = (217, 83, 30)
    for i in range(n):
        for (xx, yy) in ((x + i, y + i), (x + n - 1 - i, y + i)):
            for dx in range(-2, 3):
                for dy in range(-2, 3):
                    if dx * dx + dy * dy <= 5: px(c, xx + dx, yy + dy, X)
            for _ in range(2):                                                                       # névoa do spray
                px(c, xx + rg.randint(-6, 6), yy + rg.randint(-6, 6), X, 120)
    for (dx, dy, L) in ((9, 51, 12), (30, 48, 18), (39, 54, 9), (18, 50, 6)):                       # tinta escorrida
        for k in range(L): px(c, x + dx, y + dy + k, X, 255 - k * 8); px(c, x + dx + 1, y + dy + k, X, 200 - k * 8)
        rect(c, x + dx, y + dy + L, 2, 2, X)

def rachadura(c, pts, rg):
    for (a, b) in zip(pts, pts[1:]):
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
        for k in range(n):
            t = k / n; xx = a[0] + (b[0] - a[0]) * t + rg.choice((-1, 0, 0, 1)); yy = a[1] + (b[1] - a[1]) * t
            px(c, xx, yy, (74, 56, 40)); px(c, xx + 1, yy, (106, 82, 60)); px(c, xx - 1, yy, (200, 170, 130), 120)
    for (x, y) in pts[2::3]:                                                                            # ramos finos
        d = rg.choice((-1, 1))
        for k in range(rg.randint(5, 12)): px(c, x + d * k, y + k // 2 + rg.choice((0, 1)), (96, 74, 54))

def plaquinha(c, x, y, w, h):
    sombra_papel(c, x, y, w, h)
    caixa(c, x, y, w, h, rampa7([(200, 194, 178), (220, 214, 196), (233, 226, 207), (244, 240, 226), (252, 250, 242)]), face=3)
    AZ = rampa7([(26, 56, 92), (36, 74, 116), (47, 93, 140), (66, 116, 164), (96, 144, 190)])
    rect(c, x + 4, y + 4, w - 8, h - 8, AZ[3]); hl(c, x + 4, y + 4, w - 8, AZ[5]); vl(c, x + w - 5, y + 4, h - 8, AZ[1])
    letras(c, x + w // 2, y + 10, 'BREAD', 13, (243, 238, 224), AZ[0], 'archivoblack/ArchivoBlack-Regular.ttf', espaco=1)
    hl(c, x + 12, y + 30, w - 24, (216, 178, 74)); hl(c, x + 12, y + 31, w - 24, (180, 140, 50))
    letras(c, x + w // 2, y + 40, 'PÃO', 18, (243, 238, 224), AZ[0], 'archivoblack/ArchivoBlack-Regular.ttf', espaco=1)
    for (sx, sy) in ((x + 6, y + 6), (x + w - 8, y + 6), (x + 6, y + h - 8), (x + w - 8, y + h - 8)): rect(c, sx, sy, 2, 2, (170, 170, 176))   # parafusos

def faixa(c, x, y, w, h, rg):
    """faixa de pano esticada entre as janelas, letra vermelha pintada à mão, cordas nas pontas"""
    for yy in range(y + 3, y + h + 6):
        for xx in range(x + 3, x + w + 3):
            if not (x <= xx < x + w and y <= yy < y + h): px(c, xx, yy, (30, 20, 30), 55)
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            t = (xx - x) / w
            sag = int(3 * math.sin(t * math.pi))
            k = 0.0
            if (xx - x) % 72 < 4: k = -0.06                                                             # vincos de dobra
            col = mix((238, 232, 214), (200, 190, 170), 0.15 + k + 0.1 * ((yy - y) / h))
            px(c, xx, yy + sag, col)
    hl(c, x, y, w, (255, 253, 242))
    for xx in range(x, x + w):
        sag = int(3 * math.sin((xx - x) / w * math.pi)); px(c, xx, y + h - 1 + sag, (203, 195, 174))
    letras(c, x + w // 2, y + 11, 'AQUI MORA GENTE', 23, (143, 31, 34), (100, 20, 24), 'anton/Anton-Regular.ttf', espaco=2)
    for _ in range(30):                                                                                    # tinta escorrida e respingos
        xx, yy = rg.randint(x + 20, x + w - 20), rg.randint(y + 12, y + h - 8)
        if c[yy, xx, 3] and tuple(c[yy, xx, :3]) == (143, 31, 34):
            for k in range(rg.randint(2, 7)): px(c, xx, yy + k + 1, (143, 31, 34))
    for (ex, d) in ((x + 6, -1), (x + w - 7, 1)):                                                         # cordas até o gancho
        for k in range(20): px(c, ex + d * (k // 5), y - 18 + k, (107, 90, 71)); px(c, ex + d * (k // 5) + 1, y - 18 + k, (140, 120, 96))
        rect(c, ex + d * 4 - 2, y - 21, 6, 4, (80, 76, 80))

def andaime(c, rg):
    """casa verde em obra: tábuas na porta e na janela de baixo, tela verde, andaime tubular de dois níveis e a placa"""
    for i in range(5): tabua(c, (834 + i * 5) * Z, 158 * Z, 5 * Z, 49 * Z, i, rg, vertical=True)
    for yb in (172, 196): tabua(c, 833 * Z, yb * Z, 27 * Z, 3 * Z, 2, rg)
    for i in range(4): tabua(c, 897 * Z, (160 + i * 10) * Z, 29 * Z, 9 * Z, i + 1, rg)
    for k in range(6): rect(c, 900 * Z + k * 12, 158 * Z - 3, 6, 3, (60, 50, 40))                     # entulho no peitoril
    # tela de proteção verde, translúcida, com a trama e as amarrações
    x0, y0, w, h = 816 * Z, 70 * Z, 128 * Z, 48 * Z
    for yy in range(y0, y0 + h):
        for xx in range(x0, x0 + w):
            a = 105 if (xx // 3 + yy // 3) % 2 else 125
            if xx % 9 == 0: a = 150
            if (xx - x0) % 96 < 3: a = 165                                                               # emenda da tela
            px(c, xx, yy, (46, 76, 64), a)
    for xx in range(x0, x0 + w, 30): rect(c, xx, y0 - 2, 3, 6, (230, 230, 220))                       # abraçadeiras
    for xx in range(x0, x0 + w):                                                                         # barra que pende embaixo
        px(c, xx, y0 + h + int(4 * math.sin((xx - x0) / 40.0) ** 2), (46, 76, 64), 160)
    # tubos verticais, travessas e pranchas
    for xp in (816, 878, 943):
        X = xp * Z
        for yy in range(66 * Z, 208 * Z):
            px(c, X, yy, FE[5]); px(c, X + 1, yy, FE[4]); px(c, X + 2, yy, FE[3]); px(c, X + 3, yy, FE[1])
        for yy in range(66 * Z, 208 * Z, 60): rect(c, X - 2, yy, 8, 6, FE[2]); hl(c, X - 2, yy, 8, FE[4])  # braçadeiras
        caixa(c, X - 6, 206 * Z, 15, 5, MAD[0], face=2)                                                    # sapata sobre calço
    for yl in (118, 164):
        Y = yl * Z
        for k in range(3): hl(c, 816 * Z, Y - 24 - k * 0, 129 * Z, FE[4]); hl(c, 816 * Z, Y - 23, 129 * Z, FE[2])   # guarda-corpo
        hl(c, 816 * Z, Y - 48, 129 * Z, FE[4]); hl(c, 816 * Z, Y - 47, 129 * Z, FE[2])
        for j in range(3): tabua(c, 816 * Z + j * 129, Y, 129, 9, j, rg)                                  # pranchas
        hl(c, 816 * Z, Y + 9, 129 * Z, (40, 30, 24))
        for xx in range(816 * Z, 945 * Z):                                                                # sombra das pranchas na fachada
            for k in range(6): px(c, xx + 4, Y + 10 + k, DK, 50 - k * 7)
    for (xa, xb) in ((816, 878), (878, 943)):                                                             # diagonais de contraventamento
        for i in range(46 * Z):
            xx = xa * Z + round(i * (xb - xa) * Z / (46 * Z)); yy = 164 * Z - i
            px(c, xx, yy, FE[4]); px(c, xx, yy + 1, FE[3]); px(c, xx, yy + 2, FE[1])
    # balde de massa pendurado e saco de cimento na prancha
    caixa(c, 860 * Z, 164 * Z - 27, 21, 27, rampa7([(60, 60, 66), (80, 80, 88), (100, 100, 110), (120, 120, 130), (150, 150, 160)]), face=3)
    caixa(c, 900 * Z, 118 * Z - 18, 33, 18, rampa7([(140, 130, 112), (160, 148, 126), (182, 170, 148), (200, 190, 168), (216, 206, 184)]), face=3)
    rect(c, 900 * Z + 9, 118 * Z - 12, 15, 6, (50, 80, 130))
    # placa da obra presa no andaime
    x, y, w, h = 924 * Z, 123 * Z, 23 * Z, 24 * Z
    sombra_papel(c, x, y, w, h)
    rect(c, x, y, w, h, (242, 236, 220)); rect(c, x, y, w, 9, (181, 57, 46)); hl(c, x, y + 9, w, (130, 40, 34))
    letras(c, x + w // 2, y + 15, 'OBRA', 15, (168, 50, 42), None, 'archivoblack/ArchivoBlack-Regular.ttf', espaco=1)
    letras(c, x + w // 2, y + 38, '1994', 12, (61, 58, 68), None, 'archivoblack/ArchivoBlack-Regular.ttf', espaco=1)
    for k in range(3): hl(c, x + 6, y + 56 + k * 4, w - 12 - k * 6, (141, 133, 122))
    for (bx, by) in ((x + 4, y + 2), (x + w - 6, y + 2)): rect(c, bx, by, 2, 3, (60, 60, 70))

def rua94():
    rg = random.Random(94)
    c = novo(1130 * Z, 270 * Z)
    # sobrado: janela da sacada tapada
    for i, (x, y, w, h) in enumerate(((229, 60, 24, 7), (228, 69, 25, 7), (229, 78, 23, 7), (228, 87, 25, 7))): tabua(c, x * Z, y * Z, w * Z, h * Z, i, rg)
    tabua(c, 232 * Z, 59 * Z, 3 * Z, 36 * Z, 1, rg, vertical=True)
    rachadura(c, [(x * Z, y * Z) for x, y in ((255, 98), (256, 102), (255, 106), (257, 110), (258, 115), (257, 120), (259, 126), (260, 132), (262, 138), (261, 144), (262, 149))], rg)
    aviso(c, 120 * Z, 166 * Z, 20 * Z, 24 * Z, rg)
    fita(c, 146 * Z, 183 * Z, 170 * Z, 2 * Z); fita(c, 146 * Z, 183 * Z, 190 * Z, 2 * Z)
    spray_x(c, 196 * Z, 150 * Z, 16 * Z + 2, rg)
    plaquinha(c, 412 * Z, 157 * Z, 27 * Z, 28 * Z)
    faixa(c, 662 * Z, 114 * Z, 144 * Z, 16 * Z, rg)
    andaime(c, rg)
    g = ganho_da_luz(); a = c[..., 3] > 0
    c[..., :3][a] = np.clip(c[..., :3][a] * g[a], 0, 255).astype(np.uint8)
    Image.fromarray(c, 'RGBA').save(OUT + 'c94_rua.png')

def gaiola_rua():
    c = novo(1130 * Z, 270 * Z); X, Y = 223 * Z, 100 * Z
    for k in range(18): px(c, X + 12, 94 * Z + k, (90, 70, 48))
    rect(c, X + 6, Y - 2, 15, 3, (138, 106, 67))
    for yy in range(Y - 6, Y + 3):                                                                         # cúpula
        hw = int(13 * math.sqrt(max(0, 1 - ((yy - Y - 3) / 9) ** 2)))
        for xx in range(X + 13 - hw, X + 14 + hw): px(c, xx, yy, (176, 138, 79) if xx < X + 13 else (154, 122, 69))
    for i in range(9): vl(c, X + 1 + i * 3, Y + 3, 27, (122, 92, 54) if i % 2 else (150, 116, 70))         # varões
    for yy in (Y + 12, Y + 21): hl(c, X, yy, 27, (138, 106, 67))
    caixa(c, X - 1, Y + 30, 29, 6, MAD[0], face=3)
    elipse(c, X + 12, Y + 21, 5, 5, rampa7([(200, 150, 30), (226, 180, 50), (242, 201, 76), (250, 220, 110), (255, 236, 160)]), tons=(2, 3, 4, 5, 6))   # canário
    elipse(c, X + 17, Y + 16, 3.5, 3.5, rampa7([(200, 150, 30), (226, 180, 50), (242, 201, 76), (250, 220, 110), (255, 236, 160)]), tons=(3, 4, 5, 6, 6))
    px(c, X + 18, Y + 15, (40, 30, 20)); px(c, X + 21, Y + 16, (224, 138, 44)); px(c, X + 22, Y + 16, (224, 138, 44))
    hl(c, X + 7, Y + 26, 10, (154, 122, 69))                                                                # poleiro
    g = ganho_da_luz(); a = c[..., 3] > 0
    c[..., :3][a] = np.clip(c[..., :3][a] * g[a], 0, 255).astype(np.uint8)
    Image.fromarray(c, 'RGBA').save(OUT + 'gaiola_rua.png')

def padaria94():
    rg = random.Random(941); c = novo(1440, 810)
    plaquinha(c, 208 * Z, 88 * Z, 31 * Z, 23 * Z)
    # aviso de aluguel novo colado por dentro da vidraça: o papel aparece através do vidro
    x, y, w, h = 241 * Z, 86 * Z, 30 * Z, 15 * Z
    rect(c, x, y, w, h, PAPEL); hl(c, x, y, w, (255, 253, 244)); hl(c, x, y + h - 1, w, (207, 199, 179))
    letras(c, x + w // 2, y + 5, 'ALUGUEL', 13, TINTA, None, 'archivoblack/ArchivoBlack-Regular.ttf', espaco=1)
    letras(c, x + w // 2, y + 24, 'NOVO', 11, (61, 58, 68), None, 'archivoblack/ArchivoBlack-Regular.ttf', espaco=1)
    for (cx, cy) in ((x - 3, y - 3), (x + w - 3, y - 3)):
        for yy in range(cy, cy + 6): hl(c, cx + (yy - cy) // 2, yy, 8, (202, 168, 74), 220)
    for yy in range(y, y + h):                                                                               # reflexo do vidro por cima
        for xx in range(x, x + w):
            if (xx - x) + (y + h - yy) * 0 < 0: pass
            if 6 < (xx - x) - (yy - y) // 1 < 12: px(c, xx, yy, (255, 255, 255), 70)
    arr = c.copy(); arr[..., :3] = np.clip(arr[..., :3] * np.array((0.80, 0.83, 1.0)), 0, 255).astype(np.uint8)   # mesma luz ambiente fria
    Image.fromarray(arr, 'RGBA').save(OUT + 'c94_padaria.png')

def casa94():
    rg = random.Random(942); c = novo(1440, 810)
    aviso(c, 194 * Z, 57 * Z, 20 * Z, 22 * Z, rg)
    def caixote(x, y, w, h, i):
        R = rampa7([(124, 94, 58), (152, 118, 76), (184, 146, 94), (207, 174, 122), (224, 207, 168)]) if i == 0 else rampa7([(110, 82, 50), (140, 108, 70), (169, 131, 80), (196, 162, 112), (216, 196, 156)])
        caixa(c, x, y, w, h, R, face=3)
        for yy in range(y + 2, y + h - 2): px(c, x + w // 2, yy, (232, 222, 196)); px(c, x + w // 2 + 1, yy, (200, 186, 156))   # barbante
        hl(c, x + 1, y + h // 2, w - 2, (232, 222, 196)); hl(c, x + 1, y + h // 2 + 1, w - 2, (200, 186, 156))
        rect(c, x + w // 2 - 2, y + h // 2 - 2, 6, 5, (232, 222, 196))                                       # laço
        letras(c, x + w // 4 + 2, y + 4, 'FRÁGIL' if i == 0 else '', 6, (150, 50, 40), None) if False else None
    caixote(349 * Z, 69 * Z, 16 * Z, 8 * Z, 0); caixote(354 * Z, 61 * Z, 11 * Z, 8 * Z, 1)
    arr = c.copy(); arr[..., :3] = np.clip(arr[..., :3] * np.array((0.80, 0.83, 1.0)), 0, 255).astype(np.uint8)
    Image.fromarray(arr, 'RGBA').save(OUT + 'c94_casa.png')
    # mala de couro fechada com cordão, por cima do pé da cama
    m = novo(1440, 810); x, y, w, h = 383 * Z, 150 * Z, 22 * Z, 11 * Z
    for yy in range(y + h, y + h + 6):
        for xx in range(x + 3, x + w + 3): px(m, xx, yy, DK, 70)
    CO = rampa7([(58, 36, 24), (74, 48, 34), (90, 58, 42), (110, 76, 56), (130, 92, 68)])
    caixa(m, x, y, w, h, CO, face=3); hl(m, x + 3, y + 6, w - 6, CO[1])
    for (sx_) in (x + 12, x + w - 15): rect(m, sx_, y, 3, h, (90, 58, 30)); rect(m, sx_ - 1, y + h // 2 - 2, 5, 5, (201, 173, 114))   # correias e fivelas
    for k in range(18): px(m, x + w // 2 - 9 + k, y - 4 + int(3 * math.sin(k / 3)), (201, 173, 114))        # alça
    hl(m, x + 4, y + 2, w - 8, (201, 173, 114))                                                               # cordão
    for k in range(9): px(m, x + w - 6 + k // 3, y + 3 + k, (201, 173, 114))
    arr = m.copy(); arr[..., :3] = np.clip(arr[..., :3] * np.array((0.80, 0.83, 1.0)), 0, 255).astype(np.uint8)
    Image.fromarray(arr, 'RGBA').save(OUT + 'c94_mala.png')

if __name__ == '__main__':
    rua94(); gaiola_rua(); padaria94(); casa94()
