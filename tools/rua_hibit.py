"""Rua de 1991 redesenhada em alta (3x): objetos da calçada, letreiros e placas das fachadas e a fiação.
Os objetos seguem o desenho de rua6_props.py (mesmas partes, mesmas cores, mesmo ponto de apoio), as placas ficam no
mesmo lugar das antigas com letra desenhada para a escala nova, e os fios saem dos mesmos isoladores.
A luz das placas vem da própria cena: o ganho (com luz ÷ sem luz) de cada pixel antigo é aplicado no desenho novo.
Saída em ../assets/hires/rua/: <sprite>_<quadro>.png, offsets.json, world.png (com as placas) e front.png (fios).
Rodar de tools/ depois de rua_hires.py."""
import json, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pxl import mix, ramp
import rua6_art as RA, rua6_props as RP, rua6_world as RW, rua6_build as RB
from hibit import novo, rampa7, px, rect, hl, vl, caixa, painel, veio, elipse
from casa_hibit import sombra, poste as tabua_v, palha

Z = 3; M = 60
WD = rampa7(RA.WOOD); WDD = rampa7(RA.WOODD); FE = rampa7(RA.FERRO); IR = rampa7(RA.IRON); BR = rampa7(RA.BRICK)
ST = rampa7(RP.STRAW_); CONC = rampa7(ramp(48, .06, (.34, .44, .56, .66, .78))); AZ = rampa7(ramp(212, .60, (.20, .30, .42, .54, .66)))
CAL = rampa7(RA.CAL); DK = (22, 16, 38)
OUT = '../assets/hires/rua/'
FONTES = '/usr/share/fonts/truetype/google-fonts/ofl/'

def tela(id):
    p = RP.PRO[id]; c = novo(p['w'] * Z + 2 * M, p['h'] * Z + 2 * M)
    return c, p['ax'] * Z + M, p['ay'] * Z + M

def chao(c, cx, y, rx, a=90):
    for dx in range(-rx, rx + 1):
        t = abs(dx) / rx
        for dy in range(0, 4 if t < 0.7 else 2):
            if (dx + dy) % 2 == 0 or t < 0.6: px(c, cx + dx, y + dy, DK, int(a * (1 - t * 0.6)))

def gravar(c, key, off):
    al = c[..., 3] > 0; ys, xs = np.nonzero(al)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    Image.fromarray(c[y0:y1, x0:x1].copy(), 'RGBA').save(OUT + key + '_hi.png')
    off[key] = [int(x0 - M), int(y0 - M)]

# ------------------------------------------------------------------ letra de letreiro na escala nova
def letras(c, x, y, s, alt, cor, sombra_cor=None, fonte='bitter/Bitter[wght].ttf', peso=None, espaco=1):
    """texto sem antialias (pixel inteiro), com a sombra pintada um pixel abaixo e à direita"""
    try:
        f = ImageFont.truetype(FONTES + fonte, alt)
        if peso:
            try: f.set_variation_by_axes([peso])
            except Exception: pass
    except Exception:
        f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', alt)
    w = int(f.getlength(s) + f.getlength(' ') * 1.2 * s.count(' ')) + 8 + espaco * len(s); h = alt * 2
    im = Image.new('1', (w, h), 0); d = ImageDraw.Draw(im); d.fontmode = '1'
    xx = 0
    for ch in s:
        d.text((xx, 0), ch, font=f, fill=1); xx += f.getlength(ch) * (2.2 if ch == ' ' else 1) + espaco
    a = np.asarray(im); ys, xs = np.nonzero(a)
    if not len(xs): return 0
    a = a[ys.min():ys.max() + 1, :xs.max() + 1]
    H, W = a.shape
    ox = x - W // 2
    if sombra_cor:
        for j, i in zip(*np.nonzero(a)): px(c, ox + i + 1, y + j + 1, sombra_cor)
    for j, i in zip(*np.nonzero(a)): px(c, ox + i, y + j, cor)
    return W

def largura(s, alt, fonte='bitter/Bitter[wght].ttf', peso=None, espaco=1):
    c = novo(600, 120); return letras(c, 300, 10, s, alt, (255, 255, 255), fonte=fonte, peso=peso, espaco=espaco)

MINI = {'A': ('.#.', '#.#', '###', '#.#', '#.#'), 'E': ('###', '#..', '##.', '#..', '###'), 'R': ('##.', '#.#', '##.', '#.#', '#.#'), 'U': ('#.#', '#.#', '#.#', '#.#', '###'),
        'N': ('#.#', '###', '###', '#.#', '#.#'), 'I': ('###', '.#.', '.#.', '.#.', '###'), 'O': ('###', '#.#', '#.#', '#.#', '###'), 'F': ('###', '#..', '##.', '#..', '#..'),
        'G': ('###', '#..', '#.#', '#.#', '###'), 'L': ('#..', '#..', '#..', '#..', '###'), 'Ã': ('.#.', '#.#', '###', '#.#', '#.#'), 'V': ('#.#', '#.#', '#.#', '#.#', '.#.'), 'S': ('###', '#..', '###', '..#', '###'), 'Á': ('.#.', '#.#', '###', '#.#', '#.#')}
