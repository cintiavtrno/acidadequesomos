"""Gera as animações (parada, andando, sentada) a partir das 4 poses de cada personagem, sem redesenhar:
- parada: respiração (ombros e cabeça sobem 1 px);
- andando de frente, de costas e 3/4: as pernas se separam no vão central; uma levanta enquanto a outra apoia,
  o corpo sobe 1 px na passagem e a barra da roupa balança;
- andando de lado: a perna gira no quadril (passo para frente e para trás), com uma cópia mais escura fazendo a perna de trás;
- sentada de frente/costas: a coxa encurta (vista de frente ela aponta para a câmera);
- sentada de lado: a coxa gira para a horizontal e a canela desce do joelho.
Saída: folha.png + folha.json (quadros por personagem, direção e animação)."""
import json, os
import sentar as SN
from PIL import Image, ImageEnhance

D = 'limpo/'
# y do gancho (onde as pernas se separam), do joelho e da barra da roupa; x do vão entre as pernas (vista de frente)
MARCAS = {
    'lia':      dict(gancho=66, joelho=82, barra=72, peito=40),
    'aurea':    dict(gancho=76, joelho=98, barra=96, peito=48, saia=True),
    'raimundo': dict(gancho=75, joelho=99, barra=75, peito=46),
    'zefa':     dict(gancho=82, joelho=104, barra=102, peito=54, saia=True),
    'ze':       dict(gancho=75, joelho=99, barra=75, peito=46),
    'bia':      dict(gancho=66, joelho=83, barra=72, peito=40),
    'junior':   dict(gancho=66, joelho=82, barra=72, peito=40),
    'cicera':   dict(gancho=76, joelho=98, barra=105, peito=48, saia=True),
    'bela':     dict(gancho=83, joelho=105, barra=103, peito=55, saia=True),
}

ACAO = {}
for _w, _d in json.load(open('extra_novos.json')).items(): MARCAS[_w] = _d['M']; ACAO[_w] = _d.get('acao', 0)

# Uniformização do elenco: mesmo tratamento de cor, luz e contorno para todos, com a Lia como referência.
# Nada é redesenhado: cada pixel continua no lugar e com o seu tom; muda o peso da cor, a luz e o contorno.
#  1. contorno: pixels quase pretos (as folhas novas vêm com contorno preto; os moradores têm contorno colorido)
#     viram a cor do vizinho escurecida, puxada para o roxo frio das sombras. Cabelo preto vira castanho-violeta escuro.
#  2. saturação (p90, que ignora o contorno) e contraste de luz (desvio da luminância) escalados até os da Lia.
#  3. luz ambiente igual para todos: sombras puxadas para um roxo frio, luzes altas para um creme quente.
#  4. luz vinda do alto à esquerda: o corpo clareia um pouco em cima e escurece um pouco embaixo.
import numpy as _np
_SOMBRA = _np.array([52, 38, 72]) / 255; _LUZ = _np.array([255, 238, 205]) / 255
def _lum(rgb): return rgb @ _np.array([.299, .587, .114])
def _contorno(a):
    rgb = a[..., :3]; al = a[..., 3] > 0; L = _lum(rgb); esc = al & (L < 0.10)
    if not esc.any(): return a
    H, W = L.shape; out = rgb.copy(); ok = al & ~esc
    soma = _np.zeros_like(rgb); n = _np.zeros((H, W))
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if not (dy or dx): continue
            sh = _np.roll(_np.roll(rgb * ok[..., None], dy, 0), dx, 1); sn = _np.roll(_np.roll(ok, dy, 0), dx, 1)
            soma += sh; n += sn
    viz = soma / _np.maximum(n, 1)[..., None]
    borda = esc & (n > 0); miolo = esc & (n == 0)
    out[borda] = viz[borda] * 0.42 * 0.7 + _SOMBRA * 0.55 * 0.3            # contorno colorido: vizinho escuro, tingido de roxo
    out[miolo] = rgb[miolo] * 0.4 + _SOMBRA * 0.6 * 0.95                 # massa preta (cabelo, sapato): escuro com cor
    b = a.copy(); b[..., :3] = out; return b
_ACH = {}
def _est(who):
    a = _contorno(_np.asarray(Image.open(f'{D}{who}_front.png').convert('RGBA')).astype(float) / 255)
    m = a[..., 3] > 0; rgb = a[m][:, :3]; mx = rgb.max(1); mn = rgb.min(1)
    s = _np.where(mx > 0, (mx - mn) / _np.maximum(mx, 1e-6), 0); L = _lum(rgb)
    return _np.percentile(s, 90), L.std(), L.mean()
