"""Casa de Seu Raimundo em 1440x810: mesmo cenário e mesma luz de casa_ilustrado.py, ampliado 3x com Scale3x,
linhas afinadas e detalhe por material. Também amplia cada sprite de objeto. Saída em ../assets/hires/casa/."""
import os, json, random
import numpy as np
from PIL import Image
import hires as HR
import casa as K, casa_v2 as V, objlib as O, interior as I, facade as F, estilo as E
import casa_ilustrado as CI

for mod in (F, I, E, K, V, O):
    for k, v in vars(mod).items():
        if isinstance(v, (list, tuple)) and len(v) >= 3 and all(isinstance(c, tuple) and len(c) == 3 for c in v):
            HR.registrar(k, v)
OUT = '../assets/hires/casa/'; os.makedirs(OUT, exist_ok=True)

def main():
    K.draw_rug = CI.tapete_retalhos; K.PISO = CI.piso
    base = K.build_base(); K.frame_room(base); im = base.im
    E.ambient(im, (K.X0 - 12, K.CAP, K.X1 + 12, K.YF + 12), E.AMB_INT, skip=K.VOID)
    sun = CI.sol((K.X0, K.YB + 2, K.X1, K.YF))
    sh = E.cast(CI.instancias(), CI.KX, CI.KY, sun); E.sun_patch(im, sun, sh)
    big = HR.ampliar(im, base.mat, piso_box=(K.X0, K.YB, K.X1, K.YF), seed=21)
    b = big.load(); rg = random.Random(5)
    for _ in range(60):
        fx, fy = rg.choice(sorted(sun)); s = rg.uniform(3, max(4, (fy - K.YB) / CI.KY - 1))
        x, y = int((fx - CI.KX * s) * 3 + rg.randint(0, 2)), int((fy - (CI.KY + 1) * s) * 3 + rg.randint(0, 2))
        if (CI.WB - 40) * 3 < y < K.YF * 3:
            r_, g_, b_, a_ = b[x, y]; b[x, y] = (min(255, r_ + 60), min(255, g_ + 56), min(255, b_ + 40), a_)
    big.save(OUT + 'base.png')
    # sprites: redesenha cada um com o mapa de material e amplia
    for a in K.ASSETS:
        for f in range(a['frames']):
            c = O.new(); d = a['draw']
            if a['id'] == 'chama_casa': O.d_chama(c, *O.AXY, f)
            elif a['id'] == 'vapor_casa': O.d_vapor(c, *O.AXY, f)
            elif a['id'] == 'vela_oratorio': K.d_vela_oratorio(c, *O.AXY, f)
            else: d(c, *O.AXY)
            bb = c.im.getbbox(); key = a['id'] + (f'#{f}' if a['frames'] > 1 else '')
            big = HR.ampliar(c.im.crop(bb), c.mat[bb[1]:bb[3], bb[0]:bb[2]], seed=sum(map(ord, key)) % 997)
            # ambiente frio igual ao do cenário
            arr = np.asarray(big).copy(); arr[..., :3] = np.clip(arr[..., :3] * np.array(E.AMB_INT), 0, 255).astype(np.uint8)
            Image.fromarray(arr, 'RGBA').save(OUT + key.replace('#', '_') + '.png')

if __name__ == '__main__':
    main()
