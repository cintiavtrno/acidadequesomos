"""Novos personagens na mesma qualidade dos três desenhados: partem do corpo de quem tem a mesma idade e porte
e trocam roupa, cabelo, chapéu e tom de pele por regiões de cor (a luz de cada pixel é preservada).
Dona Zefa sai do corpo da Vó Áurea; Seu Zé sai do corpo de Seu Raimundo. As cores seguem o elenco antigo do jogo:
Zefa de vestido verde-água e torço azul e branco; Zé de chapéu de palha, camisa azul-clara e calça cáqui."""
import colorsys, math
import numpy as np
from PIL import Image

def hsv(c): return colorsys.rgb_to_hsv(*(v / 255 for v in c[:3]))
def rgb(h, s, v): return tuple(int(round(x * 255)) for x in colorsys.hsv_to_rgb(h % 1, max(0, min(1, s)), max(0, min(1, v))))

def rampa_por_valor(v, cores):
    """cores: lista do escuro ao claro; v em 0..1"""
    k = v * (len(cores) - 1); i = min(len(cores) - 2, int(k)); t = k - i
    a, b = cores[i], cores[i + 1]; return tuple(int(a[j] + (b[j] - a[j]) * t) for j in range(3))

def topo_cabeca(a):
    ys, xs = np.nonzero(a[..., 3] > 0); return ys.min()

