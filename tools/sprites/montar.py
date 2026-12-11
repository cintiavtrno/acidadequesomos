import os as _os
_AQUI = _os.path.dirname(_os.path.abspath(__file__)) + '/'
_REPO = _os.path.normpath(_AQUI + '../..') + '/'
import json,base64
t=open(_AQUI + 'teste_template.html').read()
L=json.load(open(_AQUI + 'layout.json')); M=json.load(open(_AQUI + 'folha.json'))
b64=lambda f:'data:image/png;base64,'+base64.b64encode(open(f,'rb').read()).decode()
H=_REPO + 'assets/hires/'; S=_AQUI + ''
img={'base':b64(S+'bakery_interior_base.png'),'folha':b64(S+'folha.png'),'hi_base':b64(H+'bakery_interior_base.png')}
for p in L['props']: img[p['name']]=b64(S+'prop_%s.png'%p['name']); img['hi_'+p['name']]=b64(H+'prop_%s.png'%p['name'])
H0=_REPO + 'assets/hires/'
img.update({'c94':b64(H0+'c94old_padaria.png'),'hi_c94':b64(H0+'c94_padaria.png')})
off=json.load(open(H+'offsets_hibit.json'))
U=S+'ui/'
t=t.replace('</style>', open(U+'fontes.css').read()+'\n'+open(U+'ui.css').read()+'\n</style>')
t=t.replace('<canvas id="c" width="1440" height="810"></canvas>','<div id="stage"><canvas id="c" width="1440" height="810"></canvas>'+open(U+'ui.html').read()+'</div>')
t=t.replace('<span><b>G</b> galeria de animações</span>','<span><b>G</b> galeria de animações</span><span><b>T</b> conversar com a vó</span><span><b>B</b> caderninho</span><span><b>P</b> pular</span>')
t=t.replace('</body>','<script>'+open(U+'ui.js').read()+'</script></body>')
open(_REPO+'preview/hibit/teste_sprites_pelourinho.html','w').write(t.replace('/*DATA*/',json.dumps({'layout':L,'meta':M,'img':img,'off':off})))
