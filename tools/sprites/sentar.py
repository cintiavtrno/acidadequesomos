"""Poses sentadas redesenhadas (sem girar pedaços):
de lado: tronco, braço e mão originais até a altura do colo; a coxa é desenhada na horizontal com as cores do
próprio material (luz de cima, sombra embaixo, vinco do tecido, joelho arredondado); a canela original desce do
joelho até o chão. Na Vó, a saia cobre a coxa e cai do joelho.
de frente: a coxa encurta (aponta para a câmera), o colo recebe luz e os joelhos ficam marcados."""
from PIL import Image
import colorsys

def lum(c): return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
def rampa(im, box):
    px = [im.getpixel((x, y)) for x in range(box[0], box[2]) for y in range(box[1], box[3])]
    px = sorted([p[:3] for p in px if p[3] == 255], key=lum)
    n = len(px); q = [px[int(n * f)] for f in (0.12, 0.38, 0.64, 0.88)]
    return q
def mix(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
OUT = (34, 22, 30)

P = {   # corte (fim do colo), espessura da coxa, x do quadril, comprimento da coxa, até onde vai o tecido, canela (linhas), x do centro da canela
    'lia':      dict(corte=66, T=10, hx=14, L=18, pano=('shorts', 8), canela=(78, 100), ccx=14, rp=(10, 58, 20, 68), rs=(9, 80, 18, 90)),
    'raimundo': dict(corte=77, T=11, hx=14, L=27, pano=('calca', 99), canela=(94, 124), ccx=15, rp=(9, 80, 20, 110), rs=(9, 56, 16, 70)),
    'aurea':    dict(corte=80, T=12, hx=14, L=27, pano=('saia', 99), canela=(108, 116), ccx=15, rp=(5, 84, 20, 94), rs=(14, 98, 22, 106), queda=24, avental=(22, 88, 28, 96)),
    'bia':      dict(corte=66, T=10, hx=14, L=18, pano=('shorts', 8), canela=(78, 106), ccx=14, rp=(10, 58, 20, 68), rs=(9, 81, 18, 93)),
    'bela':     dict(corte=87, T=12, hx=14, L=27, pano=('saia', 106), canela=(117, 128), ccx=15, rp=(5, 91, 20, 101), rs=(14, 105, 22, 115), queda=24, avental=(22, 95, 28, 103)),
    'junior':   dict(corte=66, T=10, hx=14, L=18, pano=('shorts', 8), canela=(78, 100), ccx=14, rp=(10, 58, 20, 68), rs=(9, 80, 18, 90)),
    'cicera':   dict(corte=80, T=12, hx=14, L=27, pano=('saia', 105), canela=(106, 116), ccx=15, rp=(5, 84, 20, 94), rs=(14, 98, 22, 106), queda=24, avental=(22, 88, 28, 96)),
    'davi':     dict(corte=77, T=11, hx=19, L=27, pano=('calca', 99), canela=(94, 124), ccx=20, rp=(14, 80, 25, 110), rs=(14, 56, 21, 70)),
    # derivados: Zefa tem 6 px a mais no alto (nó do torço); Zé tem 5 px a mais de cada lado (aba do chapéu)
    'zefa':     dict(corte=86, T=12, hx=14, L=27, pano=('saia', 105), canela=(114, 122), ccx=15, rp=(5, 90, 20, 100), rs=(14, 104, 22, 112), queda=24, avental=(22, 94, 28, 102)),
    'ze':       dict(corte=77, T=11, hx=19, L=27, pano=('calca', 99), canela=(94, 124), ccx=20, rp=(14, 80, 25, 110), rs=(14, 56, 21, 70)),
}

import json as _json, os as _os
for _w, _d in (_json.load(open(_os.path.join(_os.path.dirname(__file__), 'extra_novos.json'))) if _os.path.exists(_os.path.join(_os.path.dirname(__file__), 'extra_novos.json')) else {}).items():
    _p = dict(_d['P']); _p['pano'] = tuple(_p['pano']); _p['canela'] = tuple(_p['canela'])
    for _k in ('rp', 'rs', 'avental'):
        if _k in _p: _p[_k] = tuple(_p[_k])
    P[_w] = _p

def coxa_px(t, rp):
    """Tom da coxa na linha t (0 = topo, 1 = base): luz de cima."""
    return rp[3] if t < 0.18 else rp[2] if t < 0.5 else rp[1] if t < 0.8 else rp[0]

def rampa6(r):
    return [mix(r[0], OUT, 0.35)] + list(r) + [mix(r[3], (255, 240, 214), 0.28)]

def capsula(o, x0, y0, x1, y1, r0, r1, rampa, ocupado, dobras=0, patela=False):
    """Membro como cápsula que afina (r0 no começo, r1 no fim), sombreado como volume com luz de cima/esquerda."""
    import math
    dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L; nx, ny = -uy, ux
    xs = range(int(min(x0, x1) - max(r0, r1) - 1), int(max(x0, x1) + max(r0, r1) + 2))
    ys = range(int(min(y0, y1) - max(r0, r1) - 1), int(max(y0, y1) + max(r0, r1) + 2))
    dentro = {}
    for y in ys:
        for x in xs:
            px, py = x + 0.5 - x0, y + 0.5 - y0
            t = max(0, min(1, (px * ux + py * uy) / L)); r = r0 + (r1 - r0) * t
            if patela: r += 1.2 * max(0, 1 - abs(t - 0.93) / 0.08)
            cx, cy = x0 + ux * L * t, y0 + uy * L * t
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
            if d <= r: dentro[(x, y)] = ((x + 0.5 - cx) * nx + (y + 0.5 - cy) * ny) / r   # -1 (lado da luz) .. 1
    for (x, y), s_ in dentro.items():
        if (x, y) in ocupado or not (0 <= x < o.size[0] and 0 <= y < o.size[1]): continue
        borda = any((x + a, y + b) not in dentro for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        k = 5 if s_ < -0.62 else 4 if s_ < -0.2 else 3 if s_ < 0.25 else 2 if s_ < 0.6 else 1
        if borda: k = 0 if s_ > -0.3 else 2
        o.putpixel((x, y), (*rampa[k], 255))
    # vincos: linhas curtas na diagonal saindo do quadril
    for i in range(dobras):
        f0 = 0.18 + 0.22 * i
        for j in range(4):
            t = f0 + j * 0.035; x = int(x0 + ux * L * t + nx * (1 - j) * 0.9); y = int(y0 + uy * L * t + ny * (1 - j) * 0.9)
            if (x, y) in dentro and (x, y) not in ocupado: o.putpixel((x, y), (*rampa[1], 255))
    return dentro

def sentar_lado(im, who):
    p = P[who]; W, H = im.size; c0, T, hx, L = p['corte'], p['T'], p['hx'], p['L']
    if p.get('sino'):                                                   # saia larga de baiana: o sino da saia avança sobre os joelhos
        d = p['sino']; hs = p['queda'] - 4 + p['canela'][1] - p['canela'][0]; Hn = c0 + hs; ini = c0 - 8
        # a saia inteira, do quadril ao chão, encolhe na altura (a pessoa sentou) e inclina para a frente aos poucos,
        # sem degrau: cada linha anda um pouco mais que a de cima
        saia = im.crop((0, ini, W, H)).resize((W, Hn - ini), Image.NEAREST)
        out = Image.new('RGBA', (W + d, Hn), (0, 0, 0, 0)); out.alpha_composite(im.crop((0, 0, W, ini)), (0, 0))
        for yy in range(saia.height):
            k = min(1, yy / max(1, (c0 + 4 - ini))); dx = round(d * k)
            out.alpha_composite(saia.crop((0, yy, W, yy + 1)), (dx, ini + yy))
        return out
    rp = rampa6(rampa(im, p['rp'])); rs = rampa6(rampa(im, p['rs']))
    kx = hx + L; cy = c0 - T / 2 - 0.5
    canela = im.crop((0, p['canela'][0], W, p['canela'][1]))
    dxs = int(kx - 3 - p['ccx']); top_can = int(cy + 1) if not p.get('queda') else c0 + p['queda'] - 4
    Wn = max(W, kx + 8, W + dxs + 2); out = Image.new('RGBA', (Wn, H), (0, 0, 0, 0))
    out.alpha_composite(canela, (dxs, top_can))                       # canela original, descendo do joelho
    tronco = im.crop((0, 0, W, c0)); out.alpha_composite(tronco, (0, 0))
    ocup = {(x, y) for x in range(W) for y in range(c0) if tronco.getpixel((x, y))[3] and not (y > c0 - T - 1 and x > hx + 2 and tronco.getpixel((x, y))[:3] in ())}
    pano, ate = p['pano']
    if pano == 'shorts':
        capsula(out, hx, cy, kx, cy + 0.5, T / 2, T / 2 - 1.6, rs, ocup, patela=True)            # coxa de pele
        capsula(out, hx, cy, hx + ate, cy, T / 2 + 0.6, T / 2 + 0.2, rp, ocup, dobras=1)          # bermuda por cima
    elif pano == 'calca':
        capsula(out, hx, cy, kx, cy + 0.5, T / 2, T / 2 - 1.0, rp, ocup, dobras=2, patela=True)
    else:                                                                                         # saia: coxa + tecido caindo do joelho
        capsula(out, hx, cy, kx, cy + 0.5, T / 2 + 1.2, T / 2 + 0.4, rp, ocup, dobras=1, patela=True)
        ra = rampa6(rampa(im, p['avental'])); o = out.load()
        for x in range(26, kx - 3):                                         # avental deitado sobre o colo
            for y in range(int(cy - T / 2 - 1), int(cy - T / 2 + 3)):
                if (x, y) in ocup or not o[x, y][3]: continue
                k = 5 if y == int(cy - T / 2 - 1) + 1 else 4 if y < int(cy - T / 2 + 2) else 2
                if x == kx - 4: k = 1
                o[x, y] = (*ra[k], 255)
        q = p['queda']
        for j in range(q):
            x0 = int(kx - 7 - j * 0.2); x1 = int(kx + 1 + j * 0.2)
            for x in range(x0, x1 + 1):
                y = c0 + j - 1
                if (x, y) in ocup: continue
                t = (x - x0) / max(1, x1 - x0)
                k = 4 if t < 0.25 else 3 if t < 0.55 else 2 if t < 0.85 else 1
                if (x - x0) % 4 == 2 and j > 1: k = max(1, k - 1)                 # pregas verticais
                if j == q - 1 or x == x1: k = 0
                o[x, y] = (*rp[k], 255)
    bb = out.getbbox(); return out.crop((0, 0, max(bb[2], W), H))

def sentar_frente(im, who, d=None):
    p = P[who]; W, H = im.size
    if p.get('sino'):                                                   # saia larga: a saia inteira encolhe por igual, sem emenda no joelho
        c0 = p['corte']; ini = c0 - 8; Hn = c0 + p['queda'] - 4 + p['canela'][1] - p['canela'][0]
        out = Image.new('RGBA', (W, Hn), (0, 0, 0, 0)); out.alpha_composite(im.crop((0, 0, W, ini)), (0, 0))
        out.alpha_composite(im.crop((0, ini, W, H)).resize((W, Hn - ini), Image.NEAREST), (0, ini)); return out
    g = P[who]['g'] if 'g' in P[who] else {'lia': 60, 'raimundo': 70, 'aurea': 74, 'zefa': 80, 'ze': 70, 'bia': 60, 'bela': 81, 'junior': 60, 'tonho': 70, 'cicera': 74, 'davi': 70}[who]; j = P[who]['j'] if 'j' in P[who] else {'lia': 80, 'raimundo': 94, 'aurea': 94, 'zefa': 100, 'ze': 94, 'bia': 80, 'bela': 101, 'junior': 80, 'tonho': 94, 'cicera': 94, 'davi': 94}[who]
    k = max(3, round((j - g) * 0.24))
    coxa = im.crop((0, g, W, j)).resize((W, k), Image.NEAREST)
    nh = g + k + (H - j); out = Image.new('RGBA', (W, nh), (0, 0, 0, 0))
    out.alpha_composite(im.crop((0, 0, W, g)), (0, 0)); out.alpha_composite(im.crop((0, j, W, H)), (0, g + k)); out.alpha_composite(coxa, (0, g))
    o = out.load()
    for x in range(W):                                                                   # colo iluminado e sombra sob os joelhos
        if o[x, g][3]: r_, g_, b_, a = o[x, g]; o[x, g] = (min(255, int(r_ * 1.18)), min(255, int(g_ * 1.14)), min(255, int(b_ * 1.06)), a)
        yy = g + k
        if yy < nh and o[x, yy][3]: r_, g_, b_, a = o[x, yy]; o[x, yy] = (int(r_ * .72), int(g_ * .72), int(b_ * .8), a)
    return out
