"""Build both render targets. Python 3.11+, skia-python 144.1, Pillow."""
from pathlib import Path
import base64,io,json,zlib,sys
import skia
import numpy as np
from PIL import Image
P=Path(__file__).resolve().parent
ROOT=P.parent
def read(f): return (P/f).read_text(encoding='utf-8')
def js(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def b64(blob):return base64.b64encode(blob).decode()
data=json.loads(read('data.json'))
cat=json.loads(read('catalog.json'))
N=len(cat)
data['event']=json.loads(read('phenomena.json'))
B=len(data['en']['skies'])
assert B==len(data['es']['skies'])==12 and len(data['homeSky'])==N and all(0<=i<B for i in data['homeSky'])
assert len(data['es']['labels'])==len(data['en']['labels'])==17
assert set(sum(data['event'],[]))==set(range(17))
# First entry is the signature. The final two are the rare sightings.
assert all(len(row)==len(set(row)) and len(row)>2 and row[-2:]==[10,11] for row in data['event'])
assert len(data['r'])==len(data['spin'])==len(data['event'])==N
shader='\n'.join(read(n+'.agsl') for n in ('header','material','space','backgrounds'))
shader+='\nbool allowedEvent(float id,float kind){\n'
for i,row in enumerate(data['event']):
    shader+=f'  if(id=={i}.0)return '+'||'.join(f'kind=={j}.0' for j in row)+';\n'
shader+='  return false;\n}\n'+read('render.agsl')
tex=(P/'world.png').read_bytes()
# Compile the actual runtime effect and sample it for the static compatibility mode.
fx=skia.RuntimeEffect.MakeForShader("uniform float2 size;\nuniform float time;\n"+shader)
world=skia.Image.MakeFromEncoded(tex)
sampling=world.makeShader(skia.TileMode.kRepeat,skia.TileMode.kRepeat,skia.SamplingOptions(),skia.Matrix.Scale(1/216,1/216))
def still(i,bg):
    builder=skia.RuntimeShaderBuilder(fx)
    builder.setChild('world',sampling)
    for key,val in dict(skyId=float(bg),size=[164.,144.],time=1.,scene=[float(i),float(data['r'][i]),-1.03 if i==3 else 0.,.22 if i==3 else 0.],timing=[1.,5.,-1.,0.],solar=[-1.76,.31,2.,.65],sensor=[0.,3.,0.,0.]).items():
        builder.setUniform(key,val)
    s=skia.Surface(164,144)
    s.getCanvas().drawPaint(skia.Paint(Shader=builder.makeShader()))
    pic=Image.open(io.BytesIO(bytes(s.makeImageSnapshot().encodeToData()))).convert('RGB')
    return pic

def packImage(pic):
    pic=pic.quantize(96,dither=Image.Dither.NONE)
    buf=io.BytesIO()
    pic.save(buf,format='PNG',optimize=True)
    return b64(buf.getvalue())

def sprite(i):
    # Recover transparent edges from black and white mattes for old Android.
    dark=np.asarray(still(i,-1),dtype=np.float32)
    pale=np.asarray(still(i,-2),dtype=np.float32)
    alpha=np.clip(255-(pale-dark).min(axis=2),0,255)
    rgb=dark*255/np.maximum(1,alpha[:,:,None])
    rgba=np.dstack((rgb,alpha)).clip(0,255).astype(np.uint8)
    return packImage(Image.fromarray(rgba))

cache=P/'stills.json'
if '--quick' in sys.argv and cache.exists() and read('stills.json').startswith('{'):
    saved=json.loads(read('stills.json'))
else:
    saved={'front':[sprite(i) for i in range(N)],'back':[packImage(still(-1,i)) for i in range(B)]}
    cache.write_text(js(saved),encoding='utf8')
assets,backs=saved['front'],saved['back']
assert len(assets)==N and len(backs)==B
def words(lang):
    d={**data[lang]}
    for key,k in [('names',''),('cap','1'),('alt','2')]:
        d[key]=[row[lang+k] for row in cat]
    return d
def owl():
    strings='  strings {\n'
    for lang in ('en','es'):
        strings+='    '+lang+' {\n'+''.join('      '+k+': '+js(v)+'\n' for k,v in words(lang).items())+'    }\n'
    strings+='  }'
    pics='  asset world = base64"'+b64(tex)+'"\n'
    pics+=''.join('  asset pic'+str(i)+' = base64"'+v+'"\n' for i,v in enumerate(assets))
    pics+='  let thumbs = ['+','.join('pic'+str(i) for i in range(N))+']'
    pics+='\n'+''.join('  asset bg'+str(i)+' = base64"'+v+'"\n' for i,v in enumerate(backs))
    pics+='  let backs = ['+','.join('bg'+str(i) for i in range(B))+']'
    diam=[int(row['diam'].split('km')[0].replace(' ', '') or 0) for row in cat]
    constants=''.join('  let '+key+' = '+js(a)+'\n' for key,a in [('radii',data['r']),('rates',data['spin']),('permitted',data['event']),('homeSky',data['homeSky']),('diameters',diam)])
    license='\n'.join(('  // '+line).rstrip() for line in read('../LICENSE').splitlines())
    desc='Spin Saturn, watch auroras on Earth or visit the Pillars of Creation. Discover a new view each day with 25 destinations, 12 skies, a logbook and shortcuts to your clock, weather and calendar.'
    source=read('widget.template').replace('@STRINGS@',strings).replace('@ASSETS@',pics).replace('@SHADER@',shader).replace('@CONSTANTS@',constants).replace('@LICENSE@',license).replace('@DESC@',desc).replace('@DIGITS@',read('digits.txt').strip())
    (ROOT/'widgets/bauliere/orbita/widget.owl').write_text(source,encoding='utf-8',newline='\n')
    tr={'widgets':{'bauliere/orbita':{'description':'Gira Saturno, observa auroras en la Tierra o visita los Pilares de la Creación. Explora 25 destinos y 12 fondos con viaje diario, bitácora y accesos al reloj, clima y calendario.','source':{'description':desc}}}}
    (ROOT/'i18n/es.json').write_text(json.dumps(tr,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def web():
    pack={'en':words('en'),'es':words('es'),'cards':cat,'thumbs':assets,'backs':backs,'homeSky':data['homeSky'],**{key:data[key] for key in ['r','spin','event']}}
    script="const DATA="+js(pack)+", AGSL="+js(shader)+", WORLD='data:image/png;base64,"+b64(tex)+"';\n"
    binary=(ROOT/'widgets/bauliere/orbita/widget.owl').read_bytes()
    payload=base64.urlsafe_b64encode(zlib.compress(binary,9,wbits=-15)).decode().rstrip('=')
    script+="const INTENT='intent://simonschubert.github.io/omarchy-widgets/w#Intent;scheme=https;package=dev.omalauncher;S.widget=owl1."+payload+";end';\n"
    page=read('web.html').replace('/*BUILD*/',script+read('backdrop.js')+'\n'+read('webgl.js')+'\n'+read('app.js'))
    (ROOT/'docs/index.html').write_text(page,encoding='utf-8',newline='\n')
if __name__=='__main__':
    if (P/'widget.template').exists(): owl()
    if (P/'app.js').exists(): web()
