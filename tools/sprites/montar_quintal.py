import os as _os
_AQUI = _os.path.dirname(_os.path.abspath(__file__)) + '/'
_REPO = _os.path.normpath(_AQUI + '../..') + '/'
import json, base64, io, os, sys
sys.path.insert(0, _REPO + 'tools'); os.chdir(_REPO + 'tools')
from PIL import Image
import quintal_art as Q
A=_REPO + 'assets/'; Hq=A+'hires/quintal/'; S=_AQUI + ''; QS=A+'quintal/'
d=json.load(open('../quintal/qdata.json')); cat=json.load(open(QS+'catalog_quintal.json'))['sprites']
def b64im(im):
    bio=io.BytesIO(); im.save(bio,'PNG'); return 'data:image/png;base64,'+base64.b64encode(bio.getvalue()).decode()
b64=lambda f:'data:image/png;base64,'+base64.b64encode(open(f,'rb').read()).decode()
img={'base':b64(QS+'quintal_base.png'),'copa':b64(QS+'mangueira_copa.png'),'hi_base':b64(Hq+'base.png'),'hi_copa':b64(Hq+'copa.png'),'folha':b64(S+'folha.png')}
folhas={}
for k,v in cat.items():
    sh=folhas.setdefault(v['folha'],Image.open(QS+v['folha']).convert('RGBA')); x,y,w,h=v['rect']
    img[k]=b64im(sh.crop((x,y,x+w,y+h)))
    f=Hq+k.replace('#','_')+'.png'
    if os.path.exists(f): img['hi_'+k]=b64(f)
obj=[dict(id=o[0],x=o[3],y=o[4],w=o[5],d=o[6],solid=bool(o[8])) for o in d['OBJ']]
itens=[dict(id=i[0],sup=i[3],y=i[5],d=i[7]) for i in d['ITENS'] if i[0]!='E01']
off=json.load(open(Hq+'offsets.json')) if os.path.exists(Hq+'offsets.json') else {}
data={'meta':json.load(open(S+'folha.json')),'img':img,'off':off,'obj':obj,'itens':itens,'seats':d['SEATS'],'face':Q.SEAT,'cat':{k:dict(pos_px=v['pos_px'],layer=v['layer']) for k,v in cat.items()}}
T=open(S+'teste_quintal_template.html').read()
U=S+'ui/'
t=T.replace('</style>',open(U+'fontes.css').read()+'\n'+open(U+'ui.css').read()+'\n</style>')
t=t.replace('<canvas id="c" width="1440" height="810"></canvas>','<div id="stage"><canvas id="c" width="1440" height="810"></canvas>'+open(U+'ui.html').read().replace('<b>Padaria</b>','<b>Quintal de Dona Zefa</b>')+'</div>')
t=t.replace('</body>','<script>'+open(U+'ui.js').read()+'</script></body>')
open(_REPO+'preview/hibit/teste_quintal.html','w').write(t.replace('/*DATA*/',json.dumps(data)))