def _medidas(who):
    if who not in _ACH:
        s0, c0, _ = _est('lia'); s, c, lm = _est(who)
        _ACH[who] = (min(1.35, max(0.6, s0 / max(1e-6, s))), min(1.3, max(0.6, c0 / max(1e-6, c))), lm)
    return _ACH[who]
def _graduar(im, who):
    fs, fc, lm = _medidas(who)
    a = _contorno(_np.asarray(im).astype(float) / 255); al = a[..., 3] > 0; rgb = a[..., :3]
    L = _lum(rgb)[..., None]
    rgb = L + (rgb - L) * fs                                                     # saturação
    L2 = lm + (L - lm) * fc; rgb = rgb + (L2 - L)                                # contraste de luz
    L = _lum(rgb)[..., None]
    ws = _np.clip((0.38 - L) / 0.38, 0, 1) * 0.16; wl = _np.clip((L - 0.68) / 0.32, 0, 1) * 0.08
    rgb = rgb * (1 - ws) + _SOMBRA * L / 0.38 * ws * 1.0 + 0 * ws                 # sombra: mesma tinta fria para todos
    rgb = rgb * (1 - wl) + _LUZ * wl                                             # luz alta: mesmo creme quente
    ys, xs = _np.nonzero(al)
    if len(ys):
        H, W = al.shape; yy = (_np.arange(H)[:, None] - ys.min()) / max(1, ys.max() - ys.min()); xx = (_np.arange(W)[None, :] - xs.min()) / max(1, xs.max() - xs.min())
        g = 1 + 0.045 * (0.45 - yy) + 0.02 * (0.5 - xx)                          # luz do alto à esquerda
        rgb = rgb * g[..., None]
    a[..., :3] = _np.clip(rgb, 0, 1); return Image.fromarray((a * 255).round().astype(_np.uint8), 'RGBA')
# Acabamento de pixel art, depois da cor: as folhas vieram de origens diferentes (desenhadas, derivadas, reduzidas
# de imagens grandes) e por isso umas têm ruído e degradê de pintura e outras têm blocos limpos. Para todos:
#  a) limpeza de ruído: pixel solto cujo tom é quase igual ao do grupo em volta vira a cor do grupo. Detalhe de verdade
#     (olho, botão, brilho) tem contraste alto com o vizinho e fica;
#  b) paleta própria de cada personagem, a mesma em todas as vistas e quadros, com o mesmo número de cores para todos
#     (rampas de sombra iguais em quantidade de degraus), sem pontilhado;
#  c) contorno de 1 pixel em toda a silhueta, na cor do próprio pixel escurecida e puxada para o roxo das sombras.
NCORES = 40
_PAL = {}
def _limpar(a):
    rgb = a[..., :3]; al = a[..., 3] > 0; H, W = al.shape; out = rgb.copy()
    for y in range(1, H - 1):
        for x in range(1, W - 1):
            if not al[y, x]: continue
            viz = [(y + dy, x + dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy or dx) and al[y + dy, x + dx]]
            if len(viz) < 7: continue
            c = rgb[y, x]
            iguais = sum(1 for p in viz if _np.abs(rgb[p] - c).sum() < 0.02)
            if iguais >= 2: continue                                             # já faz parte de um grupo
            cs = _np.array([rgb[p] for p in viz]); med = _np.median(cs, 0)
            perto = _np.abs(cs - med).sum(1) < 0.10
            if perto.sum() >= 5 and abs(_lum(c) - _lum(med)) < 0.09 and _np.abs(c - med).sum() < 0.22:
                out[y, x] = cs[perto].mean(0)
    b = a.copy(); b[..., :3] = out; return b
