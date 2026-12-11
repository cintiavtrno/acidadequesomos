"""Padaria de 1991 em 1440x810 (escala dos sprites novos). Mesmo cenário de interior_ilustrado.py, mesma luz,
mesmas posições; cada pixel vira 3x3 com Scale3x, linhas finas afinadas e detalhe por material.
Saída: ../assets/hires/bakery_interior_base.png e prop_*.png (posições do layout.json multiplicadas por 3)."""
import os, json, random
import numpy as np
from PIL import Image
import hires as HR                   # precisa vir antes dos geradores (instrumenta o canvas)
import interior as I
import estilo as E
import facade as F
import interior_ilustrado as IL

for mod in (F, I, E):
    for k, v in vars(mod).items():
        if isinstance(v, (list, tuple)) and len(v) >= 3 and all(isinstance(c, tuple) and len(c) == 3 for c in v):
            HR.registrar(k, v)
OUT = '../assets/hires/'; os.makedirs(OUT, exist_ok=True)

def main():
    I.PISO = IL.piso
    rng = random.Random(7)
    base = I.build_base(); I.frame_room(base); im = base.im
    IL.cal_escorrida(im, rng)
    E.ambient(im, (I.X0 - 12, I.CAP, I.X1 + 12, I.YF + 12), E.AMB_INT, skip=I.VOID)
    IL.brasa(im)
    px = im.load()
    for y in range(I.YB + 5, I.fy(3.3)):
        for x in range(I.X0, 252):
            if px[x, y][:3] != I.VOID: E.toward(px, x, y, (150, 130, 120), 0.35); E.gain(px, x, y, (0.80, 0.81, 0.90))
    # piso marcado como material próprio (cimento)
    base.mat[I.YB:I.YF, I.X0:I.X1] = np.where(base.mat[I.YB:I.YF, I.X0:I.X1] > 0, HR.mid('PISO'), 0)
    # props com mapa de material (mesmo código de interior.build_props, sem gravar)
    L = json.load(open('../assets/layout.json'))
    props = []
    def add(name, c, b):
        bb = c.im.getbbox(); props.append(dict(name=name, im=c.im.crop(bb), mat=c.mat[bb[1]:bb[3], bb[0]:bb[2]], x=bb[0], y=bb[1], base=b))
    cc, info = I.prop_counter(); add('counter', cc, info['base'])
    tA = (312, I.fy(3.9)); tB = (376, I.fy(5.0))
    def seat(name, view, x, y, flip=False):
        c = I.new(); I.chair(c, x, y, view, flip); add(name, c, y)
    seat('chair_a_back', 'front', tA[0], tA[1] - 8); seat('chair_b_back', 'front', tB[0], tB[1] - 8)
    add('table_a', I.prop_table(tA[0], tA[1]), tA[1] + 1); add('table_b', I.prop_table(tB[0], tB[1], cloth=True), tB[1] + 1)
    seat('chair_a_l', 'side', tA[0] - 19, tA[1] + 4, False); seat('chair_a_r', 'side', tA[0] + 19, tA[1] + 4, True)
    seat('chair_b_l', 'side', tB[0] - 19, tB[1] + 4, False); seat('chair_b_f', 'back', tB[0], tB[1] + 17)
    ca, ia = I.prop_aparador(); add('aparador', ca, ia['base'])
    # mesma luz do sol que interior_ilustrado aplica (sombra dos móveis e objetos tocados pelo sol)
    sun = E.window_sun(IL.WIN, I.YB, IL.KX, IL.KY, (I.X0, I.YB + 14, I.X1, I.YF), mull_h=(15, 16))
    sh = E.cast(props, IL.KX, IL.KY, sun); E.sun_patch(im, sun, sh)
    for y in range(I.YB + 13, I.YB + 16):
        for x in range(218, 308): E.toward(px, x, y, (255, 200, 130), 0.10)
    E.light_props(props, IL.KX, IL.KY, sun, sh)
    big = HR.ampliar(im, base.mat, piso_box=(I.X0, I.YB, I.X1, I.YF), seed=11)
    # poeira no ar em 1 px na escala grande (mais fina que antes)
    b = big.load(); rg = random.Random(5)
    for _ in range(70):
        fx, fy = rg.choice(sorted(sun)); s = rg.uniform(3, max(4, (fy - I.YB) / IL.KY - 1))
        x, y = int((fx - IL.KX * s) * 3 + rg.randint(0, 2)), int((fy - (IL.KY + 1) * s) * 3 + rg.randint(0, 2))
        if (I.YB - 26) * 3 < y < I.YF * 3:
            r_, g_, b_, a_ = b[x, y]; b[x, y] = (min(255, r_ + 60), min(255, g_ + 56), min(255, b_ + 40), a_)
    big.save(OUT + 'bakery_interior_base.png')
    lay = {'scale': 3, 'props': []}
    for p in props:
        pb = HR.ampliar(p['im'], p['mat'], seed=hash(p['name']) % 1000)
        pb.save(OUT + 'prop_%s.png' % p['name'])
        lay['props'].append(dict(name=p['name'], x=p['x'] * 3, y=p['y'] * 3, base=p['base'] * 3))
    json.dump(lay, open(OUT + 'layout_hires.json', 'w'), indent=1)
    # comparação: original ampliado sem tratamento x alta resolução
    comp = big.copy()
    for p in sorted(lay['props'], key=lambda q: q['base']): comp.alpha_composite(Image.open(OUT + 'prop_%s.png' % p['name']), (p['x'], p['y']))
    comp.save('/home/claude/v/hires_comp.png')
    print('materiais:', HR.MAT_ID)

if __name__ == '__main__':
    main()
