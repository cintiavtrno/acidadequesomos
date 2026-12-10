"""Personagens v2 (dez. 2026), aplicado por cima do mesmo esqueleto, das mesmas poses e das mesmas paletas:
1. proporções: pernas, tronco e braços mais longos, cabeça menor (figura mais alta, menos "cabeçuda");
2. detalhe: sobrancelha, sombra do nariz, lábio, brilho no olho, costura onde o material muda, brilho no cabelo;
3. agrupamentos: limpeza de pixel solto e contorno colorido (selout) no lugar da linha preta uniforme;
4. sombreamento: 6 tons por material (sombra funda fria + 4 originais + luz quente) e oclusão nas sobreposições.
Uso: import estilo_v2 antes de gerar as folhas; frame() passa a desenhar no estilo novo."""
import math
import numpy as np
from PIL import Image
import render as RD
import rig
import pipeline as PL
import rig_npc, rig_npc2      # registram medidas e paletas antes das proporções

# ------------------------------------------------------------------ 1. proporções
K_LEG, K_TORSO, K_ARM, K_HEAD = 1.09, 1.06, 1.07, 0.88
_FEITO = set()
def proporcoes():
    for who, S in rig.SPEC.items():
        if who in _FEITO: continue
        _FEITO.add(who)
        dl = (S['thigh'] + S['shin']) * (K_LEG - 1)
        S['thigh'] *= K_LEG; S['shin'] *= K_LEG; S['pelvis_h'] += dl
        S['sh_y'] *= K_TORSO; S['neck_y'] *= K_TORSO; S['torso_len'] = S.get('torso_len', 0.38) * K_TORSO
        S['arm1'] *= K_ARM; S['arm2'] *= K_ARM
        S['stride'] = S.get('stride', 0.45) * 1.04

CABECA = ('head', 'hair', 'hat', 'pencil')
def cabeca_menor(prims, info):
    """Encolhe a cabeça e tudo o que vai nela (cabelo, chapéu, lápis, brincos) em torno do centro da cabeça,
    descendo o centro para o queixo continuar no pescoço. O pescoço (cone do grupo 'head') não encolhe."""
    c = np.asarray(info['head'], float); up = info['Rhw'] @ np.array([0, 1.0, 0])
    cn = c - up * info['ry'] * (1 - K_HEAD) * 0.8
    for p in prims:
        if p.grp not in CABECA: continue
        if p.grp == 'head' and p.kind == 'cone' and float(np.linalg.norm(p.o)) < 1e-9: continue
        p.o = cn + (p.o - c) * K_HEAD; p.s = p.s * K_HEAD
        if p.kind == 'cone' and float(np.linalg.norm(p.o - cn)) < 1e-9: pass
    # cones do cabelo/chapéu desenhados com origem zero (coords de mundo nos parâmetros) precisam ir junto
    for p in prims:
        if p.grp in ('hair', 'hat', 'pencil') and p.kind == 'cone' and float(np.linalg.norm(p.o - (cn + (np.zeros(3) - c) * K_HEAD))) < 1e-9:
            pass
    info = dict(info, head=cn, rx=info['rx'] * K_HEAD, ry=info['ry'] * K_HEAD, rz=info['rz'] * K_HEAD)
    return prims, info

# ------------------------------------------------------------------ 4. rampa de 6 tons
def mix(a, b, t): return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))
def ramp6(r):
    r = [tuple(c) for c in r]
    deep = mix(r[0], (34, 24, 58), 0.38)                     # sombra funda puxando para o violeta
    hi = mix(r[-1], (255, 242, 214), 0.34)                   # luz quente
    return [deep] + r[:4] + [hi]
THR6 = (0.47, 0.57, 0.69, 0.83, 0.95)

