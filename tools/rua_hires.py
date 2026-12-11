"""Rua de 1991 em 3x (3390x810): o mundo (fachadas e chão, já com a luz de rua_ilustrada.py) ampliado com Scale3x,
linhas afinadas e detalhe por material; o fundo distante e os sprites antigos também, para servir de base de comparação.
Saída em ../assets/hires/rua/. Rodar de tools/."""
import os, json
import numpy as np
from PIL import Image
import hires as HR
import rua6_art as RA, facade as F, interior as I, estilo as E, pxl

for mod in (F, I, E, RA):
    for k, v in vars(mod).items():
        if isinstance(v, (list, tuple)) and len(v) >= 3 and all(isinstance(c, tuple) and len(c) == 3 for c in v):
            HR.registrar(k, v)
OUT = '../assets/hires/rua/'; os.makedirs(OUT, exist_ok=True)
SRC = '../assets/street6/'

def mat_por_cor(im):
    a = np.asarray(im.convert('RGBA')); m = np.zeros(a.shape[:2], np.int16)
    flat = a[..., :3].reshape(-1, 3); alpha = a[..., 3].reshape(-1)
    cores, inv = np.unique(flat, axis=0, return_inverse=True)
    pal = np.array(list(HR.COR2MAT.keys()), dtype=np.int32); nomes = list(HR.COR2MAT.values())
    ids = []
    for c in cores.astype(np.int32):
        d = ((pal - c) ** 2).sum(1); j = d.argmin()
        ids.append(HR.mid(nomes[j]) if d[j] < 1600 else HR.mid('outro'))
    ids = np.array(ids, np.int16)[inv.reshape(-1)]
    ids[alpha == 0] = 0
    return ids.reshape(a.shape[:2])

def main():
    w = Image.open(SRC + 'world.png').convert('RGBA')
    HR.ampliar(w, mat_por_cor(w), seed=61).save(OUT + 'world.png')
    far = Image.open('../assets/street_far.png').convert('RGBA')
    HR.ampliar(far, np.zeros((far.height, far.width), np.int16), seed=62).save(OUT + 'far.png')
    meta = json.load(open(SRC + 'props.json')); sheet = Image.open(SRC + 'props.png').convert('RGBA')
    for k, m in meta.items():
        for i, (fx, fy) in enumerate(m['frames']):
            sp = sheet.crop((fx, fy, fx + m['w'], fy + m['h']))
            HR.ampliar(sp, mat_por_cor(sp), seed=i + 7).save(OUT + '%s_%d.png' % (k, i))

if __name__ == '__main__':
    main()
