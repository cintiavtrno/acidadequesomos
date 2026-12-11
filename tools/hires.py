"""Cenário em alta resolução (3x, 1440x810), na escala dos sprites novos.
Passos:
1. gera o cenário de sempre (480x270) com um mapa de materiais: cada pixel guarda de qual rampa veio a cor;
2. amplia 3x com Scale3x (mantém diagonais e curvas sem degrau de 3 px);
3. afina as linhas de 1 px (rejunte, contorno, frestas): na escala nova a linha volta a ter 1 px;
4. desenha o detalhe que a escala pequena não comporta, por material: reboco de cal, tijolo, madeira, cimento queimado.
A luz e as sombras já calculadas continuam, porque o passo 4 só modula o tom que veio da cena."""
import numpy as np
from PIL import Image
import pxl

S = 3
# ---------------------------------------------------------------- mapa de materiais
COR2MAT = {}
def registrar(nome, rampa):
    for c in rampa: COR2MAT[tuple(c)] = nome
MAT_ID = {}
def mid(nome):
    if nome not in MAT_ID: MAT_ID[nome] = len(MAT_ID) + 1
    return MAT_ID[nome]
CUR = ['']
_init, _pset, _paste, _line, _poly = pxl.C.__init__, pxl.C.pset, pxl.C.paste, pxl.C.line, pxl.C.poly
def __init__(s, w, h, fill=(0, 0, 0, 0)):
    _init(s, w, h, fill); s.mat = np.zeros((h, w), np.int16)
def material_da_cor(c):
    c = tuple(c[:3])
    if c in COR2MAT: return COR2MAT[c]
    best, bd = '', 1e9
    for k, n in COR2MAT.items():
        d = (k[0] - c[0]) ** 2 + (k[1] - c[1]) ** 2 + (k[2] - c[2]) ** 2
        if d < bd: best, bd = n, d
    return best if bd < 420 else 'outro'
_cache = {}
def pset(s, x, y, c):
    _pset(s, x, y, c)
    if 0 <= x < s.w and 0 <= y < s.h and len(c) >= 3:
        k = tuple(c[:3])
        if k not in _cache: _cache[k] = mid(CUR[0] or material_da_cor(k))
        s.mat[int(y), int(x)] = _cache[k] if not CUR[0] else mid(CUR[0])
def _raster(s, draw, col):
    before = np.asarray(s.im).copy(); draw(); after = np.asarray(s.im)
    m = (before != after).any(2)
    if m.any():
        k = tuple(col[:3]) if col and len(col) >= 3 else (0, 0, 0)
        if k not in _cache: _cache[k] = mid(material_da_cor(k))
        s.mat[m] = _cache[k]
def line(s, *a):
    col = a[4] if len(a) > 4 else None; _raster(s, lambda: _line(s, *a), col)
def poly(s, pts, col, *a): _raster(s, lambda: _poly(s, pts, col, *a), col)
def paste(s, o, x, y):
    _paste(s, o, x, y)
    if isinstance(o, pxl.C) and hasattr(o, 'mat'):
        a = np.asarray(o.im)[:, :, 3] > 0; x, y = int(x), int(y)
        H, W = o.h, o.w
        ys, xs = np.nonzero(a); ty, tx = ys + y, xs + x
        ok = (tx >= 0) & (tx < s.w) & (ty >= 0) & (ty < s.h)
        s.mat[ty[ok], tx[ok]] = o.mat[ys[ok], xs[ok]]
pxl.C.__init__, pxl.C.pset, pxl.C.paste, pxl.C.line, pxl.C.poly = __init__, pset, paste, line, poly

