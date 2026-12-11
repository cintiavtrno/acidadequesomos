"""Padaria na linguagem ilustrada: ladrilho hidráulico, sol da manhã pela janela com sombra projetada,
ambiente frio, brasa no forno. Mesma arquitetura, mesmos objetos, mesmas posições (layout.json não muda).
Grava assets/bakery_interior_base.png e assets/prop_*.png. Rodar de tools/: python3 interior_ilustrado.py"""
import random, json
from PIL import Image
import interior as I
import estilo as E

KX, KY = 0.55, 1.15                    # raio do sol: por 1 px de altura, +0,55 px em x e +1,15 px em profundidade
WIN = (238, I.YB - 70, 36, 41)         # vão da janela do quintal (mesmos números de interior.build_base)
PISO_COLS = [(220, 202, 170), (170, 88, 62), (60, 84, 100), (150, 128, 110), (228, 186, 110)]

def piso_ladrilho(c, rng):
    """1996: ladrilho hidráulico (a padaria reformada para a vitrine)."""
    E.ladrilho(c, (I.X0, I.YB, I.X1, I.YF), PISO_COLS, rng, wear=(I.VW // 2 - 40, I.VW // 2 + 30, I.YF - 64, I.YF, I.VW // 2 - 6))
    c.shade(I.X0, I.YB, 6, I.YF - I.YB, I.SH1); c.shade(I.X1 - 6, I.YB, 6, I.YF - I.YB, I.SH1)
    c.shade(I.X0, I.YB, I.X1 - I.X0, 2, I.SH3); c.shade(I.X0, I.YB + 2, I.X1 - I.X0, 3, I.SH2)

def piso(c, rng):
    """1991: cimento queimado verde."""
    E.cimento_queimado(c, (I.X0, I.YB, I.X1, I.YF), rng, E.VERDE, gasto_x=I.VW // 2 - 6, refl=(240, 272))
    c.shade(I.X0, I.YB, 6, I.YF - I.YB, I.SH1); c.shade(I.X1 - 6, I.YB, 6, I.YF - I.YB, I.SH1)
    c.shade(I.X0, I.YB, 2, I.YF - I.YB, I.SH2); c.shade(I.X1 - 2, I.YB, 2, I.YF - I.YB, I.SH2)
    c.shade(I.X0, I.YB, I.X1 - I.X0, 2, I.SH3); c.shade(I.X0, I.YB + 2, I.X1 - I.X0, 3, I.SH2)
    c.rect(I.X0, I.YF, I.X1 - I.X0, 12, I.VOID + (255,))

def cal_escorrida(im, rng):
    px = im.load()
    for x in range(I.X0 + 2, I.X1 - 2):
        if rng.random() < 0.10 and abs(x - 160) > 40:
            for j in range(rng.randint(4, 16)):
                y = I.YT + 9 + j
                if px[x, y][:3] != I.VOID and px[x, y][2] > 150: E.gain(px, x, y, (0.93, 0.93, 0.97))

def brasa(im):
    E.glow(im, 162, I.YB + 6, ((15, 3, 0.18), (9, 2, 0.28)))          # só a boca do forno e a soleira de pedra
    px = im.load()
    for (x, y, col) in [(152, 136, (255, 150, 60)), (158, 137, (255, 196, 90)), (163, 136, (230, 90, 40)), (168, 137, (255, 170, 70)),
                        (173, 136, (240, 110, 48)), (160, 135, (200, 70, 40)), (166, 135, (255, 210, 120))]:
        px[x, y] = (*col, 255)

def main(ano=1991):
    I.PISO = piso if ano == 1991 else piso_ladrilho
    rng = random.Random(7)
    base = I.build_base(); I.frame_room(base); im = base.im
    cal_escorrida(im, rng)
    E.ambient(im, (I.X0 - 12, I.CAP, I.X1 + 12, I.YF + 12), E.AMB_INT, skip=I.VOID)
    brasa(im)
    px = im.load()                                        # atrás do balcão: piso na sombra do balcão, padrão mais calmo (lê melhor pelo vidro da vitrine)
    for y in range(I.YB + 5, I.fy(3.3)):
        for x in range(I.X0, 252):
            if px[x, y][:3] != I.VOID: E.toward(px, x, y, (150, 130, 120), 0.35); E.gain(px, x, y, (0.80, 0.81, 0.90))
    I.build_props()                                       # regrava os props originais para ler com posição
    L = json.load(open('../assets/layout.json'))
    props = [dict(name=p['name'], x=p['x'], y=p['y'], base=p['base'], im=Image.open('../assets/prop_%s.png' % p['name']).convert('RGBA')) for p in L['props']]
    sun = E.window_sun(WIN, I.YB, KX, KY, (I.X0, I.YB + 14, I.X1, I.YF), mull_h=(15, 16))
    sh = E.cast(props, KX, KY, sun)
    E.sun_patch(im, sun, sh)
    px = im.load()                                        # luz rebatida no piso logo à frente da bancada
    for y in range(I.YB + 13, I.YB + 16):
        for x in range(218, 308): E.toward(px, x, y, (255, 200, 130), 0.10)
    E.light_props(props, KX, KY, sun, sh)
    for _ in range(26):                                   # poeira no ar, só sobre parede e piso (não cobre objeto)
        fx, fy = rng.choice(sorted(sun)); s = rng.randint(3, max(4, int((fy - I.YB) / KY) - 1))
        x, y = int(fx - KX * s), int(fy - (KY + 1) * s)
        if I.YB - 26 < y < I.YF and not any(p['x'] <= x < p['x'] + p['im'].width and p['y'] <= y < p['y'] + p['im'].height for p in props):
            E.toward(px, x, y, (255, 244, 210), 0.55)
    if ano != 1991:                                       # versão de 1996: só o cenário-base, em arquivo próprio
        im.save('../assets/bakery_interior_base_1996.png'); return
    im.save('../assets/bakery_interior_base.png')
    for p in props: p['im'].save('../assets/prop_%s.png' % p['name'])
    comp = im.copy()
    for p in sorted(props, key=lambda p: p['base']): comp.alpha_composite(p['im'], (p['x'], p['y']))
    comp.save('../preview/interior_raw.png'); comp.resize((I.VW * 2, I.VH * 2), Image.NEAREST).save('../preview/interior_x2.png')

if __name__ == '__main__':
    import sys
    main(1996 if '1996' in sys.argv else 1991)
