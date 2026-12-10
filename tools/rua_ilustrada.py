"""Ruas (1991/1994 e 1996) na linguagem ilustrada: sol alto vindo da esquerda, sombra projetada de tudo o que sai
da parede (beiral, cornija, frisos, sacadas, peitoris, lampiões, placas, vasos, samambaias, varal) na fachada e
dentro dos vãos; fachada ao sol um pouco mais quente, sombra fria.
Como funciona: durante a geração (os mesmos geradores de sempre), cada pixel guarda o quanto a peça que o desenhou
sai do plano da parede. Depois, cada pixel saliente projeta sombra nos pixels mais rasos na direção do sol.
Grava assets/street6/world.png e assets/street96/world.png (o resto da rua não muda).
Rodar de tools/: python3 rua_ilustrada.py"""
import sys, functools
import pxl
from pxl import C
import estilo as E

# ---------------------------------------------------------------- canvas com mapa de profundidade
DEPTH = [0]
_init, _pset, _paste, _line, _poly = C.__init__, C.pset, C.paste, C.line, C.poly
def __init__(s, w, h, fill=(0, 0, 0, 0)):
    _init(s, w, h, fill); s.dep = bytearray(w * h)
def pset(s, x, y, c):
    _pset(s, x, y, c)
    if 0 <= x < s.w and 0 <= y < s.h: s.dep[int(y) * s.w + int(x)] = DEPTH[-1]
def _raster(s, draw):
    """line/poly desenham pelo PIL; marca a profundidade nos pixels que mudaram (só no retângulo afetado)."""
    before = s.im.copy(); draw()
    if DEPTH[-1] == 0: return
    from PIL import ImageChops
    bb = ImageChops.difference(before, s.im).getbbox()
    if not bb: return
    a, b = before.load(), s.p
    for y in range(bb[1], bb[3]):
        for x in range(bb[0], bb[2]):
            if a[x, y] != b[x, y]: s.dep[y * s.w + x] = DEPTH[-1]
def line(s, *a): _raster(s, lambda: _line(s, *a))
def poly(s, *a): _raster(s, lambda: _poly(s, *a))
def paste(s, o, x, y):
    _paste(s, o, x, y)
    if isinstance(o, C) and hasattr(o, 'dep'):
        x, y = int(x), int(y); op = o.p
        for yy in range(o.h):
            ty = y + yy
            if not 0 <= ty < s.h: continue
            for xx in range(o.w):
                tx = x + xx
                if 0 <= tx < s.w and op[xx, yy][3] > 0: s.dep[ty * s.w + tx] = o.dep[yy * o.w + xx]
C.__init__, C.pset, C.paste, C.line, C.poly = __init__, pset, paste, line, poly

def com_profundidade(fn, d):
    @functools.wraps(fn)
    def w(*a, **k):
        DEPTH.append(d)
        try: return fn(*a, **k)
        finally: DEPTH.pop()
    return w

import facade as F
import street as ST
import rua6_world as RW
import rua6_art as RA

SALIENCIA = {   # px que cada peça sai da parede
    'roof': 6, 'cornice': 4, 'string_course': 2, 'ashlar': 1, 'plinth': 1, 'frame': 1, 'lintel': 2, 'sill': 2, 'window_grade': 2,
    'lampiao': 5, 'placa_pintada': 2, 'azulejo_placa': 1, 'gaiola': 5, 'vasos_peitoril': 4, 'samambaia_pendurada': 6,
    'trepadeira': 2, 'cartaz': 1, 'cloth': 4,
}
def instrumentar(mods):
    for name, d in SALIENCIA.items():
        orig = None
        for m in (F, ST, RW, RA) + tuple(mods):
            if hasattr(m, name): orig = orig or getattr(m, name)
        if orig is None: continue
        wrapped = com_profundidade(orig, d)
        for m in (F, ST, RW, RA) + tuple(mods):
            if getattr(m, name, None) is orig: setattr(m, name, wrapped)
    # sacada: a porta fica no fundo; laje, cachorros e guarda-corpo saem 6 px
    orig_bd = F.balcony_door
    def balcony_door(c, xc, slab_y, w, dh, trim, wood, rng, lights=True):
        DEPTH.append(0)
        try: orig_bd(c, xc, slab_y, w, dh, trim, wood, rng, lights)
        finally: DEPTH.pop()
        sw = w + 14; sx = xc - sw // 2; ferro = set(F.IRON)
        for y in range(slab_y - 25, slab_y + 7):
            for x in range(sx, sx + sw):
                if not (0 <= x < c.w and 0 <= y < c.h): continue
                if y >= slab_y or c.p[x, y][:3] in ferro: c.dep[y * c.w + x] = 6
    for m in (F, ST, RW, RA) + tuple(mods):
        if getattr(m, 'balcony_door', None) is orig_bd: m.balcony_door = balcony_door

# ---------------------------------------------------------------- luz
SOL = (1.0, 1.25)           # por 1 px de saliência, a sombra anda 1 px à direita e 1,25 px para baixo
LIT = (1.04, 1.00, 0.93)
SHADE = (0.74, 0.78, 0.93)
def iluminar(world, y_chao):
    w, h = world.w, world.h; px = world.p; dep = world.dep
    sombra = bytearray(w * h)
    for y in range(h):
        for x in range(w):
            d = dep[y * w + x]
            if not d or px[x, y][3] == 0: continue
            for k in range(1, d + 1):
                tx, ty = x + int(round(k * SOL[0])), y + int(round(k * SOL[1]))
                if 0 <= tx < w and 0 <= ty < h and ty < y_chao(tx) and dep[ty * w + tx] < d - k + 1: sombra[ty * w + tx] = 1
    for y in range(h):
        for x in range(w):
            if px[x, y][3] == 0: continue
            E.gain(px, x, y, SHADE if sombra[y * w + x] else LIT)

def rua91():
    instrumentar([])
    world, placed, B = RW.build_world()
    iluminar(world, RW.yw)
    world.save('../assets/street6/world.png')
    return world

def rua96():
    import rua96_world as R96
    instrumentar([R96])
    world, placed, B = R96.build_world96()
    iluminar(world, R96.yw)
    world.save('../assets/street96/world.png')
    return world

if __name__ == '__main__':
    qual = sys.argv[1] if len(sys.argv) > 1 else 'ambas'
    if qual in ('91', 'ambas'): rua91()
    if qual in ('96', 'ambas'): rua96()
