# cifrar/descifrar archivos de datos del artifact (AES-GCM + gzip). Uso:
#  python3 -I cifra.py enc  llave.json  entrada.js  salida.json
#  python3 -I cifra.py dec  llave.json  entrada.json salida.js  NOMBRE_GLOBAL
import sys,json,base64,gzip,os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
op,kf,src,out=sys.argv[1:5]
d=json.load(open(kf));d=d.get('data',d);key=base64.b64decode(d['k'])
if op=='enc':
  t=open(src,encoding='utf-8').read().strip()
  if t.startswith('window.'):t=t.split('=',1)[1].rstrip().rstrip(';')
  pt=gzip.compress(t.encode('utf-8'),9);iv=os.urandom(12)
  json.dump({'v':1,'alg':'AES-GCM','z':'gzip','iv':base64.b64encode(iv).decode(),'ct':base64.b64encode(AESGCM(key).encrypt(iv,pt,None)).decode()},open(out,'w'))
  print(out,len(t),os.path.getsize(out))
else:
  j=json.load(open(src));pt=AESGCM(key).decrypt(base64.b64decode(j['iv']),base64.b64decode(j['ct']),None)
  if j.get('z')=='gzip':pt=gzip.decompress(pt)
  open(out,'w',encoding='utf-8').write('window.'+sys.argv[5]+'='+pt.decode('utf-8')+';\n');print(out,len(pt))
