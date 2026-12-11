import os as _os
_AQUI = _os.path.dirname(_os.path.abspath(__file__)) + '/'
_REPO = _os.path.normpath(_AQUI + '../..') + '/'
import json, base64, io, os
from PIL import Image
T=open(_AQUI + 'teste_casa_template.html').read()
A=_REPO + 'assets/'; H=A+'hires/casa/'; S=_AQUI + ''
sc=json.load(open(A+'objects/scene_casa.json')); cat={a['sprite']:a for a in json.load(open(A+'objects/catalog_casa.json'))['assets']}
sheet=Image.open(A+'objects/casa_objetos.png').convert('RGBA')
def b64im(im):
    bio=io.BytesIO(); im.save(bio,'PNG'); return 'data:image/png;base64,'+base64.b64encode(bio.getvalue()).decode()
b64=lambda f:'data:image/png;base64,'+base64.b64encode(open(f,'rb').read()).decode()
img={'base':b64(A+'casa_interior_base.png'),'hi_base':b64(H+'base.png'),'folha':b64(S+'folha.png')}
for k,a in cat.items():
    x,y,w,h=a['rect']; img[k]=b64im(sheet.crop((x,y,x+w,y+h)))
    f=H+k.replace('#','_')+'.png'
    if os.path.exists(f): img['hi_'+k]=b64(f)
H0=_REPO + 'assets/hires/'
img.update({'c94':b64(H0+'c94old_casa.png'),'hi_c94':b64(H0+'c94_casa.png'),'mala':b64(H0+'c94old_mala.png'),'hi_mala':b64(H0+'c94_mala.png')})
off=json.load(open(H+'offsets.json')) if os.path.exists(H+'offsets.json') else {}
L={'X0':72,'X1':408,'YB':132,'YF':236}
data={'layout':L,'meta':json.load(open(S+'folha.json')),'img':img,'off':off,'inst':sc['instancias'],'seats':sc['seats']}
U=S+'ui/'
t=T.replace('</style>',open(U+'fontes.css').read()+'\n'+open(U+'ui.css').read()+'\n</style>')
t=t.replace('<canvas id="c" width="1440" height="810"></canvas>','<div id="stage"><canvas id="c" width="1440" height="810"></canvas>'+open(U+'ui.html').read().replace('<b>Padaria</b>','<b>Casa de Seu Raimundo</b>')+'</div>')
t=t.replace('</body>','<script>'+open(U+'ui.js').read()+'</script></body>')
open(_REPO+'preview/hibit/teste_casa.html','w').write(t.replace('/*DATA*/',json.dumps(data)))
