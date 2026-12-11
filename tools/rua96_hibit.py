"""Rua de 1996 redesenhada em alta (3x), no mesmo processo da rua de 1991 (rua_hibit.py).
Os objetos que já existiam em 1991 (mesa de dominó, cadeiras, poste, orelhão, lixeira, banco, cavalete, caixote, quadro,
gato) são os mesmos desenhos e vêm de ../assets/hires/rua/. Aqui entram os de 1996: equipamento da gravação (câmeras em
tripé, monitor, cases, cadeiras de diretor, microfones, barreiras, cabos), a banca de tabuleiro e os vasos das fachadas
restauradas; as placas (BARBEARIA, PADARIA, BREAD/PÃO, ASSOCIAÇÃO, R. DA PAZ) com letra desenhada para a escala nova; e a
fiação. Saída em ../assets/hires/rua96/. Rodar de tools/ depois de rua96_hires.py."""
import json, math, random, shutil, os
import numpy as np
from PIL import Image
from pxl import mix, ramp
import rua6_props as RP, rua96_props as RP96, rua96_world as R96, rua6_art as RA
from hibit import novo, rampa7, px, rect, hl, vl, caixa, veio, elipse
from casa_hibit import poste as tabua_v
from rua_hibit import letras, largura, placa_madeira, miuda, MINI
MINI.update({'B': ('##.', '#.#', '##.', '#.#', '##.'), 'T': ('###', '.#.', '.#.', '.#.', '.#.'), 'C': ('###', '#..', '#..', '#..', '###'), 'D': ('##.', '#.#', '#.#', '#.#', '##.'), 'P': ('##.', '#.#', '##.', '#..', '#..'), 'M': ('#.#', '###', '###', '#.#', '#.#'), '1': ('.#.', '##.', '.#.', '.#.', '###'), '2': ('##.', '..#', '.#.', '#..', '###'), ' ': ('...', '...', '...', '...', '...')})

Z = 3; M = 60
OUT = '../assets/hires/rua96/'; OLD = '../assets/hires/rua/'
META = json.load(open('../assets/street96/props.json'))
DK = (22, 16, 38)
CAM = rampa7(RP96.CAMC); CASE = rampa7(RP96.CASE); ALU = rampa7(RP96.ALU); YEL = rampa7(RP96.YELL); RED = rampa7(RP96.REDC)
BLU = rampa7(RP96.BLUEC); CANV = rampa7(RP96.CANV); WD = rampa7(RA.WOOD); WDD = rampa7(RA.WOODD); IR = rampa7(RA.IRON)
CONC = rampa7(ramp(48, .06, (.34, .44, .56, .66, .78))); TERRA = rampa7(ramp(16, .55, (.26, .36, .46, .56, .66)))
FOLHA = rampa7(ramp(110, .42, (.16, .24, .33, .43, .54))); FOLHA2 = rampa7(ramp(84, .45, (.20, .30, .40, .50, .62)))

def tela(id):
    p = META[id]; c = novo(p['w'] * Z + 2 * M, p['h'] * Z + 2 * M)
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

def espelhar(key, novo_key, off):
    """versão virada: o ponto de apoio (ax) também vira"""
    im = Image.open(OUT + key + '_hi.png'); im.transpose(Image.FLIP_LEFT_RIGHT).save(OUT + novo_key + '_hi.png')
    p = META[novo_key]; ox, oy = off[key]
    off[novo_key] = [int(p['w'] * Z - ox - im.width), oy]

# ------------------------------------------------------------------ peças
def linha(c, x0, y0, x1, y1, R, w=3, k=3):
    """tubo reto com luz do lado de cima/esquerdo"""
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
    for i in range(n + 1):
        t = i / n; x, y = x0 + dx * t, y0 + dy * t
        for j in range(w):
            o = j - (w - 1) / 2
            kk = k + 1 if (o * nx + o * ny) < 0 and j == 0 else k - 1 if j == w - 1 else k
            px(c, round(x + nx * o), round(y + ny * o), R[max(0, min(6, kk))])

def cilindro_h(c, x, y, w, h, R, tampa=True):
    for yy in range(h):
        t = yy / max(1, h - 1)
        k = 5 if t < .18 else 4 if t < .4 else 3 if t < .65 else 2 if t < .85 else 1
        hl(c, x, y + yy, w, R[k])
    if tampa: vl(c, x, y, h, R[0]); vl(c, x + w - 1, y, h, R[0])