def miuda(c, cx, y, s, col):
    w = len(s) * 4 - 1; x = cx - w // 2
    for ch in s:
        for j, row in enumerate(MINI[ch]):
            for i, v in enumerate(row):
                if v == '#': px(c, x + i, y + j, col)
        if ch == 'Ã': hl(c, x, y - 2, 3, col)
        if ch == 'Á': px(c, x + 2, y - 2, col)
        x += 4

# ------------------------------------------------------------------ objetos
def mesa_domino(off):
    c, ax, ay = tela('mesa_domino'); rg = random.Random(3)
    VD = rampa7([(30, 54, 46), (52, 94, 76), (70, 120, 92), (96, 146, 112), (136, 176, 140)])
    chao(c, ax, ay - 3, 45)
    for x in (ax - 36, ax + 30): rect(c, x, ay - 45, 6, 45, WDD[1]); vl(c, x, ay - 45, 45, WDD[2])
    for x in (ax - 39, ax + 33): tabua_v(c, x, ay - 45, ay, 7, WD, 3); hl(c, x, ay - 1, 7, WD[0])
    rect(c, ax - 42, ay - 42, 84, 9, WD[2]); hl(c, ax - 42, ay - 42, 84, WD[3]); hl(c, ax - 42, ay - 34, 84, WD[1])
    # tampo verde descascado: plano de cima e a borda
    rect(c, ax - 51, ay - 60, 102, 9, VD[4]); hl(c, ax - 51, ay - 60, 102, VD[6]); hl(c, ax - 51, ay - 59, 102, VD[5])
    rect(c, ax - 51, ay - 51, 102, 9, VD[2]); hl(c, ax - 51, ay - 51, 102, VD[4]); hl(c, ax - 51, ay - 43, 102, VD[0])
    vl(c, ax - 51, ay - 60, 18, VD[5]); vl(c, ax + 50, ay - 60, 18, VD[0])
    for _ in range(22):                                                                              # tinta descascada mostrando a madeira
        xx, yy = rg.randint(ax - 48, ax + 46), rg.randint(ay - 59, ay - 44)
        for k in range(rg.randint(2, 6)): px(c, xx + k, yy, WD[3] if k % 2 else WD[2])
    # pedras de dominó
    for i, (dx, dy) in enumerate(((-18, -57), (-9, -57), (3, -56), (15, -57))):
        rect(c, ax + dx, ay + dy, 8, 4, (236, 232, 218)); hl(c, ax + dx, ay + dy + 3, 8, (180, 174, 160)); px(c, ax + dx + 2, ay + dy + 1, (30, 26, 32)); px(c, ax + dx + 5, ay + dy + 2, (30, 26, 32))
    # garrafa térmica azul e dois copinhos de café
    tx = ax - 36
    for yy in range(ay - 90, ay - 60):
        for xx in range(tx, tx + 12):
            u = (xx - tx) / 11; px(c, xx, yy, (110, 140, 196) if u < .25 else (60, 90, 150) if u < .7 else (36, 56, 100))
    rect(c, tx, ay - 93, 12, 6, (196, 196, 204)); hl(c, tx, ay - 93, 12, (230, 230, 236)); caixa(c, tx + 3, ay - 97, 6, 4, IR, face=3)
    hl(c, tx, ay - 75, 12, (36, 56, 100)); px(c, tx + 2, ay - 85, (200, 220, 240))
    for x in (ax + 24, ax + 36):
        for yy in range(ay - 69, ay - 60):
            t = (yy - ay + 69) / 9; hw = 4 - t
            for xx in range(int(x - hw), int(x + hw) + 1): px(c, xx, yy, (236, 232, 218) if xx < x + 1 else (200, 194, 180))
        hl(c, x - 3, ay - 69, 7, (96, 58, 36))
    gravar(c, 'mesa_domino', off)

def cadeira_perfil(flip):
    """mesma cadeira: assento de palhinha a 11 px, encosto com três travessas atrás de quem senta"""
    p = RP.PRO['cad_dir']; c = novo(26 * Z + 2 * M, 32 * Z + 2 * M); ax, ay = 13 * Z + M, 28 * Z + M
    chao(c, ax, ay - 3, 27)
    tabua_v(c, ax - 24, ay - 75, ay, 6, WD, 3)                                       # montante traseiro
    for yy in (ay - 69, ay - 57, ay - 45): rect(c, ax - 24, yy, 6, 6, WD[4]); hl(c, ax - 24, yy, 6, WD[5])
    tabua_v(c, ax + 18, ay - 33, ay, 6, WD, 2)                                        # perna da frente
    palha(c, ax - 24, ay - 36, 48, 7, ST)
    rect(c, ax - 24, ay - 30, 48, 3, WD[2]); hl(c, ax - 24, ay - 27, 48, WD[1])
    hl(c, ax - 21, ay - 15, 42, WD[1]); hl(c, ax - 21, ay - 14, 42, WD[2])
    if flip: c = c[:, ::-1].copy()
    return c

