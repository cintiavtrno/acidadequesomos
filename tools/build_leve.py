"""Versão leve do jogo: depois de build_all.sh, tira de index.html e de rua96.html as imagens e fontes embutidas em base64
e aponta para os arquivos das pastas (assets/, mundo/abertura/). Cada ambiente sai do index.html para ambientes/<nome>.js.
Continua abrindo com dois cliques (file://): os ambientes entram por <script>, que o navegador aceita sem servidor,
e as imagens só são desenhadas no canvas (nenhuma leitura de pixel, exceto a do quintal, que fica embutida).
Rodar de tools/: python3 build_leve.py"""
import base64, hashlib, json, os, re, glob
B = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')) + '/'
MIME = {'png': 'image/png', 'woff2': 'font/woff2', 'woff': 'font/woff', 'ttf': 'font/ttf', 'jpg': 'image/jpeg', 'mp3': 'audio/mpeg', 'ogg': 'audio/ogg'}
INLINE = {'assets/chars/junior_side.png'}            # o quintal lê os pixels desta folha (meninos de camiseta trocada)
idx = {}
for ext in MIME:
    for f in glob.glob(B + '**/*.' + ext, recursive=True):
        r = os.path.relpath(f, B)
        if r.startswith(('preview/', 'tools/', 'out/', 'game/', '.git/', 'build/')): continue
        idx.setdefault(hashlib.sha1(open(f, 'rb').read()).hexdigest(), r)
os.makedirs(B + 'build/img', exist_ok=True)
novos = 0
def leve(t):
    global novos
    def troca(m):
        global novos
        tipo, dados = m.group(1), m.group(2)
        raw = base64.b64decode(dados); h = hashlib.sha1(raw).hexdigest()
        if h in idx:
            if idx[h] in INLINE: return m.group(0)
            return idx[h]
        if len(raw) < 6000: return m.group(0)
        ext = [k for k, v in MIME.items() if v == tipo][0]
        p = 'build/img/%s.%s' % (h[:16], ext)
        if not os.path.exists(B + p): open(B + p, 'wb').write(raw); novos += 1
        idx[h] = p
        return p
    return re.sub(r'data:([a-z]+/[a-z0-9.+-]+);base64,([A-Za-z0-9+/=]+)', troca, t)

T = open(B + 'index.html', encoding='utf-8').read()
m = re.search(r'const SRC = (\{.*?\});\n', T, re.S)
SRC = json.loads(m.group(1))
os.makedirs(B + 'ambientes', exist_ok=True)
tags = []
for k, v in SRC.items():
    html = leve(base64.b64decode(v).decode('utf-8'))
    open(B + 'ambientes/%s.js' % k, 'w', encoding='utf-8').write('(window.AMB = window.AMB || {})[%s] = %s;\n' % (json.dumps(k), json.dumps(html)))
    tags.append('<script src="ambientes/%s.js"></script>' % k)
T = T[:m.start()] + 'const SRC = window.AMB || {};\n' + T[m.end():]
T = T.replace('let html = dec(SRC[id])', 'let html = SRC[id]', 1)
i = T.index('const SRC = window.AMB'); j = T.rindex('<script>', 0, i)
T = T[:j] + '\n'.join(tags) + '\n' + T[j:]
assert 'ambientes/rua.js' in T
T = leve(T)
open(B + 'index.html', 'w', encoding='utf-8').write(T)
if os.path.exists(B + 'rua96.html'):
    R = leve(open(B + 'rua96.html', encoding='utf-8').read()); open(B + 'rua96.html', 'w', encoding='utf-8').write(R)
tam = lambda p: round(os.path.getsize(B + p) / 1e3)
print('index.html', tam('index.html'), 'KB ·', ', '.join('%s %d KB' % (k, tam('ambientes/%s.js' % k)) for k in SRC), '· rua96.html', tam('rua96.html'), 'KB · imagens novas em build/img:', novos)
