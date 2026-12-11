"""Monta o protótipo jogável da rua (Etapa 6): HTML único com cenário, personagens, simulação e interface.
A rua NÃO está ligada à padaria nem à casa (Etapa 7)."""
import base64, json, re, os
B = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')) + '/'
A = B + 'assets/'
T = open(B + 'game/rua_template.html').read()
old = open(B + 'game/template.html').read()
css = re.search(r'<style>(.*?)</style>', old, re.S).group(1)
T = T.replace('/*CSS*/', css)

def uri(p): return 'data:image/png;base64,' + base64.b64encode(open(p, 'rb').read()).decode()
FARL = {'far_' + k: uri(A + 'far/rua_%s.png' % k) for k in ['sky', 'clouds', 'hill', 'casas']}
assets = {'far': uri(A + 'street_far.png'), 'world': uri(A + 'street6/world.png'), 'front': uri(A + 'street6/front.png'), 'props': uri(A + 'street6/props.png')}
assets.update(FARL)
atlas = {}
for who in ['lia_side6', 'raimundo_side', 'dandara_side', 'lucia_side', 'ze_side', 'nonato_side', 'bela_side', 'cicera_side', 'junior_side', 'tonho_side']:
    assets[who] = uri(A + 'chars/%s.png' % who); atlas[who] = json.load(open(A + 'chars/%s.json' % who))
scene = json.load(open(A + 'street6/scene_rua.json')); props = json.load(open(A + 'street6/props.json'))
sim = '\n'.join(open(B + 'sim/' + f).read() for f in ['s1_core.js', 's2_nav.js', 's4_social.js', 's13_rua_data.js', 's14_rua_domino.js', 's16_social.js', 's15_rua.js'])
def put(k, v):
    global T
    assert k in T, k
    T = T.replace(k, v, 1)
put('/*CHARS_JS*/', open(B + 'game/chars.js').read() + '\n' + open(B + 'game/cenario94.js').read()); put('/*SIM_JS*/', sim)
# hi-bit (3×): cenário, fios, sobreposições de 1991/1994, objetos e a folha do elenco novo
H = A + 'hires/'
assets.update({'hi_world': uri(H + 'rua/world.png'), 'hi_front': uri(H + 'rua/front.png'), 'hi_c94': uri(H + 'c94_rua.png'), 'hi_gaiola': uri(H + 'gaiola_rua.png'), 'folha': uri(H + 'chars/folha.png')})
hioff = json.load(open(H + 'rua/offsets.json'))
for k in hioff:
    if os.path.exists(H + 'rua/%s_hi.png' % k): assets['hi_' + k] = uri(H + 'rua/%s_hi.png' % k)
put('/*HIOFF*/{}', json.dumps(hioff)); put('/*FOLHA*/{}', json.dumps(json.load(open(H + 'chars/folha.json'))))
put('/*ASSETS*/{}', json.dumps(assets)); put('/*CHARATLAS*/{}', json.dumps(atlas)); put('/*SCENE*/{}', json.dumps(scene, ensure_ascii=False)); put('/*PROPS*/{}', json.dumps(props, ensure_ascii=False))
out = B + 'game/balcao_etapa6_rua.html'; open(out, 'w').write(T); print(out, round(len(T) / 1024), 'KB')