def _paleta(who):
    if who not in _PAL:
        partes = [_limpar(_np.asarray(_graduar(Image.open(f'{D}{who}_{v}.png').convert('RGBA'), who)).astype(float) / 255) for v in ('front', '34', 'side', 'back')]
        px = _np.concatenate([p[p[..., 3] > 0][:, :3] for p in partes])
        tira = Image.fromarray((px[None] * 255).round().astype(_np.uint8), 'RGB')
        _PAL[who] = tira.quantize(colors=NCORES, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    return _PAL[who]
def _contorno_fino(a):
    al = a[..., 3] > 0; H, W = al.shape; pad = _np.pad(al, 1)
    borda = al & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
    rgb = a[..., :3]; L = _lum(rgb)[..., None]
    esc = rgb * 0.55 * 0.75 + _SOMBRA * 0.6 * 0.25
    rgb = _np.where((borda[..., None]) & (L > 0.16), esc, rgb)
    b = a.copy(); b[..., :3] = rgb; return b
def achatar(im, who):
    a = _limpar(_np.asarray(_graduar(im, who)).astype(float) / 255)
    al = a[..., 3] > 0
    q = Image.fromarray((a[..., :3] * 255).round().astype(_np.uint8), 'RGB').quantize(palette=_paleta(who), dither=Image.Dither.NONE).convert('RGB')
    a[..., :3] = _np.asarray(q).astype(float) / 255
    a = _contorno_fino(a); a[~al] = 0
    return Image.fromarray((a * 255).round().astype(_np.uint8), 'RGBA')
def img(who, v): return achatar(Image.open(f'{D}{who}_{v}.png').convert('RGBA'), who)
def vazio(im): return Image.new('RGBA', im.size, (0, 0, 0, 0))

def vao(im, y0):
    """Coluna do vão entre as pernas: a mais transparente abaixo do gancho, perto do centro."""
    a = im.getchannel('A'); W, H = im.size; best = (-1, W // 2)
    for x in range(W // 2 - 5, W // 2 + 6):
        n = sum(1 for y in range(y0, H) if a.getpixel((x, y)) == 0)
        best = max(best, (n, x))
    return best[1]

def respirar(im, m):
    """Quadro 2 da respiração: da cabeça ao peito sobe 1 px."""
    W, H = im.size; out = im.copy(); k = m['peito']
    out.paste(Image.new('RGBA', (W, k), (0, 0, 0, 0)), (0, 0))
    out.alpha_composite(im.crop((0, 1, W, k + 1)), (0, 0))
    return out

def andar_frente(im, m, n=6):
    """6 quadros de frente/costas. A perna que sai do chão dobra o joelho: a canela encolhe e o pé sobe até ~1/9 da
    perna; a outra fica plantada e o corpo desce quando as duas tocam. O tronco balança 1 px para o lado da perna de
    apoio, e o pé de apoio desliza para trás no quadro (para cima na tela) enquanto o corpo avança, para o pé não patinar."""
    import math
    W0, H = im.size; P = 2; base = Image.new('RGBA', (W0 + 2 * P, H + 2), (0, 0, 0, 0)); base.alpha_composite(im, (P, 0)); im = base
    W = im.width; y0 = m['barra'] if m.get('saia') else m['gancho']; cx = vao(im, y0)
    L = H - y0; A = max(4, round(L * (0.32 if m.get('saia') else 0.2)))
    tronco = im.crop((0, 0, W, y0)); pernas = im.crop((0, y0, W, H + 2))
    esq = pernas.copy(); dirp = pernas.copy()
    esq.paste(Image.new('RGBA', (W - cx, pernas.height), (0, 0, 0, 0)), (cx, 0))
    dirp.paste(Image.new('RGBA', (cx, pernas.height), (0, 0, 0, 0)), (0, 0))
    joelho = max(1, min(L - 2, (m['joelho'] - y0) if not m.get('saia') else 0))
    def dobrar(perna, lift):
        if lift <= 0: return perna
        out = Image.new('RGBA', perna.size, (0, 0, 0, 0))
        out.alpha_composite(perna.crop((0, 0, perna.width, joelho)), (0, 0))
        canela = perna.crop((0, joelho, perna.width, L))
        nh = max(2, canela.height - lift)
        out.alpha_composite(canela.resize((perna.width, nh), Image.NEAREST), (0, joelho))
        return out
    quadros = []
    for f in range(n):
        th = 2 * math.pi * f / n; s = math.sin(th)
        le = round(max(0, s) * A); ld = round(max(0, -s) * A)
        bob = -1 if abs(s) > 0.7 else 0
        lado = 1 if s < 0 else -1 if s > 0 else 0                        # tronco pende para a perna de apoio
        out = Image.new('RGBA', im.size, (0, 0, 0, 0))
        # pé de apoio recua 1 px no meio do apoio (o chão "passa" por baixo)
        ae = 1 if ld and ld >= A - 1 else 0; ad = 1 if le and le >= A - 1 else 0
        out.alpha_composite(dobrar(esq, le), (0, y0 + bob - ae if le else y0 - ae))
        out.alpha_composite(dobrar(dirp, ld), (0, y0 + bob - ad if ld else y0 - ad))
        t = tronco
        if m.get('saia') and lado:
            k = max(0, y0 - 12); t = tronco.copy(); t.paste(Image.new('RGBA', (W, y0 - k), (0, 0, 0, 0)), (0, k))
            t.alpha_composite(tronco.crop((0, k, W, y0)), (-lado, k))
        out.alpha_composite(t, (lado if abs(s) > 0.7 else 0, bob))
        if bob: out.alpha_composite(pernas.crop((0, 0, W, 1)), (lado if abs(s) > 0.7 else 0, y0 - 1))
        quadros.append(out)
    return quadros

PASSO = {}
def andar_lado(im, m, n=6, who=None):
    """Perna gira no quadril (ou na barra da saia). A cópia escurecida é a perna de trás.
    A tela ganha 20 px de cada lado para o pé não ser cortado no passo largo, e o deslocamento real do pé
    vira o passo em pixels que o jogo usa para trocar de quadro (sem patinar)."""
    import math
    P = 20; W0, H = im.size; base = Image.new('RGBA', (W0 + 2 * P, H), (0, 0, 0, 0)); base.alpha_composite(im, (P, 0)); im = base
    W = im.width; y0 = max(m['barra'], m['gancho'])
    a = im.getchannel('A'); xs = [x for x in range(W) if a.getpixel((x, y0 + 2))]; px = (xs[0] + xs[-1]) // 2 if xs else W // 2
    tronco = im.crop((0, 0, W, y0)); perna = im.crop((0, y0, W, H))
    if m.get('perna1'):                                       # vista de lado com as duas pernas abertas: fica só a da frente
        yb, xm, yp, xp = m['perna1']; pp = perna.load()            # bermuda inteira; da barra até yp só a coluna da perna; abaixo, só o pé da frente
        for yy in range(perna.height):
            if y0 + yy < yb: continue
            lim = xm if y0 + yy < yp else xp
            for xx in range(perna.width):
                if xx - P > lim: pp[xx, yy] = (0, 0, 0, 0)
            xx = P + lim                                          # contorno escuro onde a perna foi recortada
            if yb <= y0 + yy < yp and pp[xx, yy][3]: r, g_, b_, _ = pp[xx - 1, yy]; pp[xx, yy] = (int(r * .45), int(g_ * .4), int(b_ * .45), 255)
    tras_base = ImageEnhance.Brightness(perna).enhance(0.72)
    amp = 24 if m.get('saia') else 21
    L = H - y0
    if who: PASSO[who] = round(2 * L * math.sin(math.radians(amp)) / (n / 2), 1)
    quadros = []
    for f in range(n):
        th = amp * math.cos(2 * math.pi * f / n)
        out = vazio(im); bob = -1 if abs(th) < amp * 0.6 else 0
        def girar(p, ang):
            c = Image.new('RGBA', (W, H), (0, 0, 0, 0)); c.alpha_composite(p, (0, y0))
            return c.rotate(ang, resample=Image.NEAREST, center=(px, y0))
        out.alpha_composite(girar(tras_base, -th))
        out.alpha_composite(girar(perna, th))
        out.alpha_composite(tronco, (0, bob))
        if m.get('saia'):                                     # a barra da saia acompanha um pouco a perna da frente
            k = max(0, y0 - 10); faixa = tronco.crop((0, k, W, y0))
            limpa = Image.new('RGBA', (W, y0 - k), (0, 0, 0, 0)); out.paste(limpa, (0, k + bob))
            out.alpha_composite(faixa, (int(round(th / 8)), k + bob))
        quadros.append(out)
    return quadros

def sentar_frente(im, m):
    W, H = im.size; g, j = m['gancho'], m['joelho']
    coxa = im.crop((0, g, W, j)); canela = im.crop((0, j, W, H))
    kc = max(2, round((j - g) * 0.30))
    coxa = coxa.resize((W, kc), Image.NEAREST)
    nh = g + kc + (H - j); out = Image.new('RGBA', (W, H), (0, 0, 0, 0)); off = H - nh
    out.alpha_composite(im.crop((0, 0, W, g)), (0, off)); out.alpha_composite(coxa, (0, off + g)); out.alpha_composite(canela, (0, off + g + kc))
    return out, H - nh                                     # quanto o corpo desceu

def sentar_lado(im, m):
    """Vista de lado (olhando para a direita): coxa na horizontal, canela descendo do joelho."""
    W, H = im.size; g, j = m['gancho'], m['joelho']
    a = im.getchannel('A'); xs = [x for x in range(W) if a.getpixel((x, g + 2))]; px = (xs[0] + xs[-1]) // 2
    coxa = im.crop((0, g - 3, W, j)); canela = im.crop((0, j, W, H))
    L = j - g; Wn = W + L + 4
    out = Image.new('RGBA', (Wn, H), (0, 0, 0, 0))
    c = Image.new('RGBA', (Wn, H), (0, 0, 0, 0)); c.alpha_composite(coxa, (0, g - 3))
    c = c.rotate(90, resample=Image.NEAREST, center=(px, g))          # coxa aponta para a frente
    base = H - (H - j) - 0                                            # topo da canela fica na altura do quadril
    out.alpha_composite(canela, (L - 2, g + 2))                       # canela desce do joelho (que agora está à frente)
    out.alpha_composite(c)
    out.alpha_composite(im.crop((0, 0, W, g)), (0, 0))
    bb = out.getbbox(); return out.crop((0, 0, Wn, max(bb[3], H))), (H - j) - 2

ORIG_W = {}; SIDE_W = {}
def gerar():
    folha = {}; imgs = []
    for who, m in MARCAS.items():
        V = {v: img(who, v) for v in ('front', 'back', 'side', '34')}
        ORIG_W[who] = V['front'].width; SIDE_W[who] = V['side'].width
        flip = lambda im: im.transpose(Image.FLIP_LEFT_RIGHT)
        anim = {}
        dirs = {'down': V['front'], 'up': V['back'], 'right': V['side'], 'left': flip(V['side']),
                'down_left': V['34'], 'down_right': flip(V['34']), 'up_left': V['back'], 'up_right': V['back']}
        for d, im in dirs.items():
            anim[f'idle/{d}'] = [im, respirar(im, m)]
            if d in ('right', 'left'):
                w = andar_lado(V['side'], m, who=who); anim[f'walk/{d}'] = w if d == 'right' else [flip(q) for q in w]
            else:
                anim[f'walk/{d}'] = andar_frente(im, m)
        if ACAO.get(who):
            fr = [achatar(Image.open(f'{D}{who}_acao_{k}.png').convert('RGBA'), who) for k in range(ACAO[who])]
            anim['acao/right'] = fr; anim['acao/left'] = [q.transpose(Image.FLIP_LEFT_RIGHT) for q in fr]
        s = SN.sentar_frente(V['front'], who); anim['sit/down'] = [s, respirar(s, m)]
        sb = SN.sentar_frente(V['back'], who); anim['sit/up'] = [sb]
        sl = SN.sentar_lado(V['side'], who); anim['sit/right'] = [sl, respirar(sl, m)]; anim['sit/left'] = [flip(sl), flip(respirar(sl, m))]
        folha[who] = anim
    # monta a folha: uma linha por (personagem, animação)
    rows = []; maxw = 0
    for who, anim in folha.items():
        for k, fr in anim.items():
            rows.append((who, k, fr)); maxw = max(maxw, sum(f.width + 2 for f in fr))
    LIM = 16000; cols_ = []; y = 0; col = 0; pos = []
    for who, k, fr in rows:
        hh = max(f.height for f in fr)
        if y + hh > LIM: col += 1; y = 0
        pos.append((col, y)); y += hh + 2
    ncol = col + 1; H = LIM
    sheet = Image.new('RGBA', (maxw * ncol, H), (0, 0, 0, 0)); meta = {}
    for (who, k, fr), (col, y) in zip(rows, pos):
        x = col * maxw; lst = []
        for f in fr:
            bb = f.getbbox(); c = f.crop(bb)
            cxf = SIDE_W[who] / 2 if k == 'sit/right' else (f.width - SIDE_W[who] / 2 if k == 'sit/left' else f.width / 2)
            ax = cxf - bb[0]; ay = bb[3] - bb[1]            # âncora: centro do corpo, sola do pé
            if k.startswith('acao/'): ay = f.height - bb[1]                     # quadro de ação: base comum (o pulo sai do chão)
            sheet.alpha_composite(c, (x, y)); lst.append([x, y, c.width, c.height, round(ax, 1), ay]); x += c.width + 2
        meta.setdefault(who, {})[k] = lst
    meta['_passo'] = PASSO
    sheet.save('folha.png'); json.dump(meta, open('folha.json', 'w'))
    return sheet, meta

if __name__ == '__main__':
    s, m = gerar(); print(s.size, {w: len(a) for w, a in m.items()})
