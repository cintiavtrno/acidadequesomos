"""Lista dos arquivos que o jogo usa de verdade (para o Orange Pi baixar só isso, e só o que mudou).
Parte de index.html e rua96.html, segue as referências a ambientes/, assets/, build/, ui/ dentro de HTML, JS e CSS
e escreve orangepi/manifesto.txt com uma linha por arquivo: sha1, tamanho e caminho."""
import hashlib, os, re

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
REF = re.compile(r"""(?<![\w/.-])((?:ambientes|assets|build|ui|mundo)/(?:[\w./-]+\.(?:js|css|html|png|jpg|webp|gif|woff2?|json|mp3|ogg|wav)|[\w/-]+/(?=["'])))""")
URL = re.compile(r'url\(\s*["\']?([\w./-]+)["\']?\s*\)')   # url() do CSS, relativo à pasta do próprio CSS
TEXTO = ('.html', '.js', '.css')

def main():
    fila = ['index.html', 'rua96.html', 'orangepi/desligar_controle.py', 'orangepi/atualizar.sh']
    vistos = set()
    while fila:
        p = fila.pop()
        if p in vistos or not os.path.isfile(os.path.join(RAIZ, p)): continue
        vistos.add(p)
        if p.endswith(TEXTO):
            txt = open(os.path.join(RAIZ, p), encoding='utf-8', errors='ignore').read()
            achados = REF.findall(txt)
            if p.endswith('.css'): achados += [os.path.join(os.path.dirname(p), u) for u in URL.findall(txt) if not u.startswith('data')]
            for r in achados:
                if r.endswith('/'):                                  # pasta montada no código (nome + número): leva a pasta toda
                    d = os.path.join(RAIZ, r)
                    if os.path.isdir(d): fila += [r + f for f in os.listdir(d) if os.path.isfile(os.path.join(d, f))]
                    continue
                r = os.path.normpath(r).replace(os.sep, '/')
                if r not in vistos: fila.append(r)
    linhas = []
    for p in sorted(vistos):
        b = open(os.path.join(RAIZ, p), 'rb').read()
        linhas.append(f'{hashlib.sha1(b).hexdigest()} {len(b)} {p}')
    open(os.path.join(RAIZ, 'orangepi', 'manifesto.txt'), 'w').write('\n'.join(linhas) + '\n')
    total = sum(int(l.split()[1]) for l in linhas)
    print(f'orangepi/manifesto.txt: {len(linhas)} arquivos, {total / 1e6:.1f} MB')

if __name__ == '__main__':
    main()