def zefa(v):
    im = Image.open(f'limpo/aurea_{v}.png').convert('RGBA'); a = np.asarray(im).copy(); H, W = a.shape[:2]
    top = topo_cabeca(a)
    TORCO = [(26, 40, 92), (40, 66, 140), (62, 98, 178), (110, 146, 210), (190, 210, 236)]
    for y in range(H):
        for x in range(W):
            if a[y, x, 3] == 0: continue
            h, s, val = hsv(a[y, x])
            # cabelo branco no alto da cabeça vira torço azul com listras brancas
            if y < top + 24 and s < 0.22 and val > 0.55:
                lista = ((x + y * 2) // 3) % 4 == 0
                c = rampa_por_valor(val, TORCO)
                if lista: c = tuple(min(255, int(cc * 0.25 + 210)) for cc in c)
                a[y, x, :3] = c; continue
            # vestido azul vira verde-água com florzinhas brancas espalhadas
            if 0.52 < h < 0.70 and s > 0.28:
                c = rgb(0.47, s * 0.95, val * 1.02)
                if (x * 7 + y * 13) % 41 == 0 and val > 0.35: c = (214, 226, 214)
                a[y, x, :3] = c; continue
            # pele: um tom mais escuro e mais quente
            if (0.0 <= h < 0.12 or h > 0.96) and 0.22 < s < 0.85 and val < 0.85 and not (s < 0.3 and val > 0.7):
                a[y, x, :3] = rgb(h - 0.01, min(1, s * 1.05), val * 0.80); continue
    # nó do torço no alto da cabeça: dois gomos com a mesma rampa
    cx = int(np.nonzero(a[top + 2, :, 3])[0].mean()) if np.any(a[top + 2, :, 3]) else W // 2
    out = np.zeros((H + 6, W, 4), np.uint8); out[6:] = a
    for (dx, dy, r) in ((-3, 2, 4.5), (3, 1, 4.0), (0, 0, 3.5)):
        for yy in range(-6, 6):
            for xx in range(-6, 7):
                if (xx / r) ** 2 + (yy / (r * 0.8)) ** 2 <= 1:
                    X, Y = cx + dx + xx, top + 6 + dy + yy - 3
                    if 0 <= X < W and 0 <= Y < H + 6:
                        lit = 0.85 - (yy + xx * 0.5) / 14
                        c = rampa_por_valor(max(0, min(1, lit)), TORCO)
                        if ((X + Y * 2) // 3) % 4 == 0: c = tuple(min(255, int(cc * 0.25 + 210)) for cc in c)
                        out[Y, X] = (*c, 255)
    # contorno escuro do nó onde ele encosta no fundo
    al = out[..., 3] > 0
    for y in range(0, top + 12):
        for x in range(W):
            if al[y, x] and (y == 0 or not al[y - 1, x] or x == 0 or not al[y, x - 1] or x == W - 1 or not al[y, x + 1]):
                out[y, x, :3] = (22, 30, 66)
    return Image.fromarray(out, 'RGBA')

def flood(a, y0, cond):
    H, W = a.shape[:2]; ok = lambda y, x: a[y, x, 3] > 0 and cond(hsv(a[y, x]))
    cand = sorted(range(W), key=lambda x: abs(x - W // 2))
    seed = next(((y0, x) for x in cand if ok(y0, x)), None)
    m = np.zeros((H, W), bool)
    if not seed: return m
    st = [seed]; m[seed] = True
    while st:
        y, x = st.pop()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < H and 0 <= xx < W and not m[yy, xx] and ok(yy, xx): m[yy, xx] = True; st.append((yy, xx))
    return m

def ze(v, aba=True, camisa_cor=None, boina_cor=None, calca_rampa=None):
    im = Image.open(f'limpo/raimundo_{v}.png').convert('RGBA'); a = np.asarray(im).copy(); H, W = a.shape[:2]
    top = topo_cabeca(a)
    PALHA = [(110, 80, 34), (160, 122, 56), (204, 166, 86), (228, 196, 120), (246, 226, 168)]
    AZUL = [(62, 88, 120), (96, 126, 162), (140, 170, 204), (176, 202, 228), (214, 230, 244)]
    CAQUI = calca_rampa or [(70, 62, 44), (104, 92, 64), (140, 126, 92), (170, 156, 118), (198, 186, 150)]
    vermelho = lambda c: (c[0] < 0.03 or c[0] > 0.94) and c[1] > 0.3
    pele = lambda c: 0.015 < c[0] < 0.12 and c[1] > 0.33 and c[2] < 0.82
    camisa = np.zeros((H, W), bool)
    cintura = int(H * 0.58)
    for y in range(top + 30, int(H * 0.62)):
        cs = [hsv(a[y, x]) for x in range(W) if a[y, x, 3]]
        cam = sum(1 for c in cs if c[1] < 0.1 and c[2] > 0.45); cal = sum(1 for c in cs if 0.12 < c[1] < 0.32 and c[2] < 0.5 and c[0] < 0.15)
        if cal > cam and cal > 4: cintura = y; break
    for y in range(top + 22, cintura):
        for x in range(W):
            if a[y, x, 3] == 0: continue
            c = hsv(a[y, x])
            if vermelho(c) or (not pele(c) and c[2] >= 0.22 and c[1] < 0.3): camisa[y, x] = True
    for _ in range(2):
        m2 = camisa.copy()
        for y in range(top + 22, cintura):
            for x in range(1, W - 1):
                if not camisa[y, x] and a[y, x, 3] and camisa[y - 1:y + 2, x - 1:x + 2].sum() >= 5: m2[y, x] = True
        camisa = m2
    calca = flood(a, int(H * 0.75), lambda c: c[1] < 0.3 and 0.2 < c[2] < 0.55 and (c[0] < 0.14 or c[0] > 0.9))
    boina = flood(a, top + 3, lambda c: (c[1] < 0.3 and 0.4 < c[0] < 0.75 and c[2] < 0.6) or (c[1] < 0.2 and c[2] < 0.5))
    boina[top + 18:] = False
    for y in range(H):
        for x in range(W):
            h, s_, val = hsv(a[y, x])
            if boina[y, x] and boina_cor:
                a[y, x, :3] = boina_cor(y, x, val)
            elif boina[y, x]:
                c = rampa_por_valor(min(1, val * 1.8), PALHA)
                if (x + y) % 3 == 0: c = tuple(int(cc * 0.86) for cc in c)
                a[y, x, :3] = c
            elif camisa[y, x]:
                viz = [hsv(a[yy, xx])[2] for yy in range(y - 1, y + 2) for xx in range(x - 2, x + 3) if 0 <= yy < H and 0 <= xx < W and camisa[yy, xx] and not vermelho(hsv(a[yy, xx]))]
                med = sorted(viz)[len(viz) // 2] if len(viz) > 4 else val; vv = med if abs(val - med) > 0.1 or vermelho((h, s_, val)) else val                    # mediana: some a marca dos suspensórios
                a[y, x, :3] = camisa_cor(y, x, vv) if camisa_cor else rampa_por_valor(min(1, vv), AZUL)
            elif calca[y, x]:
                a[y, x, :3] = rampa_por_valor(min(1, val * 1.3), CAQUI)
    chapeu = boina
    # aba larga do chapéu de palha, com fita escura acima
    ys, xs = np.nonzero(chapeu)
    out = np.zeros((H, W + 10, 4), np.uint8); out[:, 5:W + 5] = a
    if len(ys) and aba:
        yb = ys.max() - 2; x0, x1 = xs.min() + 5, xs.max() + 5; cx = (x0 + x1) / 2; rx = (x1 - x0) / 2 + 5
        for yy in range(yb - 2, yb + 2):
            for xx in range(int(cx - rx), int(cx + rx) + 1):
                u = (xx - cx) / rx
                if abs(u) > 1: continue
                lit = 0.9 - (yy - yb + 2) * 0.18 - u * 0.15
                c = rampa_por_valor(max(0, min(1, lit)), PALHA)
                if (xx + yy) % 3 == 0: c = tuple(int(cc * 0.88) for cc in c)
                if 0 <= xx < W + 10: out[yy, xx] = (*c, 255)
        for xx in range(int(cx - rx), int(cx + rx) + 1):
            if 0 <= xx < W + 10 and out[yb + 2, xx, 3] == 0: pass
            if 0 <= xx < W + 10: out[yb + 2, xx] = (*PALHA[0], 255)
        for yy in (yb - 4, yb - 3):                                                   # fita
            for xx in range(x0, x1 + 1):
                if out[yy, xx, 3]: out[yy, xx, :3] = (60, 44, 40) if yy == yb - 4 else (42, 30, 28)
    return Image.fromarray(out, 'RGBA')


def bia(v):
    """Bia (13), do corpo da Lia: blusa rosa no lugar da camiseta verde-água, short jeans, pele um pouco mais clara, xuxas amarelas"""
    im = Image.open(f'limpo/lia_{v}.png').convert('RGBA'); a = np.asarray(im).copy(); H, W = a.shape[:2]
    top = topo_cabeca(a)
    JEANS = [(30, 40, 74), (44, 62, 108), (66, 92, 146), (98, 126, 178), (150, 172, 210)]
    short = flood(a, 68, lambda c: (c[0] < 0.045 or c[0] > 0.95) and c[1] > 0.35)
    short[75:] = False
    cols = np.nonzero(short[69:73].any(0))[0]
    if len(cols):
        lo, hi = cols.min() - 1, cols.max() + 1
        short[:, :lo] = False; short[:, hi + 1:] = False
    for y in range(H):
        for x in range(W):
            if a[y, x, 3] == 0: continue
            h, s_, val = hsv(a[y, x])
            if 0.42 < h < 0.6 and s_ > 0.3 and y < 64:                              # camiseta -> blusa rosa
                c = rgb(0.93, s_ * 1.05, min(1, val * 1.12))
                a[y, x, :3] = c; continue
            if short[y, x]:                                                            # short salmão -> jeans
                c = rampa_por_valor(min(1, val * 1.1), JEANS)
                if (x * 3 + y) % 7 == 0: c = tuple(min(255, cc + 18) for cc in c)
                a[y, x, :3] = c; continue
            if y < top + 14 and 0.42 < h < 0.6:                                       # elástico do cabelo -> amarelo
                a[y, x, :3] = rgb(0.13, 0.75, min(1, val * 1.3)); continue
            if 0.04 <= h < 0.1 and s_ > 0.45:                                        # pele um pouco mais clara
                a[y, x, :3] = rgb(h + 0.005, s_ * 0.92, min(1, val * 1.08)); continue
    return Image.fromarray(a, 'RGBA')

def bela(v):
    """Dona Bela, do corpo da Vó Áurea: vestido rosa de alcinha bordada, sem avental (vira a frente do vestido, mais clara), pele mais clara"""
    im = Image.open(f'limpo/aurea_{v}.png').convert('RGBA'); a = np.asarray(im).copy(); H, W = a.shape[:2]
    for y in range(H):
        for x in range(W):
            if a[y, x, 3] == 0: continue
            h, s_, val = hsv(a[y, x])
            if 0.52 < h < 0.70 and s_ > 0.28:                                          # vestido azul -> rosa
                a[y, x, :3] = rgb(0.95, s_ * 0.85, min(1, val * 1.3)); continue
            if 0.06 < h < 0.18 and s_ < 0.3 and val > 0.6 and y > 50:                  # avental -> frente do vestido, rosa claro com flores
                c = rgb(0.95, 0.30, val * 0.95)
                if (x * 5 + y * 3) % 17 == 0: c = rgb(0.0, 0.55, val * 0.8)
                if (x * 5 + y * 3) % 17 == 1: c = rgb(0.30, 0.45, val * 0.6)
                a[y, x, :3] = c; continue
            if (0.0 <= h < 0.12 or h > 0.96) and 0.22 < s_ < 0.85 and val < 0.85 and y > 18:   # pele mais clara
                a[y, x, :3] = rgb(h + 0.005, s_ * 0.9, min(1, val * 1.12)); continue
    return Image.fromarray(a, 'RGBA')

if __name__ == '__main__':
    for v in ('front', '34', 'side', 'back'):
        zefa(v).save(f'limpo/zefa_{v}.png'); ze(v).save(f'limpo/ze_{v}.png'); bia(v).save(f'limpo/bia_{v}.png'); bela(v).save(f'limpo/bela_{v}.png')
    ims = [Image.open(f'limpo/{w}_{v}.png') for w in ('bia', 'bela') for v in ('front', '34', 'side', 'back')]
    Wt = sum(i.width for i in ims) + 90; o = Image.new('RGBA', (Wt, 132), (120, 110, 100, 255)); x = 0
    for i in ims: o.alpha_composite(i, (x, 0)); x += i.width + 10
    o.resize((Wt * 4, 132 * 4), Image.NEAREST).save('/tmp/novos.png')