def render6(prims, mats, D, cell=(RD.CW, RD.CH)):
    """Mesmo traçado de raios de render.render; muda a quantização (6 tons) e guarda material e tom por pixel."""
    W, H = cell; SS = RD.SS; PPM = RD.PPM; AX, AY = RD.AX, RD.AY
    n = W * H * SS * SS
    uu = (np.arange(W * SS) + 0.5) / SS; vv = (np.arange(H * SS) + 0.5) / SS
    U, V = np.meshgrid(uu, vv)
    x = (U - AX) / PPM; y0 = (AY - V) / PPM; Zs = 1.6
    O = np.stack([x.ravel(), (y0 + D / PPM * Zs).ravel(), np.full(n, Zs)], 1)
    d = np.array([0.0, -D / PPM, -1.0]); dn = d / np.linalg.norm(d)
    t = np.zeros(n); active = np.ones(n, bool); hit = np.zeros(n, bool)
    for _ in range(70):
        idx = np.nonzero(active)[0]
        if not len(idx): break
        P = O[idx] + dn * t[idx, None]; dist = RD._scene_sd(prims, P); h = dist < 0.0025
        hit[idx[h]] = True; active[idx[h]] = False
        t[idx] += np.where(h, 0, dist * 0.85); active[idx[t[idx] > 4.0]] = False
    hi = np.nonzero(hit)[0]
    res = dict(mask=np.zeros((H, W), bool), depth=np.full((H, W), 9.0), grp=np.full((H, W), '', object), arr=np.zeros((H, W, 4), np.uint8),
               mid=np.full((H, W), -1), tone=np.full((H, W), -1), mats=mats, loc=None)
    if not len(hi): return res
    P = O[hi] + dn * t[hi, None]
    owner = np.stack([p.sd(P) for p in prims], 0).argmin(0)
    eps = 0.004
    g = np.stack([RD._scene_sd(prims, P + np.array(e) * eps) - RD._scene_sd(prims, P - np.array(e) * eps) for e in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], 1)
    nrm = g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)
    lam = np.clip(nrm @ RD.LIGHT, 0, 1)
    rim = np.clip(nrm @ np.array([0.78, 0.30, -0.55]), 0, 1)          # contraluz fraca do lado oposto: separa a figura do fundo
    inten = 0.38 + 0.62 * lam + 0.10 * rim ** 2
    mid = np.zeros(len(hi), int)
    for k, p in enumerate(prims):
        sel = owner == k
        if not sel.any(): continue
        q = p.local(P[sel]); mid[sel] = p.mat(q) if callable(p.mat) else p.mat
        if p.tex is not None: inten[sel] = p.tex(q, inten[sel], mid[sel])
        elif p.grp != 'head':                                            # dobras de tecido: vincos alongados no sentido da peça
            roupa = np.isin(mid[sel], (2, 3, 4)) if p.grp not in ('hat', 'hair') else np.zeros(sel.sum(), bool)
            if roupa.any():
                h = rig._h3(q / np.array([1.0, 3.2, 1.0]), 0.030, seed=7)
                inten[sel] = np.where(roupa & (h > 0.80), inten[sel] - 0.14, np.where(roupa & (h < 0.10), inten[sel] + 0.06, inten[sel]))
    grp = np.array([p.grp for p in prims])[owner]
    ys, xs = np.divmod(hi, W * SS); pix = (ys // SS) * W + xs // SS
    best_t = np.full(W * H, 9.0); best_i = np.full(W * H, -1); cnt = np.zeros(W * H, int); np.add.at(cnt, pix, 1)
    for i in np.argsort(-t[hi]):
        pp = pix[i]
        if t[hi[i]] < best_t[pp]: best_t[pp] = t[hi[i]]; best_i[pp] = i
    cov = cnt >= 2
    res['mask'] = cov.reshape(H, W); res['depth'] = best_t.reshape(H, W)
    for pp in np.nonzero(cov)[0]:
        i = best_i[pp]; yy, xx = divmod(pp, W)
        I = inten[i]; b = int(np.searchsorted(THR6, I))
        res['mid'][yy, xx] = mid[i]; res['tone'][yy, xx] = b; res['grp'][yy, xx] = grp[i]
    return res

# ------------------------------------------------------------------ 3. limpeza e contorno + 2. detalhes
OUTC = np.array(RD.OUT, float)
def colorir(res, rmp):
    H, W = res['mask'].shape; arr = np.zeros((H, W, 4), np.uint8)
    for y in range(H):
        for x in range(W):
            if res['mask'][y, x]: arr[y, x] = (*rmp[res['mid'][y, x]][res['tone'][y, x]], 255)
    return arr

def limpar(res):
    """Pixel de tom isolado (vizinhos do mesmo material com outro tom igual entre si) assume o tom dos vizinhos."""
    m, mid, tone = res['mask'], res['mid'], res['tone']; H, W = m.shape; t2 = tone.copy()
    for y in range(1, H - 1):
        for x in range(1, W - 1):
            if not m[y, x]: continue
            nb = [(y + dy, x + dx) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
            if all(m[a, b] and mid[a, b] == mid[y, x] for a, b in nb):
                ts = [tone[a, b] for a, b in nb]
                if len(set(ts)) == 1 and ts[0] != tone[y, x]: t2[y, x] = ts[0]
    res['tone'] = t2

def costuras_e_oclusao(res):
    """Onde um grupo mais próximo cobre outro: o de trás desce dois tons (oclusão, sem linha preta).
    Onde o material muda dentro do mesmo grupo (manga, barra, cinto): o pixel de baixo/direita desce um tom."""
    m, mid, tone, grp, dep = res['mask'], res['mid'], res['tone'], res['grp'], res['depth']; H, W = m.shape; t2 = tone.copy()
    for y in range(H):
        for x in range(W):
            if not m[y, x]: continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if not (0 <= xx < W and 0 <= yy < H and m[yy, xx]): continue
                if grp[yy, xx] != grp[y, x] and dep[yy, xx] < dep[y, x] - 0.045: t2[y, x] = max(0, tone[y, x] - 2); break
                if grp[yy, xx] == grp[y, x] and mid[yy, xx] != mid[y, x] and (dx < 0 or dy < 0) and mid[y, x] not in (0,): t2[y, x] = max(0, tone[y, x] - 1); break
    res['tone'] = t2

def brilho_cabelo(res):
    """Cabelo: pontos de luz soltos no lado iluminado viram pequenos cachos de 2 px (cachos crespos)."""
    m, mid, tone = res['mask'], res['mid'], res['tone']; H, W = m.shape
    for y in range(1, H - 1):
        for x in range(1, W - 1):
            if m[y, x] and mid[y, x] == 1 and tone[y, x] >= 4 and m[y, x + 1] and mid[y, x + 1] == 1 and tone[y, x + 1] <= 2 and (x + y) % 3 == 0:
                tone[y, x + 1] = 3

def rosto(arr, mask, info, D, pose, who, rmp):
    """Olhos e boca do pipeline original, reposicionados para a cabeça menor, mais sobrancelha, nariz, lábio."""
    f = info['rx'] / (0.126 if who == 'lia' else 0.115)
    Rhw = info['Rhw']; c = info['head']; rx, ry, rz = info['rx'], info['ry'], info['rz']; H, W = mask.shape
    toc = np.array([0, D / RD.PPM, 1.0]); toc /= np.linalg.norm(toc)
    def put(x, y, col, thr=0.22):
        z = rz * math.sqrt(max(0.0, 1 - (x / rx) ** 2 - (y / ry) ** 2))
        loc = np.array([x, y, z]); n = np.array([x / rx ** 2, y / ry ** 2, z / rz ** 2]); n /= np.linalg.norm(n)
        pw, nw = c + Rhw @ loc, Rhw @ n
        if float(nw @ toc) < thr: return False
        u, v = RD.AX + RD.PPM * pw[0], RD.AY - RD.PPM * pw[1] + D * pw[2]; iu, iv = int(math.floor(u)), int(math.floor(v))
        if 0 <= iu < W and 0 <= iv < H and mask[iv, iu]: arr[iv, iu] = (*col, 255); return True
        return False
    skin = rmp[0]; hair = rmp[1]
    ey, ex = (0.014 if who == 'lia' else 0.010) * f, (0.050 if who == 'lia' else 0.048) * f
    eyes = pose.get('eyes', 1); mouth = pose.get('mouth', 0)
    for s_ in (+1, -1):
        put(s_ * (ex + 0.008 * f), ey + 0.040 * f, mix(skin[1], hair[0], 0.5), thr=0.30)                       # sobrancelha
        if eyes:
            put(s_ * ex, ey, PL.EYE)
        else: put(s_ * ex, ey - 0.006, skin[1])
    put(0.020 * f, -0.026 * f, skin[1], thr=0.40)                                             # sombra do nariz (lado sem luz)
    put(-0.004 * f, -0.020 * f, skin[5], thr=0.45)                                            # luz na ponta do nariz
    my = (-0.062 if who == 'lia' else -0.060) * f; mc = (110, 46, 42) if who == 'lia' else (96, 44, 38)
    if mouth == 0: put(-0.012 * f, my, mc); put(0.012 * f, my, mc); put(0.0, my - 0.016 * f, skin[1], thr=0.35)
    elif mouth == 1: put(-0.010 * f, my, mc); put(0.010 * f, my, mc); put(0.0, my - 0.012 * f, (66, 26, 24))
    else:
        for dx in (-0.010 * f, 0.010 * f): put(dx, my, (66, 26, 24)); put(dx, my - 0.012 * f, (66, 26, 24))
    return arr

def contorno(arr, res, rmp):
    """Selout: o contorno leva a cor funda do material vizinho. No lado da luz (cima/esquerda da figura) fica mais
    claro; embaixo e à direita, onde a figura pousa, fica quase preto."""
    m, mid = res['mask'], res['mid']; H, W = m.shape; out = arr.copy()
    for y in range(H):
        for x in range(W):
            if m[y, x]: continue
            for dx, dy in ((0, 1), (1, 0), (-1, 0), (0, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < W and 0 <= yy < H and m[yy, xx]:
                    deep = np.array(rmp[mid[yy, xx]][0], float)
                    lado_luz = dx > 0 or dy > 0
                    col = deep * 0.55 + OUTC * 0.45 if lado_luz else deep * 0.15 + OUTC * 0.85
                    out[y, x] = (*col.astype(np.uint8), 255); break
    return out

def frame(who, pose, D):
    proporcoes()
    u = PL.SCALE[who]; old = RD.PPM; RD.PPM = PL.PPM = 24.0 * u; D = D * u
    try:
        prims, info = rig.build(who, pose, D)
        prims, info = cabeca_menor(prims, info)
        mats = rig.MATS[who]; rmp = {k: ramp6(v['ramp']) for k, v in mats.items()}
        res = render6(prims, mats, D)
        limpar(res); costuras_e_oclusao(res); brilho_cabelo(res)
        arr = colorir(res, rmp)
        arr = rosto(arr, res['mask'], info, D, pose, who, rmp)
        return Image.fromarray(contorno(arr, res, rmp), 'RGBA')
    finally:
        RD.PPM = PL.PPM = old

def ativar():
    """Troca pipeline.frame por esta versão (para build_sheets/build_side/drv96)."""
    proporcoes(); PL.frame = frame