def cadeiras(off):
    gravar(cadeira_perfil(False), 'cad_dir', off); gravar(cadeira_perfil(True), 'cad_esq', off)
    c, ax, ay = tela('cad_fundo'); chao(c, ax, ay - 3, 27)
    for x in (ax - 21, ax + 18): tabua_v(c, x, ay - 75, ay, 6, WD, 3)
    rect(c, ax - 21, ay - 75, 45, 6, WD[3]); hl(c, ax - 21, ay - 75, 45, WD[5])
    for yy in (ay - 60, ay - 51): rect(c, ax - 18, yy, 39, 3, WD[2]); hl(c, ax - 18, yy, 39, WD[4])
    palha(c, ax - 24, ay - 36, 51, 6, ST); rect(c, ax - 24, ay - 30, 51, 3, WD[1])
    gravar(c, 'cad_fundo', off)
    c, ax, ay = tela('cad_costas'); chao(c, ax, ay - 3, 27)
    for x in (ax - 21, ax + 18): tabua_v(c, x, 0 + M, 36 + M, 6, WD, 3)
    rect(c, ax - 21, M, 45, 6, WD[3]); hl(c, ax - 21, M, 45, WD[5])
    for yy in (M + 12, M + 24): rect(c, ax - 18, yy, 39, 3, WD[2]); hl(c, ax - 18, yy, 39, WD[4])
    gravar(c, 'cad_costas', off)
    c, ax, ay = tela('cad_calcada'); chao(c, ax, ay - 3, 27)
    COR = rampa7(ramp(8, .55, (.26, .36, .47, .58, .68)))
    for j in range(36): px(c, ax - 24 + j // 9, ay - 72 + j, FE[4]); px(c, ax - 23 + j // 9, ay - 72 + j, FE[2])
    for j in range(33): px(c, ax + 18 + j // 11, ay - 33 + j, FE[3]); px(c, ax - 18, ay - 33 + j, FE[2])
    for yy in range(ay - 72, ay - 33):                                                    # encosto de fio trançado
        for xx in range(ax - 24, ax - 15):
            px(c, xx, yy, COR[4] if (yy // 3) % 2 == 0 else COR[2])
    for yy in range(ay - 36, ay - 27):
        for xx in range(ax - 24, ax + 24):
            px(c, xx, yy, COR[4] if (xx // 3 + yy // 3) % 2 else COR[2])
    hl(c, ax - 24, ay - 36, 48, COR[5])
    gravar(c, 'cad_calcada', off)
    c, ax, ay = tela('banquinho'); chao(c, ax, ay - 3, 21)
    for x in (ax - 15, ax + 12): tabua_v(c, x, ay - 30, ay, 6, WD, 3)
    rect(c, ax - 18, ay - 36, 39, 9, WD[3]); hl(c, ax - 18, ay - 36, 39, WD[5]); hl(c, ax - 18, ay - 28, 39, WD[1]); hl(c, ax - 15, ay - 15, 30, WD[1])
    veio(c, ax - 17, ay - 35, 37, 6, WD, random.Random(4), dens=0.5)
    gravar(c, 'banquinho', off)

def poste_(off):
    c, ax, ay = tela('poste'); rg = random.Random(2)
    chao(c, ax, ay - 3, 15)
    for y in range(6, ay - M + M):
        yy = y + M - 0
        if yy >= ay: break
        w = 18 if y > 120 + M else 15
        for i in range(w):
            u = i / (w - 1); px(c, ax - w // 2 + i, yy, CONC[5 if u < .15 else 4 if u < .45 else 3 if u < .75 else 2 if u < .92 else 1])
    for y in range(360 + M, ay, 42): hl(c, ax - 9, y, 18, CONC[1])                       # emendas da forma
    for _ in range(120): px(c, ax + rg.randint(-8, 8), rg.randint(M + 10, ay - 2), CONC[rg.choice((2, 3))])
    for y in range(492 + M, ay):                                                            # base pintada em faixas
        if (y // 15) % 2: hl(c, ax - 9, y, 18, (30, 28, 34)); px(c, ax - 9, y, (60, 58, 66))
        else: hl(c, ax - 9, y, 18, (226, 222, 214)); px(c, ax + 8, y, (170, 166, 160))
    # cruzeta com isoladores de vidro verde
    rect(c, ax - 36, 42 + M, 75, 6, IR[3]); hl(c, ax - 36, 42 + M, 75, IR[5]); hl(c, ax - 36, 47 + M, 75, IR[1])
    for x in (-30, -12, 12, 30):
        for yy in range(24 + M, 42 + M):
            t = (yy - 24 - M) / 18; hw = 3 + (2 if (yy - 24 - M) % 6 < 3 else 0)
            for xx in range(ax + x - hw, ax + x + hw + 1): px(c, xx, yy, (120, 186, 180) if xx < ax + x else (70, 130, 132))
        hl(c, ax + x - 3, 23 + M, 7, (180, 226, 220))
    # transformador
    for j in range(72):
        for i in range(36):
            u = i / 35; px(c, ax + 12 + i, 114 + M + j, (180, 188, 196) if u < .18 else (140, 148, 160) if u < .6 else (104, 110, 124))
    for j in range(0, 72, 9): hl(c, ax + 12, 114 + M + j, 36, (96, 102, 116))
    rect(c, ax + 9, 108 + M, 42, 6, IR[4]); hl(c, ax + 9, 108 + M, 42, IR[6]); rect(c, ax + 9, 186 + M, 42, 3, IR[1])
    for x in (ax + 21, ax + 33): rect(c, x, 96 + M, 6, 12, (92, 150, 150)); hl(c, x, 96 + M, 6, (150, 200, 196))
    # braço da luminária
    for i in range(42): px(c, ax - 54 + i, 234 + M - int(i * 0.1), IR[4]); px(c, ax - 54 + i, 235 + M - int(i * 0.1), IR[2])
    for yy in range(240 + M, 252 + M):
        t = (yy - 240 - M) / 12; hw = 9 + 6 * t
        for xx in range(int(ax - 57 - hw), int(ax - 57 + hw)): px(c, xx, yy, IR[3] if xx < ax - 57 else IR[2])
    hl(c, ax - 72, 252 + M, 30, (248, 236, 170)); hl(c, ax - 69, 253 + M, 24, (255, 246, 200))
    # lambe-lambes colados, rasgados nas pontas
    for (y, cc, tit) in [(306, ((214, 84, 66), (240, 120, 100), (252, 232, 200)), 'FESTA'), (354, ((236, 200, 70), (250, 224, 120), (120, 60, 30)), 'SHOW')]:
        y += M
        for yy in range(y, y + 36):
            for xx in range(ax - 9, ax + 9):
                if (yy == y + 35 and xx % 3 == 0) or (xx == ax + 8 and yy % 4 == 0): continue
                px(c, xx, yy, cc[0])
        hl(c, ax - 9, y, 18, cc[1])
        for j in range(12, 33, 5): hl(c, ax - 6, y + j, 12 - (j % 3) * 2, cc[2])
        rect(c, ax - 7, y + 3, 14, 6, cc[2])
    gravar(c, 'poste', off)

def orelhao(off):
    c, ax, ay = tela('orelhao')
    chao(c, ax, ay - 3, 21)
    for y in range(ay - 66, ay):                                                           # coluna
        hl(c, ax - 3, y, 2, IR[4]); hl(c, ax - 1, y, 2, IR[3]); hl(c, ax + 1, y, 2, IR[1])
    rect(c, ax - 12, ay - 9, 27, 6, IR[3]); hl(c, ax - 12, ay - 9, 27, IR[5])
    cy = 66 + M
    for y in range(-33, 9):                                                                  # cúpula de fibra azul
        half = int(33 * math.sqrt(max(0, 1 - (y / 36.0) ** 2)))
        for x in range(-half, half + 1):
            u = (x + half) / max(1, 2 * half)
            col = AZ[5] if (u < .16 and y < 0) else AZ[4] if u < .42 else AZ[3] if u < .72 else AZ[2] if u < .9 else AZ[1]
            if y > 4: col = AZ[1]
            px(c, ax + x, cy + y, col)
    for x in range(-33, 34):
        for k in range(3): px(c, ax + x, cy + 9 + k, AZ[0] if k else AZ[1])
    for y in range(-30, -12):                                                                # reflexo
        px(c, ax - 21 + (y + 30) // 6, cy + y, (200, 220, 246))
    rect(c, ax - 24, cy - 24, 51, 3, (240, 236, 224))                                       # faixa branca
    rect(c, ax - 18, cy - 6, 39, 15, (22, 28, 50)); hl(c, ax - 18, cy - 6, 39, (14, 18, 34))
    caixa(c, ax - 12, cy - 3, 24, 9, rampa7([(40, 50, 80), (60, 76, 120), (80, 96, 140), (100, 118, 160), (130, 146, 186)]), face=3)
    rect(c, ax - 9, cy + 3, 18, 6, (236, 232, 218)); hl(c, ax - 9, cy + 3, 18, (252, 250, 240)); px(c, ax + 12, cy, (230, 190, 70))
    for k in range(12): px(c, ax - 15 + k * 2, cy - 15 + (k % 3), (30, 40, 70))                # número rabiscado na cúpula
    gravar(c, 'orelhao', off)

def lixeira(off):
    c, ax, ay = tela('lixeira')
    chao(c, ax, ay - 3, 18)
    for y in range(ay - 39, ay): hl(c, ax - 2, y, 2, IR[4]); hl(c, ax, y, 3, IR[2])
    rect(c, ax - 9, ay - 6, 21, 6, IR[3]); hl(c, ax - 9, ay - 6, 21, IR[5])
    top = M + 6
    for j in range(33):
        for i in range(33):
            x = ax - 15 + i; y = top + j
            fio = i in (0, 32) or j in (0, 32) or (i + j) % 6 == 0 or (i - j) % 6 == 0
            px(c, x, y, (IR[5] if i < 12 else IR[4] if i < 24 else IR[2]) if fio else (70, 64, 76) if j < 10 else (52, 46, 58))
    rect(c, ax - 18, top - 3, 37, 6, IR[4]); hl(c, ax - 18, top - 3, 37, IR[6])
    for (x, y, w, h, col) in [(-9, 9, 9, 6, (236, 232, 218)), (0, 12, 8, 5, (210, 60, 50)), (6, 8, 6, 6, (240, 200, 70)), (-3, 4, 10, 4, (220, 214, 196))]:
        rect(c, ax + x, top + y, w, h, col); hl(c, ax + x, top + y, w, mix(col, (255, 255, 255), .4))
    gravar(c, 'lixeira', off)

def banco(off):
    c, ax, ay = tela('banco'); rg = random.Random(8)
    chao(c, ax, ay - 3, 72)
    for x in (ax - 63, ax + 51):
        caixa(c, x, ay - 33, 15, 33, CONC, face=3); hl(c, x, ay - 1, 15, CONC[0])
        for _ in range(12): px(c, x + rg.randint(2, 12), ay - rg.randint(3, 30), CONC[2])
    for x in (ax - 66, ax + 60): tabua_v(c, x, ay - 63, ay - 30, 6, WD, 1)
    for y in (ay - 60, ay - 51, ay - 42):
        rect(c, ax - 72, y, 147, 6, WD[3]); hl(c, ax - 72, y, 147, WD[5]); hl(c, ax - 72, y + 5, 147, WD[1]); veio(c, ax - 72, y + 1, 147, 4, WD, rg, dens=0.6)
    rect(c, ax - 72, ay - 33, 147, 9, WD[3]); hl(c, ax - 72, ay - 33, 147, WD[5]); hl(c, ax - 72, ay - 25, 147, WD[0]); veio(c, ax - 72, ay - 32, 147, 7, WD, rg, dens=0.6)
    for x in (ax - 30, ax + 18): px(c, x, ay - 30, WD[0]); px(c, x, ay - 56, WD[0])
    for _ in range(8): px(c, ax + rg.randint(-70, 70), ay - 33, (236, 232, 218))             # cocô de pombo
    gravar(c, 'banco', off)

def bicicleta(off):
    c, ax, ay = tela('bicicleta')
    RDB = rampa7(ramp(2, .55, (.24, .34, .45, .56, .66)))
    chao(c, ax, ay - 3, 51)
    def roda(cx):
        cy = ay - 30
        for a in range(0, 360, 2):
            for r, col in ((27, (28, 24, 32)), (26, (28, 24, 32)), (25, (58, 54, 64)), (23, IR[4])):
                px(c, cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)), col)
        for a in range(0, 360, 20):
            for r in range(3, 23): px(c, cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)), IR[5] if a % 40 else IR[3])
        elipse(c, cx, cy, 3, 3, IR, tons=(3, 4, 5, 5, 6))
    roda(ax - 36); roda(ax + 36)
    def tubo(x0, y0, x1, y1, R, k=3, w=3):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n):
            t = i / max(1, n - 1); x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t
            for j in range(w): px(c, x, y + j, R[k + 1] if j == 0 else R[k] if j < w - 1 else R[k - 2])
    tubo(ax - 36, ay - 30, ax - 6, ay - 42, RDB); tubo(ax - 6, ay - 42, ax + 24, ay - 60, RDB); tubo(ax + 24, ay - 60, ax + 36, ay - 30, RDB, 2)
    tubo(ax - 36, ay - 30, ax - 6, ay - 18, RDB, 2); tubo(ax - 6, ay - 18, ax - 6, ay - 42, RDB, 2); tubo(ax - 6, ay - 18, ax + 36, ay - 30, RDB, 2)
    elipse(c, ax - 6, ay - 18, 6, 6, IR, tons=(1, 2, 3, 4, 4))                                    # coroa
    for i in range(42): px(c, ax - 36 + i * 0.7, ay - 18 + (i % 2), (40, 36, 40))                  # corrente
    tubo(ax - 12, ay - 54, ax - 6, ay - 45, IR, 3, 2); rect(c, ax - 24, ay - 57, 21, 5, (30, 26, 30)); hl(c, ax - 24, ay - 57, 21, (70, 64, 70))   # selim
    tubo(ax + 24, ay - 60, ax + 27, ay - 69, IR, 3, 2); rect(c, ax + 18, ay - 72, 15, 3, IR[3])
    for yy in range(ay - 66, ay - 51):                                                             # cesto de vime
        for xx in range(ax + 24, ax + 48):
            px(c, xx, yy, ST[4] if ((xx // 3) + (yy // 3)) % 2 else ST[2])
    hl(c, ax + 24, ay - 66, 24, ST[5]); hl(c, ax + 24, ay - 51, 24, WD[1])
    elipse(c, ax + 33, ay - 69, 6, 3, rampa7([(150, 110, 60), (180, 140, 80), (206, 170, 110), (226, 196, 140), (240, 220, 170)]), tons=(2, 3, 4, 5, 5))   # saco de pão
    gravar(c, 'bicicleta', off)

def cavalete(off):
    c, ax, ay = tela('cavalete_pao'); rg = random.Random(12)
    chao(c, ax, ay - 3, 42)
    for x, d in ((ax - 39, 1), (ax + 36, -1)):
        for j in range(90):
            xx = x + (j * d) // 30
            px(c, xx, ay - 1 - j, WD[3 if d > 0 else 1]); px(c, xx + 1, ay - 1 - j, WD[2]); px(c, xx + 2, ay - 1 - j, WD[1])
    caixa(c, ax - 36, ay - 93, 75, 63, WD, face=3)
    lousa = (34, 44, 46)
    for yy in range(ay - 87, ay - 36):
        for xx in range(ax - 30, ax + 33): px(c, xx, yy, lousa if (xx * 7 + yy * 3) % 13 else (44, 56, 58))
    for _ in range(40): px(c, rg.randint(ax - 29, ax + 31), rg.randint(ay - 86, ay - 37), (60, 72, 74))      # giz apagado
    letras(c, ax + 1, ay - 82, 'PÃO', 17, (244, 238, 220), (20, 26, 28), 'anton/Anton-Regular.ttf')
    letras(c, ax + 1, ay - 60, 'CAFÉ', 15, (240, 214, 120), (20, 26, 28), 'anton/Anton-Regular.ttf')
    hl(c, ax - 24, ay - 41, 51, (200, 196, 186))
    hl(c, ax - 30, ay - 36, 63, WD[2]); rect(c, ax - 18, ay - 36, 9, 3, (236, 232, 218))             # toco de giz na canaleta
    gravar(c, 'cavalete_pao', off)

def caixote(off):
    c, ax, ay = tela('caixote_laranja'); rg = random.Random(13)
    OR = rampa7(ramp(30, .85, (.38, .48, .58, .68, .78)))
    chao(c, ax, ay - 3, 33)
    for i in range(-27, 27, 9):
        for j in range(2):
            cx, cy = ax + i + 4 + j * 4, ay - 36 - j * 3
            elipse(c, cx, cy, 5, 5, OR, tons=(2, 3, 4, 5, 6)); px(c, cx + 1, cy - 4, rampa7(RA.LEAF)[3])
    for y in (ay - 30, ay - 18, ay - 9):
        rect(c, ax - 30, y, 63, 8, WD[3]); hl(c, ax - 30, y, 63, WD[5]); hl(c, ax - 30, y + 7, 63, WD[1])
    vl(c, ax - 30, ay - 30, 30, WD[4]); vl(c, ax + 32, ay - 30, 30, WD[1])
    for x in (ax - 15, ax + 9): px(c, x, ay - 27, WD[0]); px(c, x, ay - 15, WD[0])
    gravar(c, 'caixote_laranja', off)

def quadro(off):
    p = RP.PRO['quadro_avisos']; c = novo(34 * Z + 2 * M, 30 * Z + 2 * M); x0, y0 = M, M; rg = random.Random(16)
    caixa(c, x0, y0, 102, 78, WD, face=3)
    for yy in range(y0 + 6, y0 + 72):
        for xx in range(x0 + 6, x0 + 96): px(c, xx, yy, (170, 124, 80) if (xx * 5 + yy * 7) % 9 else (146, 104, 66))
    papeis = [(9, 9, 27, 36, (240, 236, 222), 'REUNIÃO'), (42, 12, 24, 21, (240, 214, 120), 'RIFA'), (69, 9, 24, 33, (236, 150, 130), ''),
              (42, 39, 24, 27, (150, 196, 210), 'ÁGUA'), (12, 51, 24, 18, (240, 236, 222), ''), (72, 48, 21, 21, (240, 236, 222), 'ALUGA')]
    for (x, y, w, h, col, tit) in papeis:
        x += x0; y += y0
        rect(c, x + 2, y + 2, w, h, (90, 60, 40)); rect(c, x, y, w, h, col); hl(c, x, y, w, mix(col, (255, 255, 255), .5)); vl(c, x + w - 1, y, h, mix(col, (60, 40, 40), .25))
        for j in range(12 if tit else 5, h - 3, 4): hl(c, x + 3, y + j, max(4, w - 7 - (j % 3) * 3), mix(col, (60, 50, 50), .5))
        if tit: miuda(c, x + w // 2, y + 5, tit, mix(col, (40, 30, 30), .75))
        rect(c, x + w // 2 - 1, y - 1, 3, 3, (200, 50, 40))
    gravar(c, 'quadro_avisos', off)

def gato(off):
    GA = rampa7(ramp(30, .50, (.26, .36, .48, .60, .72))); GB = rampa7(ramp(36, .12, (.24, .34, .46, .58, .70)))
    for f in (0, 1):
        c, ax, ay = tela('gato'); chao(c, ax, ay - 3, 24, 70)
        for y in range(-15, 1):
            for x in range(-21, 21):
                if (x / 21.5) ** 2 + ((y + 7) / 10) ** 2 <= 1:
                    k = 4 if y < -10 else 3 if y < -5 else 2 if y < -1 else 1
                    if ((x + 30) // 5) % 2 == 0 and y < -4: k = max(1, k - 2)            # listras
                    px(c, ax + x, ay + y - 3, GA[k])
        for y in range(-12, 0):
            for x in range(12, 27):
                if ((x - 19) / 8) ** 2 + ((y + 5.5) / 7) ** 2 <= 1: px(c, ax + x, ay + y - 3, GB[4 if y < -7 else 3 if y < -3 else 2])
        for ex in (14, 22):                                                                           # orelhas
            for k in range(5): hl(c, ax + ex + k // 2, ay - 19 + k, 4 - k // 2 * 1, GB[2] if k < 3 else GB[3])
        if f == 0: hl(c, ax + 15, ay - 11, 3, (30, 24, 30)); hl(c, ax + 21, ay - 11, 3, (30, 24, 30))
        else: rect(c, ax + 21, ay - 12, 3, 3, (120, 200, 90)); px(c, ax + 22, ay - 12, (20, 20, 20)); hl(c, ax + 15, ay - 11, 3, (30, 24, 30))
        px(c, ax + 19, ay - 8, (240, 170, 160))
        for i in range(15): px(c, ax - 21 - i, ay - 6 + (i // 5) * (1 if f else 0) - (i // 6), GA[2]); px(c, ax - 21 - i, ay - 5 + (i // 5) * (1 if f else 0) - (i // 6), GA[1])
        gravar(c, 'gato', off); import os; os.replace(OUT + 'gato_hi.png', OUT + 'gato_%d_hi.png' % f); off['gato_%d' % f] = off.pop('gato')

# ------------------------------------------------------------------ placas e cartazes nas fachadas
def ganho_da_luz():
    """com luz ÷ sem luz, por pixel do mundo antigo (para acender e sombrear as placas novas como a cena)"""
    w0 = RW.build_world()[0].im.convert('RGBA'); w1 = Image.open('../assets/street6/world.png').convert('RGBA')
    a0 = np.asarray(w0).astype(np.float32)[..., :3] + 1; a1 = np.asarray(w1).astype(np.float32)[..., :3] + 1
    g = np.clip(a1 / a0, 0.4, 1.6)
    return np.repeat(np.repeat(g, Z, 0), Z, 1)

def placa_madeira(c, x, y, w, h, s, bg, ink, alt, fonte, rg):
    caixa(c, x, y, w, h, bg, face=3)
    rect(c, x + 3, y + 3, w - 6, h - 6, bg[3]); veio(c, x + 3, y + 3, w - 6, h - 6, bg, rg, dens=0.3)
    hl(c, x + 4, y + 4, w - 8, ink); hl(c, x + 4, y + h - 5, w - 8, ink)                         # filetes pintados
    letras(c, x + w // 2, y + (h - alt) // 2 + 1, s, alt, ink, bg[0], fonte)
    for _ in range(w // 6): xx, yy = rg.randint(x + 4, x + w - 5), rg.randint(y + 4, y + h - 5); px(c, xx, yy, bg[2])   # tinta gasta

def placas(lay, rg):
    yb = lambda nome, h: RB.meta_scene and None
    BASE = {'b0': 212, 'sobrado': 214, 'padaria': 218, 'azul': 222, 'verde': 224, 'b5': 227}
    wy = lambda b, h: (BASE[b] - h) * Z
    # PADARIA: tabuleta de cal com filetes e letra serifada escura
    sx, sy, pw, ph = 442 * Z, 128 * Z, 56 * Z, 13 * Z
    caixa(lay, sx, sy, pw, ph, CAL, face=4)
    hl(lay, sx + 4, sy + 4, pw - 8, WD[3]); hl(lay, sx + 4, sy + 5, pw - 8, WD[3]); hl(lay, sx + 4, sy + ph - 6, pw - 8, WD[3]); hl(lay, sx + 4, sy + ph - 5, pw - 8, WD[3])
    letras(lay, sx + pw // 2, sy + 10, 'PADARIA', 21, WD[1], CAL[2], 'bitter/Bitter[wght].ttf', 800, espaco=2)
    for _ in range(18): px(lay, rg.randint(sx + 3, sx + pw - 4), rg.randint(sy + 3, sy + ph - 4), CAL[3])
    for (x, y) in ((sx + 12, sy - 6), (sx + pw - 15, sy - 6)): caixa(lay, x, y, 6, 9, IR, face=3)    # grampos
    # BARBEARIA (azul) e ASSOCIAÇÃO (azul escuro), em tábua pintada
    placa_madeira(lay, 43 * Z, wy('b0', 82), 58 * Z, 11 * Z, 'BARBEARIA', rampa7(ramp(150, .30, (.14, .22, .30, .38, .46))), (244, 234, 206), 19, 'anton/Anton-Regular.ttf', rg)
    for k in range(6): vl(lay, 43 * Z - 9 + (k % 2) * 3, wy('b0', 82) + 6 + k * 4, 3, (200, 40, 40) if k % 3 == 0 else (240, 240, 240) if k % 3 == 1 else (40, 70, 160))   # listra de barbearia
    placa_madeira(lay, 720 * Z, wy('azul', 83), 72 * Z, 11 * Z, 'ASSOCIAÇÃO', rampa7(ramp(210, .55, (.16, .25, .34, .43, .52))), (244, 234, 206), 19, 'anton/Anton-Regular.ttf', rg)
    # azulejo de nome de rua e número da casa
    def azulejo(x, y, w, h, s, alt):
        rect(lay, x, y, w, h, (236, 232, 218)); hl(lay, x, y, w, (252, 250, 240)); vl(lay, x, y, h, (252, 250, 240)); hl(lay, x, y + h - 1, w, (188, 184, 170)); vl(lay, x + w - 1, y, h, (188, 184, 170))
        for k in range(1, w // 30):                                                                 # juntas dos azulejos
            vl(lay, x + k * w // (w // 30), y, h, (200, 196, 182))
        rect(lay, x + 3, y + 3, w - 6, 3, (46, 74, 130)); rect(lay, x + 3, y + h - 6, w - 6, 3, (46, 74, 130))
        for (cx, cy) in ((x + 6, y + h // 2), (x + w - 7, y + h // 2)):
            for (dx, dy) in ((0, -2), (-2, 0), (2, 0), (0, 2)): px(lay, cx + dx, cy + dy, (46, 74, 130))
        letras(lay, x + w // 2, y + (h - alt) // 2, s, alt, (30, 52, 104), None, 'bitter/Bitter[wght].ttf', 700)
    from rua6_font import width
    azulejo(660 * Z, wy('azul', 88), (width('R. DA PAZ') + 6) * Z, 11 * Z, 'R. DA PAZ', 15)
    azulejo(183 * Z, wy('sobrado', 42), 11 * Z, 9 * Z, '12', 15)
    # lambe-lambes de festa colados ao lado da padaria
    for (x, y, w, h, cc, a, b) in ((556, 166, 12, 16, ((214, 84, 66), (240, 120, 100), (252, 232, 200)), 'FESTA', 'DO BAIRRO'),
                                   (574, 168, 11, 14, ((236, 200, 70), (250, 224, 120), (120, 60, 30)), 'SHOW', 'SÁBADO')):
        x, y, w, h = x * Z, y * Z, w * Z, h * Z
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                if yy > y + h - 4 and (xx + yy) % 3 == 0: continue                                     # canto rasgado
                px(lay, xx, yy, cc[0])
        hl(lay, x, y, w, cc[1]); vl(lay, x + w - 1, y, h, mix(cc[0], (40, 30, 40), .3))
        letras(lay, x + w // 2, y + 4, a, 9, cc[2], mix(cc[0], DK, .4), 'anton/Anton-Regular.ttf', espaco=0)
        rect(lay, x + 4, y + 18, w - 8, 12, cc[1]); elipse(lay, x + w // 2, y + 24, 5, 5, rampa7([cc[2]] * 5), borda=False)
        for j in range(y + 33, y + h - 6, 4): hl(lay, x + 4, j, w - 8 - (j % 3) * 2, cc[2])
        for (cx_, cy_) in ((x + 1, y + 1), (x + w - 2, y + 1)): px(lay, cx_, cy_, (210, 200, 180))
    # sombra que cada placa joga na parede (sol da esquerda, alto)

def placas_no_mundo():
    rg = random.Random(91)
    big = np.asarray(Image.open(OUT + 'world.png').convert('RGBA')).copy()
    lay = novo(big.shape[1], big.shape[0]); placas(lay, rg)
    g = ganho_da_luz()
    a = lay[..., 3] > 0
    lay[..., :3][a] = np.clip(lay[..., :3][a] * g[a], 0, 255).astype(np.uint8)
    # sombra projetada das placas: 4 px para baixo e 3 para a direita, só onde não há placa
    sh = np.zeros(a.shape, bool); sh[6:, 4:] = a[:-6, :-4]; sh &= ~a
    big[sh, :3] = (big[sh, :3] * np.array((0.72, 0.74, 0.86))).astype(np.uint8)
    out = Image.fromarray(big, 'RGBA'); out.alpha_composite(Image.fromarray(lay, 'RGBA')); out.save(OUT + 'world.png')

# ------------------------------------------------------------------ fiação
def fios():
    W3, H3 = RW.W * Z, RW.VH * Z
    f = novo(W3, H3)
    poles = [i for i in RB.INST if i['sprite'] == 'poste']
    top_y = lambda i: (RW.yw(i['x']) + i['sy'] - 192 + 9) * Z - 6
    def fio(x0, y0, x1, y1, sag, escuro=True):
        n = int(math.hypot(x1 - x0, y1 - y0) + sag * 4) * 2
        prev = None
        for k in range(n + 1):
            t = k / n; x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)
            p = (int(round(x)), int(round(y)))
            if p == prev: continue
            prev = p
            px(f, p[0], p[1], (30, 26, 36) if escuro else (54, 46, 58)); px(f, p[0], p[1] + 1, (44, 38, 52), 170)
    offs = (-30, -12, 12, 30)
    for a, b in zip(poles, poles[1:]):
        for k, o in enumerate(offs):
            fio(a['x'] * Z + o, top_y(a), b['x'] * Z + o, top_y(b), (5 + (k % 2) * 2 + (b['x'] - a['x']) // 120) * Z, k % 3 != 0)
    BASE = {'b0': 212, 'sobrado': 214, 'padaria': 218, 'azul': 222, 'verde': 224, 'b5': 227}
    wy = lambda b, h: BASE[b] - h
    def ramal(p, o, wx, wy_, sag):
        wx, wy_ = wx * Z, wy_ * Z
        fio(p['x'] * Z + o * Z, top_y(p), wx, wy_, sag * Z)
        for yy in range(wy_ - 4, wy_ + 6):                                             # isolador de porcelana na parede
            hw = 3 if (yy - wy_) % 4 < 2 else 4
            for xx in range(wx - hw, wx + hw + 1): px(f, xx, yy, (226, 230, 224) if xx < wx else (176, 182, 180))
        rect(f, wx - 1, wy_ + 6, 3, 5, (90, 86, 92))
    ramal(poles[0], 4, 186, wy('sobrado', 98) + 6, 4)
    ramal(poles[1], -10, 345, wy('padaria', 84) + 4, 4)
    ramal(poles[1], 4, 616, wy('padaria', 100) + 2, 5)
    ramal(poles[2], -4, 850, wy('verde', 92) + 4, 3)
    ramal(poles[2], 10, 988, wy('b5', 86) + 2, 5)
    Image.fromarray(f, 'RGBA').save(OUT + 'front.png')

def main():
    off = {}
    mesa_domino(off); cadeiras(off); poste_(off); orelhao(off); lixeira(off); banco(off); bicicleta(off)
    cavalete(off); caixote(off); quadro(off); gato(off)
    json.dump(off, open(OUT + 'offsets.json', 'w'))
    placas_no_mundo(); fios()

if __name__ == '__main__':
    main()
