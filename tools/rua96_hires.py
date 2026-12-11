"""Rua de 1996 em 3x (4500x810): o mundo de 1996 (fachadas restauradas e chão) ampliado com Scale3x, linhas afinadas e
detalhe por material, como rua_hires.py faz com 1991; o fundo distante e os sprites antigos também.
Saída em ../assets/hires/rua96/. Rodar de tools/."""
import os, json
import numpy as np
from PIL import Image
import hires as HR
import rua6_art as RA, facade as F, interior as I, estilo as E, rua96_world as R96, rua96_props as RP96
from rua_hires import mat_por_cor

for mod in (F, I, E, RA, R96, RP96):
    for k, v in vars(mod).items():
        if isinstance(v, (list, tuple)) and len(v) >= 3 and all(isinstance(c, tuple) and len(c) == 3 and all(isinstance(t, int) for t in c) for c in v):
            HR.registrar(k, v)
OUT = '../assets/hires/rua96/'; os.makedirs(OUT, exist_ok=True)
SRC = '../assets/street96/'

def main():
    w = Image.open(SRC + 'world.png').convert('RGBA')
    HR.ampliar(w, mat_por_cor(w), seed=96).save(OUT + 'world.png')
    far = Image.open(SRC + 'far.png').convert('RGBA')
    HR.ampliar(far, np.zeros((far.height, far.width), np.int16), seed=97).save(OUT + 'far.png')
    fr = Image.open(SRC + 'front.png').convert('RGBA')
    HR.ampliar(fr, mat_por_cor(fr), seed=98).save(OUT + 'front_old.png')
    meta = json.load(open(SRC + 'props.json')); sheet = Image.open(SRC + 'props.png').convert('RGBA')
    for k, m in meta.items():
        for i, (fx, fy) in enumerate(m['frames']):
            sp = sheet.crop((fx, fy, fx + m['w'], fy + m['h']))
            HR.ampliar(sp, mat_por_cor(sp), seed=i + 7).save(OUT + '%s_%d.png' % (k, i))

if __name__ == '__main__':
    main()
