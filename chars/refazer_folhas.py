"""Redesenha todas as folhas de personagem de assets/chars a partir dos .json que já existem:
mesmas linhas, mesmos quadros, mesma célula e âncora; só muda o desenho de cada quadro.
  python3 refazer_folhas.py            -> estilo v2 (estilo_v2.py), todas as folhas
  python3 refazer_folhas.py --orig X   -> estilo original, só para conferir que a folha X sai idêntica
  python3 refazer_folhas.py lia_tq,ze_side  -> só essas folhas"""
import json, math, os, sys, glob
from multiprocessing import Pool
from PIL import Image
import drv96                     # registra o elenco de 1996 em rig.build
import pipeline, anim
import rig_96 as R96
A = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'assets', 'chars'))
YAW = {'down': 0, 'down_right': 45, 'right': 90, 'up_right': 135, 'up': 180, 'up_left': 225, 'left': 270, 'down_left': 315}
ORIG = '--orig' in sys.argv

def quem(nome):
    w = nome.rsplit('_', 1)[0]
    return 'lia' if nome == 'lia_side6' else w

def refazer(nome, destino=None):
    if not ORIG:
        import estilo_v2; estilo_v2.ativar()
    js = json.load(open(f'{A}/{nome}.json')); w = quem(nome)
    old = Image.open(f'{A}/{nome}.png')
    cw, ch = js['cell']; pad = js['pad']; D = 16 if js.get('persp') == 'tq' else 0
    sh = Image.new('RGBA', old.size, (0, 0, 0, 0))
    for key, r in js['rows'].items():
        a, dn = key.split('/')
        for k in range(r['n']):
            pose = drv96.pf(w, a, k, math.radians(YAW[dn]))
            im = pipeline.frame(w, pose, D)
            sh.alpha_composite(im, (pad + k * (cw + pad), pad + r['row'] * (ch + pad)))
    sh.save(destino or f'{A}/{nome}.png')
    return nome

if __name__ == '__main__':
    args = [x for x in sys.argv[1:] if not x.startswith('--')]
    nomes = args[0].split(',') if args else sorted(os.path.basename(p)[:-5] for p in glob.glob(f'{A}/*.json'))
    if ORIG:
        from PIL import ImageChops
        for n in nomes:
            refazer(n, f'/tmp/{n}_orig.png')
            print(n, 'idêntica' if ImageChops.difference(Image.open(f'/tmp/{n}_orig.png'), Image.open(f'{A}/{n}.png').convert('RGBA')).getbbox() is None else 'DIFERENTE')
    else:
        with Pool(os.cpu_count() or 2) as p:
            for n in p.imap_unordered(refazer, nomes): print(n, flush=True)
