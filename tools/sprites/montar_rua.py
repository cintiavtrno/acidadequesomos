import os as _os
_AQUI = _os.path.dirname(_os.path.abspath(__file__)) + '/'
_REPO = _os.path.normpath(_AQUI + '../..') + '/'
import json, base64, io, os
from PIL import Image
A=_REPO + 'assets/'; H=A+'hires/rua/'; S=_AQUI + ''; R=A+'street6/'
b64=lambda f:'data:image/png;base64,'+base64.b64encode(open(f,'rb').read()).decode()
def b64im(im):
    bio=io.BytesIO(); im.save(bio,'PNG'); return 'data:image/png;base64,'+base64.b64encode(bio.getvalue()).decode()
sc=json.load(open(R+'scene_rua.json')); meta=json.load(open(R+'props.json')); sheet=Image.open(R+'props.png').convert('RGBA')
img={'world':b64(R+'world.png'),'front':b64(R+'front.png'),'far':b64(A+'street_far.png'),'hi_world':b64(H+'world.png'),'hi_front':b64(H+'front.png'),'hi_far':b64(H+'far.png'),'folha':b64(S+'folha.png')}
usados={i['sprite'] for i in sc['inst']}
for k in usados:
    m=meta[k]
    for n,(fx,fy) in enumerate(m['frames']):
        key=k+('_%d'%n if len(m['frames'])>1 else '')
        img['lo_'+key]=b64im(sheet.crop((fx,fy,fx+m['w'],fy+m['h'])))
        f=H+key+'_hi.png'
        img['hi_'+key]=b64(f) if os.path.exists(f) else b64(H+'%s_%d.png'%(k,n))
H0=_REPO + 'assets/hires/'
img.update({'gaiola':b64(H0+'c94old_gaiola.png'),'hi_gaiola':b64(H0+'gaiola_rua.png'),'c94':b64(H0+'c94old_rua.png'),'hi_c94':b64(H0+'c94_rua.png')})
off=json.load(open(H+'offsets.json'))
data={'meta':json.load(open(S+'folha.json')),'img':img,'off':off,'inst':sc['inst'],'solids':sc['solids'],'meta_props':{k:dict(ax=v['ax'],ay=v['ay'],frames=v['frames']) for k,v in meta.items()}}
T=open(S+'teste_rua_template.html').read(); U=S+'ui/'
t=T.replace('</style>',open(U+'fontes.css').read()+'\n'+open(U+'ui.css').read()+'\n</style>')
t=t.replace('<canvas id="c" width="1440" height="810"></canvas>','<div id="stage"><canvas id="c" width="1440" height="810"></canvas>'+open(U+'ui.html').read().replace('<b>Padaria</b>','<b>Rua</b>')+'</div>')
t=t.replace('</body>','<script>'+open(U+'ui.js').read()+'</script></body>')
open(_REPO+'preview/hibit/teste_rua.html','w').write(t.replace('/*DATA*/',json.dumps(data)))