# ---------------------------------------------------------------- Scale3x
def scale3x(a):
    """Scale3x (AdvMAME3x) em numpy para imagem (H,W,C) ou mapa (H,W)."""
    if a.ndim == 2: a = a[:, :, None]; sq = True
    else: sq = False
    P = np.pad(a, ((1, 1), (1, 1), (0, 0)), mode='edge')
    A, B, C = P[:-2, :-2], P[:-2, 1:-1], P[:-2, 2:]
    D, E, F = P[1:-1, :-2], P[1:-1, 1:-1], P[1:-1, 2:]
    G, H, I = P[2:, :-2], P[2:, 1:-1], P[2:, 2:]
    eq = lambda u, v: (u == v).all(2)
    BH, DF = ~eq(B, H), ~eq(D, F)
    c = BH & DF
    def pick(cond, X): return np.where(cond[:, :, None], X, E)
    E0 = pick(c & eq(D, B), D)
    E1 = pick(c & ((eq(D, B) & ~eq(E, C)) | (eq(B, F) & ~eq(E, A))), B)
    E2 = pick(c & eq(B, F), F)
    E3 = pick(c & ((eq(D, B) & ~eq(E, G)) | (eq(D, H) & ~eq(E, A))), D)
    E4 = E
    E5 = pick(c & ((eq(B, F) & ~eq(E, I)) | (eq(H, F) & ~eq(E, C))), F)
    E6 = pick(c & eq(D, H), D)
    E7 = pick(c & ((eq(D, H) & ~eq(E, I)) | (eq(H, F) & ~eq(E, G))), H)
    E8 = pick(c & eq(H, F), F)
    h, w, ch = a.shape; out = np.zeros((h * 3, w * 3, ch), a.dtype)
    for i, blk in enumerate((E0, E1, E2, E3, E4, E5, E6, E7, E8)):
        out[i // 3::3, i % 3::3] = blk
    return out[:, :, 0] if sq else out

# ---------------------------------------------------------------- linhas finas
def lum(a): return a[..., 0] * 0.3 + a[..., 1] * 0.59 + a[..., 2] * 0.11
def afinar(src, big):
    """Linha escura de 1 px na cena pequena vira linha de 1 px na grande: as duas faixas de fora pegam a cor vizinha."""
    s = src.astype(np.int32); L = lum(s); al = s[..., 3] > 0
    P = np.pad(s, ((1, 1), (1, 1), (0, 0)), mode='edge'); PL = lum(P)
    up, dn, lf, rt = PL[:-2, 1:-1], PL[2:, 1:-1], PL[1:-1, :-2], PL[1:-1, 2:]
    T = 26
    hz = al & (L < up - T) & (L < dn - T)          # linha horizontal (vizinhos de cima e de baixo mais claros)
    vt = al & (L < lf - T) & (L < rt - T)
    out = big.copy()
    for (mask, a, b, ax) in ((hz, P[:-2, 1:-1], P[2:, 1:-1], 0), (vt, P[1:-1, :-2], P[1:-1, 2:], 1)):
        ys, xs = np.nonzero(mask)
        for k in range(3):
            if ax == 0:
                out[ys * 3, xs * 3 + k] = a[ys, xs]; out[ys * 3 + 2, xs * 3 + k] = b[ys, xs]
            else:
                out[ys * 3 + k, xs * 3] = a[ys, xs]; out[ys * 3 + k, xs * 3 + 2] = b[ys, xs]
    return out

# ---------------------------------------------------------------- detalhe por material
def ruido(h, w, escala, seed):
    rg = np.random.default_rng(seed); gh, gw = int(h / escala) + 2, int(w / escala) + 2; g = rg.random((gh, gw))
    ys, xs = np.mgrid[0:h, 0:w] / escala; y0, x0 = ys.astype(int), xs.astype(int); fy, fx = ys - y0, xs - x0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    return (g[y0, x0] * (1 - fx) * (1 - fy) + g[y0, x0 + 1] * fx * (1 - fy) + g[y0 + 1, x0] * (1 - fx) * fy + g[y0 + 1, x0 + 1] * fx * fy)

def modular(img, mask, fator):
    """Multiplica o tom (fator por pixel, ~1) só dentro da máscara."""
    f = np.where(mask, fator, 1.0)[..., None]
    img[..., :3] = np.clip(img[..., :3] * f, 0, 255)

def detalhar(big, mat, seed=1):
    H, W = mat.shape; img = big.astype(np.float32); rg = np.random.default_rng(seed)
    inv = {v: k for k, v in MAT_ID.items()}
    def m(*nomes): return np.isin(mat, [MAT_ID[n] for n in nomes if n in MAT_ID])
    yy, xx = np.mgrid[0:H, 0:W]
    # reboco de cal: grão fino + manchas largas + poros
    cal = m('CAL', 'SACK')
    f = 1 + 0.035 * (ruido(H, W, 2.2, seed) - 0.5) + 0.05 * (ruido(H, W, 18, seed + 1) - 0.5)
    poros = (rg.random((H, W)) < 0.012); f = np.where(poros, 0.93, f)
    modular(img, cal, f)
    # tijolo: cada tijolo com tom próprio e quinas lascadas (a grade de rejunte já veio afinada)
    tij = m('BRICK', 'CLAY', 'TELHA')
    f = 1 + 0.07 * (ruido(H, W, 5, seed + 2) - 0.5) + 0.03 * (ruido(H, W, 1.3, seed + 3) - 0.5)
    modular(img, tij, f)
    # madeira: veio no comprido (horizontal), com nós raros
    mad = m('TIMB', 'WOOD', 'STRAW')
    veio = np.sin(yy * 1.9 + 3.0 * ruido(H, W, 9, seed + 4)) * 0.5 + 0.5
    f = 1 - 0.06 * (veio > 0.82) + 0.03 * (ruido(H, W, 1.5, seed + 5) - 0.5)
    modular(img, mad, f)
    # pedra / ferro: grão
    ped = m('STONE', 'IRON')
    modular(img, ped, 1 + 0.06 * (ruido(H, W, 1.6, seed + 6) - 0.5))
    # pão e cesto: textura de miolo e trama
    pao = m('BREAD')
    modular(img, pao, 1 + 0.08 * (ruido(H, W, 1.4, seed + 7) - 0.5))
    return np.clip(img, 0, 255).astype(np.uint8)

def piso_fino(img, box, seed=3):
    """Cimento queimado em alta: agregado fino (pontinhos claros e escuros) e marcas de desempenadeira finas."""
    x0, y0, x1, y1 = [v * S for v in box]; rg = np.random.default_rng(seed)
    reg = img[y0:y1, x0:x1].astype(np.float32); h, w = reg.shape[:2]
    f = 1 + 0.045 * (ruido(h, w, 1.8, seed) - 0.5) + 0.04 * (ruido(h, w, 7, seed + 1) - 0.5)
    pts = rg.random((h, w)); f = np.where(pts < 0.006, 1.16, np.where(pts > 0.994, 0.84, f))
    reg[..., :3] *= f[..., None]
    img[y0:y1, x0:x1] = np.clip(reg, 0, 255).astype(np.uint8)

def ampliar(canvas_im, mat, piso_box=None, seed=1):
    src = np.asarray(canvas_im.convert('RGBA'))
    big = scale3x(src); mbig = scale3x(mat)
    big = afinar(src, big)
    big = detalhar(big, mbig, seed)
    if piso_box: piso_fino(big, piso_box)
    return Image.fromarray(np.ascontiguousarray(big).copy(), 'RGBA').copy()
