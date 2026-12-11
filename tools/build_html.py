import base64, json, sys
A = '../assets/'
import json as _j
L = _j.load(open(A + 'layout.json'))
names = ['street_far', 'street_world', 'bakery_interior_base', 'mannequin_adult', 'mannequin_lia'] + ['prop_' + p['name'] for p in L['props']] + ['lia_side', 'lia_tq', 'aurea_side', 'aurea_tq', 'raimundo_tq', 'dandara_tq', 'lucia_tq', 'obj_mobiliario', 'obj_equipamentos', 'obj_decorativos', 'obj_interativos']
def path(n): return A + ('objects/' + n[4:] + '.png' if n.startswith('obj_') else ('chars/' if n.split('_')[0] in ('lia','aurea','raimundo','dandara','lucia') else '') + n + '.png')
def uri(n): return 'data:image/png;base64,' + base64.b64encode(open(path(n), 'rb').read()).decode()
AT = {n: _j.load(open(A + 'chars/' + n + '.json')) for n in ['lia_side', 'lia_tq', 'aurea_side', 'aurea_tq', 'raimundo_tq', 'dandara_tq', 'lucia_tq']}
import glob, re as _re
SIM = '\n'.join(open(f).read() for f in sorted((g for g in glob.glob('../sim/s[0-9]*_*.js') if '/s96_' not in g), key=lambda f: int(_re.search(r's(\d+)_', f).group(1))))
t = open('../game/template.html').read().replace('/*LAYOUT*/{}', _j.dumps(L)).replace('/*CHARS_JS*/', open('../game/chars.js').read() + '\n' + open('../game/cenario94.js').read()).replace('/*CHARATLAS*/{}', _j.dumps(AT)).replace('/*OBJECTS_JS*/', open('../game/objects.js').read()).replace('/*SIM_JS*/', SIM).replace('/*OBJCAT*/{}', open(A + 'objects/catalog.json').read()).replace('/*OBJSCENE*/{}', open(A + 'objects/scene_padaria.json').read())
# hi-bit (3×): cenário novo, objetos redesenhados, sobreposição de 1994 e a folha do elenco
import os
H = A + 'hires/'; HIA = {'hi_base': H + 'bakery_interior_base.png', 'hi_c94': H + 'c94_padaria.png', 'folha': H + 'chars/folha.png'}
HOFF = _j.load(open(H + 'offsets_hibit.json')); HIOBJ = {}
for p in L['props']:
    f = H + 'prop_%s.png' % p['name']
    if os.path.exists(f): HIA['hi_p_' + p['name']] = f; o = HOFF.get(p['name']) or [p['x'] * 3, p['y'] * 3]; HIOBJ['i:' + p['name']] = {'k': 'hi_p_' + p['name'], 'x': o[0], 'y': o[1]}
SC = _j.load(open(A + 'objects/scene_padaria.json')); PN = {p['name'] for p in L['props']}
for i in SC['instancias']:
    if i['inst'] not in PN and (i.get('frames') or 1) == 1 and not i.get('visivel_se'): HIOBJ['x:' + i['inst']] = 1     # já pintado no cenário novo
t = t.replace('/*HIOBJ*/{}', _j.dumps(HIOBJ)).replace('/*FOLHA*/{}', open(H + 'chars/folha.json').read())
huri = lambda f: 'data:image/png;base64,' + base64.b64encode(open(f, 'rb').read()).decode()
# dev (arquivos soltos) e standalone (data URI)
dev = {n: path(n) for n in names}
dev.update(HIA); open('../game/index_dev.html', 'w').write(t.replace('/*ASSETS*/{}', json.dumps(dev)))
open('../game/balcao_etapa4_simulacao.html', 'w').write(t.replace('/*ASSETS*/{}', json.dumps(dict({n: uri(n) for n in names}, **{k: huri(v) for k, v in HIA.items()}))))
print('ok')