def road_case(c, x, y, w, h, R=CASE, rodas=True, rg=None):
    """case de turnê: painel escuro, cantoneiras de alumínio, cantos de esfera, fecho e alça"""
    caixa(c, x, y, w, h, R, face=3)
    for k in range(3, h - 3, 6): hl(c, x + 4, y + k, w - 8, R[2]) if k % 12 == 3 else None         # textura de compensado plastificado
    for yy in (y, y + h - 4):
        rect(c, x, yy, w, 4, ALU[4]); hl(c, x, yy, w, ALU[6]); hl(c, x, yy + 3, w, ALU[2])
    hl(c, x, y + h // 2 - 1, w, ALU[3]); hl(c, x, y + h // 2, w, ALU[5])                              # junta da tampa
    for (cx, cy) in ((x + 2, y + 2), (x + w - 4, y + 2), (x + 2, y + h - 5), (x + w - 4, y + h - 5)):
        rect(c, cx - 2, cy - 2, 6, 6, ALU[3]); px(c, cx - 1, cy - 1, ALU[6]); px(c, cx, cy - 1, ALU[5]); px(c, cx + 2, cy + 2, ALU[1])
    for fx in (x + w // 4, x + 3 * w // 4 - 6):                                                       # fechos borboleta
        rect(c, fx, y + h // 2 - 4, 6, 8, ALU[4]); hl(c, fx, y + h // 2 - 4, 6, ALU[6]); px(c, fx + 2, y + h // 2, ALU[1])
    rect(c, x + w // 2 - 6, y + h // 2 + 5, 12, 3, R[1]); hl(c, x + w // 2 - 6, y + h // 2 + 4, 12, ALU[3])   # alça
    if rodas:
        for wx in (x + 6, x + w - 12):
            rect(c, wx, y + h, 6, 5, (24, 22, 28)); px(c, wx + 1, y + h + 1, (70, 66, 76)); rect(c, wx + 1, y + h - 1, 4, 1, ALU[2])

def etiqueta(c, x, y, w, h, cor=(236, 232, 218), tinta=(30, 30, 40)):
    rect(c, x, y, w, h, cor); hl(c, x, y, w, mix(cor, (255, 255, 255), .5)); hl(c, x, y + h - 1, w, mix(cor, (40, 30, 30), .3))
    for k in range(2, h - 2, 3): hl(c, x + 2, y + k, w - 4 - (k * 3) % 5, tinta)

def camera_corpo(c, x, y, rg, ombro=False):
    """câmera Betacam dos anos 90, lente para a direita: corpo, alça, visor à esquerda, lente com para-sol"""
    W_, H_ = 60, 27
    caixa(c, x, y, W_, H_, CAM, face=3)
    hl(c, x + 2, y + 6, W_ - 4, CAM[2]); hl(c, x + 2, y + 18, W_ - 4, CAM[2])
    rect(c, x + 4, y + 9, 14, 7, CAM[1]); for_ = [px(c, x + 6 + k * 3, y + 12, CAM[4]) for k in range(4)]      # botões
    rect(c, x + 24, y + 9, 18, 6, YEL[3]); hl(c, x + 24, y + 9, 18, YEL[5]); miuda(c, x + 33, y + 10, 'BETA', CAM[1])
    px(c, x + W_ - 6, y + 4, (230, 40, 30)); px(c, x + W_ - 5, y + 4, (255, 120, 100))               # tally vermelho
    # alça de cima
    rect(c, x + 12, y - 9, 36, 3, CAM[3]); hl(c, x + 12, y - 9, 36, CAM[5]); vl(c, x + 12, y - 9, 9, CAM[2]); vl(c, x + 47, y - 9, 9, CAM[1])
    # visor (tubo para trás e para cima)
    cilindro_h(c, x - 15, y - 3, 21, 9, CAM); rect(c, x - 18, y - 4, 4, 11, CAM[1]); px(c, x - 17, y, (120, 160, 200))
    # lente com zoom e para-sol
    cilindro_h(c, x + W_, y + 4, 18, 18, CAM)
    for k in range(3): vl(c, x + W_ + 3 + k * 5, y + 5, 16, CAM[1])                                    # anéis
    rect(c, x + W_ + 18, y + 1, 6, 24, CAM[2]); vl(c, x + W_ + 18, y + 1, 24, CAM[4]); vl(c, x + W_ + 23, y + 1, 24, CAM[0])
    vl(c, x + W_ + 22, y + 6, 14, (70, 110, 170)); vl(c, x + W_ + 21, y + 8, 4, (170, 210, 240))      # vidro
    if ombro: rect(c, x + 6, y + H_, 30, 5, CAM[2]); hl(c, x + 6, y + H_ + 4, 30, CAM[0])            # apoio de ombro
    # bateria atrás
    caixa(c, x - 9, y + 8, 9, 16, rampa7([(40, 40, 46), (60, 60, 68), (80, 80, 90), (104, 104, 114), (130, 130, 140)]), face=3)

# ------------------------------------------------------------------ objetos da gravação
def tripe(off):
    c, ax, ay = tela('tripe_cam_d'); rg = random.Random(1)
    chao(c, ax, ay - 3, 60)
    hy = ay - 72
    for (fx, R, w) in ((ax + 6, ALU, 3), (ax - 54, ALU, 4), (ax + 57, ALU, 4)):                       # pernas (a de trás primeiro, mais escura)
        linha(c, ax, hy, fx, ay - 3, ALU, w=w, k=3 if w == 4 else 2)
        rect(c, fx - 3, ay - 4, 7, 4, (30, 28, 34)); hl(c, fx - 3, ay - 4, 7, (70, 66, 76))           # sapatas
        mx, my = ax + (fx - ax) * .55, hy + (ay - 3 - hy) * .55
        rect(c, round(mx) - 2, round(my) - 2, 5, 5, CAM[2]); px(c, round(mx) - 1, round(my) - 1, CAM[4])  # travas
    linha(c, ax - 30, hy + 36, ax + 30, hy + 36, ALU, w=2, k=2)                                         # aranha do chão
    caixa(c, ax - 12, hy - 9, 24, 12, CAM, face=3)                                                       # cabeça hidráulica
    linha(c, ax - 12, hy - 3, ax - 45, hy + 12, CAM, w=3, k=3); rect(c, ax - 48, hy + 10, 6, 6, CAM[1])  # braço de panorâmica
    camera_corpo(c, ax - 27, hy - 36, rg)
    gravar(c, 'tripe_cam_d', off)

def monitor(off):
    c, ax, ay = tela('monitor_case'); rg = random.Random(2)
    chao(c, ax, ay - 3, 54)
    road_case(c, ax - 48, ay - 54, 96, 48, rg=rg)
    rect(c, ax + 6, ay - 47, 33, 11, YEL[3]); hl(c, ax + 6, ay - 47, 33, YEL[5]); miuda(c, ax + 22, ay - 44, 'VT 1', (30, 26, 30))
    # monitor de tubo cinza com barras de cor
    x, y, w, h = ax - 33, ay - 99, 66, 45
    caixa(c, x, y, w, h, rampa7([(70, 70, 76), (100, 100, 108), (130, 130, 138), (160, 160, 168), (196, 196, 202)]), face=3)
    sx, sy, sw, shh = x + 6, y + 6, w - 12, h - 18
    rect(c, sx - 1, sy - 1, sw + 2, shh + 2, (30, 30, 36))
    barras = [(192, 192, 192), (192, 192, 0), (0, 192, 192), (0, 192, 0), (192, 0, 192), (192, 0, 0), (0, 0, 192)]
    for i in range(sw):
        col = barras[min(6, i * 7 // sw)]
        for j in range(shh):
            cc = col if j < shh * .72 else ((20, 20, 60) if (i * 7 // sw) % 2 else (230, 230, 230))
            px(c, sx + i, sy + j, mix(cc, (16, 16, 30), .25 if j % 2 else .12))                         # linhas de varredura
    for k in range(4): px(c, sx + 2 + k, sy + 1 + k // 2, (255, 255, 255), 120)                        # reflexo do vidro
    for k in range(4): rect(c, x + 8 + k * 7, y + h - 9, 4, 3, (60, 60, 66))                           # botões
    px(c, x + w - 9, y + h - 8, (90, 220, 90))
    vl(c, x + w - 12, y - 12, 12, (40, 40, 46)); px(c, x + w - 13, y - 13, (80, 80, 90))               # antena de vídeo
    gravar(c, 'monitor_case', off)

def pilha(off):
    c, ax, ay = tela('case_pilha'); rg = random.Random(3)
    chao(c, ax, ay - 3, 48)
    road_case(c, ax - 45, ay - 42, 90, 36, rg=rg)
    road_case(c, ax - 39, ay - 75, 78, 33, R=BLU, rodas=False)
    etiqueta(c, ax - 30, ay - 66, 27, 10)
    miuda(c, ax + 18, ay - 66, 'TV', (240, 236, 224)); miuda(c, ax + 18, ay - 59, 'CAM 2', (240, 236, 224))     # estêncil da emissora
    etiqueta(c, ax + 12, ay - 33, 18, 8, (240, 200, 70))
    gravar(c, 'case_pilha', off)

def case_cam(off):
    c, ax, ay = tela('case_camera'); rg = random.Random(4)
    chao(c, ax, ay - 3, 54)
    road_case(c, ax - 51, ay - 45, 102, 39, rg=rg)
    etiqueta(c, ax - 42, ay - 36, 21, 9)
    # câmera de ombro deitada sobre o case, lente para a direita
    camera_corpo(c, ax - 30, ay - 78, rg, ombro=True)
    gravar(c, 'case_camera', off)

def dobravel(off):
    c, ax, ay = tela('cad_dobravel_d'); rg = random.Random(5)
    chao(c, ax, ay - 3, 27)
    LONA = rampa7(ramp(32, .40, (.24, .34, .44, .54, .64)))
    # pernas em X vistas de lado (cadeira de diretor virada para a direita)
    linha(c, ax - 18, ay - 3, ax + 15, ay - 42, WD, w=4, k=3); linha(c, ax + 15, ay - 3, ax - 15, ay - 42, WDD, w=4, k=3)
    px(c, ax - 1, ay - 22, IR[5]); px(c, ax, ay - 22, IR[3])
    rect(c, ax - 21, ay - 45, 42, 5, WD[3]); hl(c, ax - 21, ay - 45, 42, WD[5]); hl(c, ax - 21, ay - 41, 42, WD[1])   # assento
    rect(c, ax - 18, ay - 48, 36, 3, LONA[3]); hl(c, ax - 18, ay - 48, 36, LONA[5])
    # encosto e braço
    tabua_v(c, ax - 21, ay - 81, ay - 42, 5, WD, 3)
    rect(c, ax - 21, ay - 78, 9, 21, LONA[3]); vl(c, ax - 21, ay - 78, 21, LONA[5]); vl(c, ax - 13, ay - 78, 21, LONA[1])
    rect(c, ax - 21, ay - 60, 39, 4, WD[3]); hl(c, ax - 21, ay - 60, 39, WD[5]); vl(c, ax + 15, ay - 60, 18, WD[2])  # braço
    gravar(c, 'cad_dobravel_d', off)

def mic(off):
    c, ax, ay = tela('mic_pedestal')
    chao(c, ax, ay - 3, 18)
    for fx in (ax - 15, ax + 15, ax + 3): linha(c, ax, ay - 15, fx, ay - 2, ALU if fx != ax + 3 else CAM, w=2, k=2)
    for y in range(ay - 108, ay - 14): hl(c, ax - 1, y, 1, ALU[5]); hl(c, ax, y, 1, ALU[3]); hl(c, ax + 1, y, 1, ALU[1])
    rect(c, ax - 2, ay - 66, 5, 4, CAM[2])                                                               # trava de altura
    # microfone com espuma
    rect(c, ax - 2, ay - 114, 5, 8, CAM[3])
    elipse(c, ax, ay - 123, 6, 9, rampa7([(16, 16, 20), (30, 30, 36), (44, 44, 52), (60, 60, 70), (80, 80, 92)]))
    for k in range(6): px(c, ax - 3 + (k * 5) % 7, ay - 129 + k * 2, (90, 90, 104))
    gravar(c, 'mic_pedestal', off)

def boom(off):
    c, ax, ay = tela('mic_boom')
    chao(c, ax, ay - 3, 24)
    for fx in (ax - 18, ax + 18, ax + 3): linha(c, ax, ay - 18, fx, ay - 2, ALU, w=2, k=2)
    for y in range(ay - 132, ay - 16): hl(c, ax - 1, y, 1, ALU[5]); hl(c, ax, y, 1, ALU[3]); hl(c, ax + 1, y, 1, ALU[1])
    rect(c, ax - 3, ay - 135, 7, 6, CAM[2])
    linha(c, ax, ay - 132, ax + 84, ay - 150, ALU, w=2, k=3)                                             # vara
    linha(c, ax, ay - 132, ax - 12, ay - 126, ALU, w=2, k=2); rect(c, ax - 18, ay - 129, 7, 7, CAM[2])   # contrapeso
    # microfone direcional no "gato morto" (protetor de pelo cinza)
    gx, gy = ax + 72, ay - 156
    rg = random.Random(9)
    for y in range(gy - 6, gy + 9):
        for x in range(gx - 6, gx + 33):
            u, v = (x - gx - 13) / 20, (y - gy - 1) / 7.5
            if u * u + v * v > 1 or (u * u + v * v > 0.8 and rg.random() < 0.5): continue
            k = 5 if v < -0.45 else 4 if v < 0 else 3 if v < 0.5 else 2
            if rg.random() < 0.25: k -= 1
            px(c, x, y, rampa7([(70, 66, 70), (100, 96, 100), (130, 126, 128), (160, 156, 156), (190, 186, 184)])[k])
    vl(c, ax + 1, ay - 108, 54, (30, 26, 34))                                                             # cabo do mic descendo
    gravar(c, 'mic_boom', off)

def barreira(off):
    c, ax, ay = tela('barreira'); rg = random.Random(10)
    chao(c, ax, ay - 3, 75)
    x0, x1, y0, y1 = ax - 69, ax + 69, ay - 69, ay - 12
    for (fx, k) in ((x0 + 6, 0), (x1 - 6, 0)):                                                           # pés chatos
        rect(c, fx - 15, ay - 6, 30, 4, ALU[2]); hl(c, fx - 15, ay - 6, 30, ALU[5]); hl(c, fx - 15, ay - 3, 30, ALU[0])
    for (a, b) in ((x0, y0), (x0, y1)): rect(c, x0, b - 1, x1 - x0, 4, ALU[3]); hl(c, x0, b - 1, x1 - x0, ALU[6]); hl(c, x0, b + 2, x1 - x0, ALU[1])
    for x in (x0, x1 - 3): rect(c, x, y0 - 1, 4, ay - 5 - y0, ALU[3]); vl(c, x, y0 - 1, ay - 5 - y0, ALU[6]); vl(c, x + 3, y0 - 1, ay - 5 - y0, ALU[1])
    for x in range(x0 + 9, x1 - 4, 9): vl(c, x, y0 + 3, y1 - y0 - 3, ALU[4]); vl(c, x + 1, y0 + 3, y1 - y0 - 3, ALU[2])
    # placa amarela da produção
    pw = 72; rect(c, ax - pw // 2, ay - 57, pw, 21, YEL[3]); hl(c, ax - pw // 2, ay - 57, pw, YEL[5]); hl(c, ax - pw // 2, ay - 37, pw, YEL[1])
    letras(c, ax, ay - 54, 'GRAVAÇÃO', 15, (30, 26, 30), None, 'anton/Anton-Regular.ttf', espaco=1)
    for k in range(3): px(c, ax - pw // 2 + 2, ay - 52 + k * 5, ALU[2]); px(c, ax + pw // 2 - 3, ay - 52 + k * 5, ALU[2])
    gravar(c, 'barreira', off)

def cabo(off):
    c, ax, ay = tela('cabo_seg'); w = 300
    x0 = ax - 150
    for i in range(w):
        y = ay - 3 + (2 if 102 < i < 198 else 0) + (1 if 30 < i < 72 and (i // 4) % 2 else 0) + round(math.sin(i * 0.05) * 1)
        px(c, x0 + i, y, (54, 50, 60)); px(c, x0 + i, y + 1, (30, 26, 34)); px(c, x0 + i, y + 2, (14, 12, 18))
    for x in (36, 123, 216):                                                                              # fita gaffer amarela
        rect(c, x0 + x, ay - 6, 12, 9, YEL[3]); hl(c, x0 + x, ay - 6, 12, YEL[5]); hl(c, x0 + x, ay + 2, 12, YEL[1]); vl(c, x0 + x + 11, ay - 6, 9, YEL[2])
    gravar(c, 'cabo_seg', off)

def desce(off):
    c, ax, ay = tela('cabo_desce'); x0 = ax - 12
    pts = [(x0 + 6, ay - 45), (x0 + 36, ay - 24), (x0 + 48, ay - 6), (x0 + 99, ay - 3)]
    for (a, b) in zip(pts, pts[1:]):
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1])))
        for i in range(n + 1):
            t = i / n; x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            px(c, round(x), round(y) - 1, (54, 50, 60)); px(c, round(x), round(y), (30, 26, 34)); px(c, round(x), round(y) + 1, (14, 12, 18))
    # protetor de passagem: rampa amarela e preta sobre o cabo
    rx, ry = x0 + 42, ay - 15
    for yy in range(ry, ay - 1):
        t = (yy - ry) / (ay - 1 - ry); half = int(18 + t * 6)
        for xx in range(rx - half + 18, rx + half + 18):
            faixa = ((xx - yy) // 6) % 2
            px(c, xx, yy, (YEL[4] if yy < ry + 3 else YEL[3]) if faixa else (36, 32, 38) if yy > ry + 2 else (60, 56, 64))
    hl(c, rx, ay - 1, 36, YEL[0])
    gravar(c, 'cabo_desce', off)

def banca(off):
    c, ax, ay = tela('banca_tabuleiro'); rg = random.Random(11)
    chao(c, ax, ay - 3, 54)
    for x in (ax - 42, ax + 33):                                                                          # cavaletes em X
        linha(c, x, ay - 48, x + 12, ay - 3, WD, w=3, k=3); linha(c, x + 12, ay - 48, x, ay - 3, WDD, w=3, k=2)
    rect(c, ax - 51, ay - 54, 102, 8, WD[3]); hl(c, ax - 51, ay - 54, 102, WD[5]); hl(c, ax - 51, ay - 47, 102, WD[1]); veio(c, ax - 51, ay - 53, 102, 6, WD, rg, dens=.5)
    for x in range(ax - 51, ax + 51):                                                                     # toalha de renda caindo na borda
        k = (x - ax) % 6
        px(c, x, ay - 55, (240, 236, 222)); px(c, x, ay - 46, (240, 236, 222) if k in (0, 1, 2) else (210, 204, 190))
        if k == 1: px(c, x, ay - 45, (236, 230, 214))
    # tabuleiro de madeira com cocadas brancas e queimadas, pé de moleque
    rect(c, ax - 45, ay - 63, 90, 8, WD[2]); hl(c, ax - 45, ay - 63, 90, WD[4]); hl(c, ax - 45, ay - 56, 90, WD[0])
    doces = [((236, 228, 206), (252, 248, 236)), ((168, 108, 56), (206, 150, 86)), ((236, 228, 206), (252, 248, 236)), ((120, 78, 40), (170, 120, 70)), ((214, 176, 110), (240, 210, 150))]
    for i in range(10):
        bx = ax - 42 + i * 9; b, l = doces[i % 5]
        for yy in range(5):
            hw = 3 + (1 if yy > 0 else 0)
            for xx in range(-hw, hw + 1): px(c, bx + 3 + xx, ay - 68 + yy, l if yy < 2 and xx < 1 else b)
        if i % 5 in (0, 2): px(c, bx + 2, ay - 67, (200, 180, 140)); px(c, bx + 5, ay - 66, (200, 180, 140))
        if i % 5 == 4: px(c, bx + 1, ay - 66, (140, 90, 40)); px(c, bx + 4, ay - 67, (140, 90, 40))
    # guarda-sol pequeno listrado
    vl(c, ax - 1, ay - 105, 42, WD[2]); vl(c, ax, ay - 105, 42, WD[4])
    for i in range(-36, 37):
        drop = abs(i) // 6
        for j in range(4 + (1 if abs(i) < 30 else 0)):
            col = (214, 80, 62) if (i + 36) // 9 % 2 == 0 else (244, 230, 204)
            if j == 0: col = mix(col, (255, 250, 236), .3)
            if j >= 3: col = mix(col, (60, 20, 30), .35)
            px(c, ax + i, ay - 108 + drop + j, col)
    for i in range(-36, 37, 9): px(c, ax + i, ay - 103 + abs(i) // 6, (140, 50, 44))
    gravar(c, 'banca_tabuleiro', off)

# ------------------------------------------------------------------ vasos das fachadas restauradas
def folha_lanca(c, x0, y0, ang, L, R, larg=3, rg=None):
    for i in range(L):
        t = i / L; x = x0 + math.cos(ang) * i; y = y0 - math.sin(ang) * i + (t * t) * L * 0.25
        w = max(1, round(larg * (1 - abs(t - .4) * 1.3)))
        for j in range(w): px(c, round(x) + j, round(y), R[4 if j == 0 else 3 if t < .6 else 2])

def vaso_barro(c, cx, y, w, h, R=TERRA):
    for yy in range(h):
        t = yy / h; hw = int(w / 2 - t * w * 0.14)
        for xx in range(-hw, hw + 1):
            u = (xx + hw) / max(1, 2 * hw)
            px(c, cx + xx, y + yy, R[5] if u < .15 else R[4] if u < .45 else R[3] if u < .75 else R[2])
    rect(c, cx - w // 2 - 2, y - 4, w + 5, 5, R[4]); hl(c, cx - w // 2 - 2, y - 4, w + 5, R[6]); hl(c, cx - w // 2 - 2, y, w + 5, R[1])

def espada(off):
    c, ax, ay = tela('vaso_espada'); rg = random.Random(12)
    chao(c, ax, ay - 3, 27)
    vaso_barro(c, ax, ay - 33, 36, 30)
    for i in range(11):
        x = ax - 12 + i * 2.4 + rg.uniform(-1, 1); h = rg.randint(60, 99); lean = rg.uniform(-0.18, 0.18)
        for k in range(h):
            t = k / h; w = max(1, round(4 * (1 - t * 0.8)))
            xx = x + lean * k
            for j in range(w):
                col = FOLHA[4] if j == 0 else FOLHA[2]
                if (k // 7) % 2 and j > 0: col = FOLHA[3]                                               # faixas da folha
                if j == w - 1 and t < .9: col = (200, 190, 90)                                         # borda amarela
                px(c, round(xx) + j, ay - 36 - k, col)
    gravar(c, 'vaso_espada', off)

def latas(off):
    c, ax, ay = tela('vaso_latas'); rg = random.Random(13)
    chao(c, ax, ay - 3, 54)
    cores = [rampa7(ramp(200, .40, (.30, .40, .50, .60, .70))), rampa7(ramp(4, .55, (.30, .40, .50, .60, .70))), rampa7(ramp(46, .60, (.36, .48, .60, .70, .80)))]
    for (dx, w, h, R, tipo) in ((-36, 21, 27, cores[0], 'samambaia'), (-6, 24, 33, cores[1], 'gerânio'), (24, 21, 24, cores[2], 'boldo')):
        x0 = ax + dx - w // 2; y0 = ay - 3 - h
        for yy in range(h):
            for xx in range(w):
                u = xx / w; px(c, x0 + xx, y0 + yy, R[5] if u < .15 else R[4] if u < .45 else R[3] if u < .78 else R[2])
        for k in (3, h - 6): hl(c, x0, y0 + k, w, R[1])                                                 # frisos da lata
        hl(c, x0, y0, w, R[6])
        cx = ax + dx
        for _ in range(26 if tipo != 'samambaia' else 14):
            a = rg.uniform(0.3, 2.84); L = rg.randint(9, 21)
            folha_lanca(c, cx + rg.randint(-4, 4), y0, a, L, FOLHA2 if tipo == 'boldo' else FOLHA, larg=2 if tipo == 'samambaia' else 4, rg=rg)
        if tipo == 'gerânio':
            for _ in range(6):
                fx, fy = cx + rg.randint(-12, 12), y0 - rg.randint(9, 21)
                for (ddx, ddy) in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)): px(c, fx + ddx, fy + ddy, (226, 60, 70) if ddx or ddy else (250, 200, 120))
    gravar(c, 'vaso_latas', off)

def palmeira(off):
    c, ax, ay = tela('vaso_palmeira'); rg = random.Random(14)
    chao(c, ax, ay - 3, 36)
    caixa(c, ax - 27, ay - 39, 54, 36, CONC, face=3); hl(c, ax - 27, ay - 39, 54, CONC[6])
    rect(c, ax - 24, ay - 39, 48, 3, (70, 50, 36))                                                       # terra
    for _ in range(14): px(c, ax + rg.randint(-25, 24), ay - rg.randint(6, 36), CONC[2])
    # caules finos agrupados, como a palmeira-ráfia
    for i in range(4):
        x = ax - 6 + i * 4; top = ay - 120 - i * 9 - rg.randint(0, 9)
        for y in range(top, ay - 39):
            px(c, x, y, (96, 70, 46)); px(c, x + 1, y, (70, 50, 34))
            if (y - top) % 6 == 0: px(c, x, y, (130, 100, 64))
        for _ in range(9):                                                                               # leque de folhas
            a = rg.uniform(0.15, 2.99); L = rg.randint(18, 33)
            for k in range(L):
                xx = x + math.cos(a) * k; yy = top - math.sin(a) * k + (k / L) ** 2 * 10
                px(c, round(xx), round(yy), FOLHA[4] if k < L * .3 else FOLHA[3])
                if k % 3 == 0 and k > 4:
                    for s in (-1, 1): px(c, round(xx + s), round(yy + 2), FOLHA[2])
    gravar(c, 'vaso_palmeira', off)

# ------------------------------------------------------------------ placas
def ganho_da_luz():
    w0 = R96.build_world96()[0].im.convert('RGBA'); w1 = Image.open('../assets/street96/world.png').convert('RGBA')
    a0 = np.asarray(w0).astype(np.float32)[..., :3] + 1; a1 = np.asarray(w1).astype(np.float32)[..., :3] + 1
    g = np.clip(a1 / a0, 0.4, 1.6)
    return np.repeat(np.repeat(g, Z, 0), Z, 1)

def placas(lay, rg, B):
    wy = lambda n, h: (B[n]['base'] - h) * Z
    CAL = rampa7(RA.CAL)
    # PADARIA: tabuleta de cal recém-pintada com filetes verdes (madeira da fachada é 'verde')
    VDW = rampa7(ramp(150, .32, (.18, .26, .36, .46, .56)))
    sx, sy, pw, ph = (330 + 180 - 28) * Z, wy('padaria', 90), 56 * Z, 13 * Z
    caixa(lay, sx, sy, pw, ph, CAL, face=4)
    for k in (4, 5, ph - 6, ph - 5): hl(lay, sx + 4, sy + k, pw - 8, VDW[3])
    letras(lay, sx + pw // 2, sy + 10, 'PADARIA', 21, VDW[1], CAL[2], 'bitter/Bitter[wght].ttf', 800, espaco=2)
    # BARBEARIA e ASSOCIAÇÃO em tábua pintada nova (pouco desgaste)
    placa_madeira(lay, (118 - 29) * Z, wy('casa_salvia', 84), 58 * Z, 11 * Z, 'BARBEARIA', rampa7(ramp(150, .30, (.14, .22, .30, .38, .46))), (248, 240, 214), 19, 'anton/Anton-Regular.ttf', random.Random(1))
    for k in range(6): vl(lay, (118 - 29) * Z - 9 + (k % 2) * 3, wy('casa_salvia', 84) + 6 + k * 4, 3, (200, 40, 40) if k % 3 == 0 else (240, 240, 240) if k % 3 == 1 else (40, 70, 160))
    placa_madeira(lay, (796 - 36) * Z, wy('azul', 84), 72 * Z, 11 * Z, 'ASSOCIAÇÃO', rampa7(ramp(210, .55, (.16, .25, .34, .43, .52))), (248, 240, 214), 19, 'anton/Anton-Regular.ttf', random.Random(2))
    # azulejo R. DA PAZ
    from rua6_font import width
    x, y, w, h = (690 + 6) * Z, wy('azul', 85), (width('R. DA PAZ') + 6) * Z, 11 * Z
    rect(lay, x, y, w, h, (236, 232, 218)); hl(lay, x, y, w, (252, 250, 240)); vl(lay, x, y, h, (252, 250, 240)); hl(lay, x, y + h - 1, w, (188, 184, 170)); vl(lay, x + w - 1, y, h, (188, 184, 170))
    for k in range(1, w // 30): vl(lay, x + k * w // (w // 30), y, h, (200, 196, 182))
    rect(lay, x + 3, y + 3, w - 6, 3, (46, 74, 130)); rect(lay, x + 3, y + h - 6, w - 6, 3, (46, 74, 130))
    for (cx, cy) in ((x + 6, y + h // 2), (x + w - 7, y + h // 2)):
        for (dx, dy) in ((0, -2), (-2, 0), (2, 0), (0, 2)): px(lay, cx + dx, cy + dy, (46, 74, 130))
    letras(lay, x + w // 2, y + (h - 15) // 2, 'R. DA PAZ', 15, (30, 52, 104), None, 'bitter/Bitter[wght].ttf', 700)
    # plaqueta esmaltada BREAD / PÃO ao lado do arco
    pw = (width('BREAD') + 6) * Z; x = (330 + 287) * Z - pw // 2; y = wy('padaria', 52); h = 22 * Z
    rect(lay, x, y, pw, h, (236, 232, 218)); rect(lay, x + 3, y + 3, pw - 6, h - 6, (46, 92, 140))
    hl(lay, x + 3, y + 3, pw - 6, (96, 142, 188)); hl(lay, x + 3, y + 4, pw - 6, (76, 122, 168)); hl(lay, x + 3, y + h - 4, pw - 6, (30, 64, 104))
    for (cx, cy) in ((x + 6, y + 6), (x + pw - 7, y + 6), (x + 6, y + h - 7), (x + pw - 7, y + h - 7)): px(lay, cx, cy, (200, 200, 200)); px(lay, cx + 1, cy + 1, (120, 120, 130))
    letras(lay, x + pw // 2, y + 10, 'BREAD', 18, (244, 240, 226), (24, 48, 84), 'archivoblack/ArchivoBlack-Regular.ttf', espaco=1)
    hl(lay, x + 12, y + 33, pw - 24, (216, 178, 74)); hl(lay, x + 12, y + 34, pw - 24, (176, 140, 50))
    letras(lay, x + pw // 2, y + 39, 'PÃO', 18, (244, 240, 226), (24, 48, 84), 'archivoblack/ArchivoBlack-Regular.ttf', espaco=1)

def placas_no_mundo():
    rg = random.Random(96)
    _, placed, B = R96.build_world96()
    big = np.asarray(Image.open(OUT + 'world.png').convert('RGBA')).copy()
    lay = novo(big.shape[1], big.shape[0]); placas(lay, rg, B)
    g = ganho_da_luz(); a = lay[..., 3] > 0
    lay[..., :3][a] = np.clip(lay[..., :3][a] * g[a], 0, 255).astype(np.uint8)
    sh = np.zeros(a.shape, bool); sh[6:, 4:] = a[:-6, :-4]; sh &= ~a
    big[..., :3][sh] = (big[..., :3][sh] * 0.72).astype(np.uint8)
    big[a] = lay[a]
    Image.fromarray(big, 'RGBA').save(OUT + 'world.png')
    return B

# ------------------------------------------------------------------ fiação
def fios(B):
    import rua96_build as RB96
    W3, H3 = R96.W * Z, R96.VH * Z
    f = novo(W3, H3)
    scene = json.load(open('../assets/street96/scene_rua96.json'))
    poles = [i for i in scene['inst'] if i['sprite'] == 'poste']
    top_y = lambda i: (R96.yw(i['x']) + i['sy'] - 192 + 9) * Z - 6
    def fio(x0, y0, x1, y1, sag, escuro=True):
        n = int(math.hypot(x1 - x0, y1 - y0) + sag * 4) * 2; prev = None
        for k in range(n + 1):
            t = k / n; x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)
            p = (int(round(x)), int(round(y)))
            if p == prev: continue
            prev = p
            px(f, p[0], p[1], (30, 26, 36) if escuro else (54, 46, 58)); px(f, p[0], p[1] + 1, (44, 38, 52), 170)
    for a, b in zip(poles, poles[1:]):
        for k, o in enumerate((-30, -12, 12, 30)):
            fio(a['x'] * Z + o, top_y(a), b['x'] * Z + o, top_y(b), (5 + (k % 2) * 2 + (b['x'] - a['x']) // 120) * Z, k % 3 != 0)
    wy = lambda n, h: B[n]['base'] - h
    def ramal(p, o, wx, wy_, sag):
        wx, wy_ = wx * Z, wy_ * Z
        fio(p['x'] * Z + o * Z, top_y(p), wx, wy_, sag * Z)
        for yy in range(wy_ - 4, wy_ + 6):
            hw = 3 if (yy - wy_) % 4 < 2 else 4
            for xx in range(wx - hw, wx + hw + 1): px(f, xx, yy, (226, 230, 224) if xx < wx else (176, 182, 180))
        rect(f, wx - 1, wy_ + 6, 3, 5, (90, 86, 92))
    ramal(poles[0], 4, 160, wy('casa_salvia', 98) + 6, 4); ramal(poles[0], -10, 30, wy('casa_salvia', 98) + 4, 3)
    ramal(poles[1], -10, 596, wy('padaria', 100) + 4, 4); ramal(poles[1], 4, 770, wy('azul', 92) + 4, 3)
    ramal(poles[2], -4, 1060, wy('agua', 92) + 4, 4); ramal(poles[2], 10, 1300, wy('rosa', 92) + 2, 5)
    Image.fromarray(f, 'RGBA').save(OUT + 'front.png')

def main():
    off = {}
    old = json.load(open(OLD + 'offsets.json'))
    for k, v in old.items():                                                                             # objetos de 1991, mesmo desenho
        shutil.copy(OLD + k + '_hi.png', OUT + k + '_hi.png'); off[k] = v
    tripe(off); espelhar('tripe_cam_d', 'tripe_cam_e', off)
    monitor(off); pilha(off); case_cam(off)
    dobravel(off); espelhar('cad_dobravel_d', 'cad_dobravel_e', off)
    mic(off); boom(off); barreira(off); cabo(off); desce(off); espelhar('cabo_desce', 'cabo_desce_e', off)
    banca(off); espada(off); latas(off); palmeira(off)
    json.dump(off, open(OUT + 'offsets.json', 'w'))
    B = placas_no_mundo(); fios(B)

if __name__ == '__main__':
    main()
