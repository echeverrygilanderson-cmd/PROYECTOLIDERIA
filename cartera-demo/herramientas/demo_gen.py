# Genera datos FICTICIOS con la misma estructura del software de cartera (para la copia de evaluación).
# Uso: python3 -I demo_gen.py carpeta_salida perfiles.json
# No lee ni copia datos reales: solo listas de categorías (sucursales, líneas, términos) y perfiles de acceso.
import json,random,datetime,collections,math,os,sys,base64,re
out,perf=sys.argv[1:3];os.makedirs(out,exist_ok=True);os.makedirs(out+'/gestiones',exist_ok=True)
R=random.Random(20261210)
D0=datetime.date;HOY=D0(2026,12,10)
dn70=lambda d:(d-D0(1970,1,1)).days
ymi=lambda d:d.year*12+d.month-1
ymd=lambda d:int(d.strftime('%Y%m%d'))
# ---------- catálogos (genéricos) ----------
SUC=['40 - CARTAGENA','90 - SABANA','10 - GALAPA','26 - BOGOTA INOXIDABLES','95 - ZONA NORTE','16 - BARRANQUILLA INOXIDABLES','56 - CALI INOXIDABLES','66 - MEDELLIN INOXIDABLES','30 - BUCARAMANGA','20 - BOGOTA FONTIBON','65 - ITAGUI','70 - DOSQUEBRADAS','50 - CALI','60 - MEDELLIN']
LIN=['Distribucion','Mostrador','Inoxidables','Construccion','Centro de servicios'];LINW=[.42,.14,.16,.22,.06]
TER=['30 DIAS COVIFACTURA','30 DIAS','30 DIAS SEGUREXPO','45 DIAS COVIFACTURA','45 DIAS SEGUREXPO','60 DIAS','60 DIAS COVIFACTURA','60 DIAS SEGUREXPO','30 DIAS SOLUNION','45 DIAS','90 DIAS','CONTADO','JURIDICO']
TERW=[.16,.14,.12,.08,.07,.08,.07,.06,.06,.05,.03,.05,.03]
def seguro(t):
  for k in ('SEGUREXPO','SOLUNION','COVIFACTURA'):
    if k in t:return k
  return 'DIRECTO'
FACTOR={'SEGUREXPO':.93,'SOLUNION':.93,'COVIFACTURA':.85,'DIRECTO':0}
plazo=lambda t:int(re.match(r'(\d+)',t).group(1)) if re.match(r'(\d+)',t) else (0 if t=='CONTADO' else 30)
NOM=['María','Juan','Andrés','Camila','Felipe','Valentina','Santiago','Daniela','Mateo','Natalia','Sebastián','Paula','Alejandro','Laura','Jorge','Carolina','Diego','Mónica','Ricardo','Lucía','Hernán','Sara','Óscar','Adriana']
APE=['Restrepo','Gómez','Martínez','Rodríguez','Pérez','Castro','Ortiz','Vargas','Rojas','Salazar','Mejía','Herrera','Cárdenas','Navarro','Quintero','Arango','Zapata','Londoño','Ospina','Villa','Barrios','Mendoza','Rincón','Acosta']
PRE=['Ferretería','Constructora','Distribuciones','Inversiones','Metalmecánica','Industrias','Soluciones','Montajes','Estructuras','Comercializadora','Aceros y Perfiles','Grupo','Ingeniería','Talleres','Proyectos','Suministros']
SUF=['Andina','del Caribe','Atlántico','del Norte','Pacífico','Central','del Valle','Antioqueña','Santandereana','Costera','Nacional','Integral','Moderna','La Esperanza','El Roble','San Jorge','Horizonte','Altamar','Cordillera','Sabana']
FORMA=['S.A.S.','S.A.S','LTDA','S.A.']
VEN=[f'{R.choice(NOM)} {R.choice(APE)}' for _ in range(14)]
# ---------- clientes ----------
NC=320;C=[];usados=set()
for i in range(NC):
  pn=R.random()<.1
  while True:
    nit=str(R.randint(10000000,99999999)) if pn else str(R.choice([8,9]))+str(R.randint(0,99999999)).zfill(8)
    if nit not in usados:usados.add(nit);break
  nombre=(f'{R.choice(NOM)} {R.choice(APE)} {R.choice(APE)}'.upper() if pn else f'{R.choice(PRE)} {R.choice(SUF)} {R.choice(FORMA)}'.upper())
  lin=R.choices(range(len(LIN)),LINW)[0];ter=R.choices(range(len(TER)),TERW)[0]
  tam=R.choices(['peq','med','gran'],[.55,.33,.12])[0]
  cupo=round({'peq':R.uniform(5,60),'med':R.uniform(60,400),'gran':R.uniform(400,2500)}[tam])*1_000_000
  tipo=R.choices(['bueno','tarde','malo'],[.66,.27,.07])[0]
  if TER[ter]=='JURIDICO':tipo='malo'
  C.append(dict(i=i,cid=str(10100+i*7),nit=nit,nombre=' '.join(nombre.split()),lin=lin,ter=ter,suc=R.randrange(len(SUC)),ven=R.randrange(len(VEN)),cupo=cupo,tam=tam,tipo=tipo,
    alta=D0(2024,12,1)+datetime.timedelta(days=R.randint(0,600)) if R.random()<.25 else D0(2024,12,1)))
# ---------- facturas y pagos simulados ----------
PREF={0:'CN',1:'SA',2:'GA',3:'BQ',4:'ZN',5:'BI',6:'CI',7:'MI',8:'BU',9:'BF',10:'IT',11:'DQ',12:'CL',13:'MD'}
seq=collections.Counter();FAC=[]
def nuevo_num(s):
  seq[s]+=1;return f'{PREF[s]}-{str(30000+seq[s]).zfill(7)}'
ini=D0(2024,12,1)
for c in C:
  pl=plazo(TER[c['ter']]);lam={'peq':1.2,'med':3,'gran':7}[c['tam']]
  d=max(ini,c['alta'])
  while d<=HOY:
    n=sum(1 for _ in range(12) if R.random()<lam/12)
    fin_mes=min(HOY,(D0(d.year+(d.month==12),d.month%12+1,1)-datetime.timedelta(days=1)))
    for _ in range(n):
      em=D0(d.year,d.month,R.randint(d.day,fin_mes.day));
      if em>HOY:continue
      tot=round(min(c['cupo']*.4,R.lognormvariate(math.log(max(800_000,c['cupo']/14)),.7)),2)
      ve=em+datetime.timedelta(days=pl)
      t=c['tipo'];r=R.random()
      if t=='bueno':delay=R.randint(-8,12)
      elif t=='tarde':delay=R.randint(3,45)
      else:delay=R.randint(30,200) if (r<.7 or em<D0(2026,4,1)) else None
      if TER[c['ter']]=='JURIDICO' and em>D0(2025,9,1):delay=None
      pagos=[]
      if delay is not None:
        fp=ve+datetime.timedelta(days=delay)
        if fp<em:fp=em
        if R.random()<.18:
          p1=round(tot*R.uniform(.3,.7),2);f1=em+datetime.timedelta(days=max(1,(fp-em).days//2));pagos=[(f1,p1),(fp,round(tot-p1,2))]
        else:pagos=[(fp,tot)]
      FAC.append(dict(c=c,num=nuevo_num(c['suc']),suc=c['suc'],lin=c['lin'],em=em,ve=ve,tot=tot,pagos=pagos))
    d=fin_mes+datetime.timedelta(days=1)
  # notas crédito abiertas ocasionales
  if R.random()<.05:
    em=HOY-datetime.timedelta(days=R.randint(5,90))
    FAC.append(dict(c=c,num=nuevo_num(c['suc']).replace(PREF[c['suc']],'NC'),suc=c['suc'],lin=c['lin'],em=em,ve=em,tot=-round(R.uniform(.2,4)*1e6,2),pagos=[]))
def saldo(f,d):
  if f['em']>d:return None
  s=f['tot']-sum(v for fp,v in f['pagos'] if fp<=d)
  return round(s,2) if abs(s)>=1 else None
# ---------- proyecciones (archivo del mes) ----------
def isow(d):
  y,w,_=d.isocalendar();return w if y<=2026 else w+53
def proyeccion(base,mes_ini,mes_fin,arch,cargado,k,mk,mes):
  fac=collections.Counter();cli={};porSem=collections.Counter()
  for f in FAC:
    s=saldo(f,base)
    if not s or s<=0:continue
    t=f['c']['tipo']
    if f['ve']>mes_fin+datetime.timedelta(days=5) or R.random()<(.25 if t=='bueno' else .45 if t=='tarde' else .8):continue
    fp=(mes_ini+datetime.timedelta(days=R.randint(0,27))) if f['ve']<mes_ini else f['ve']+datetime.timedelta(days=R.randint(0,10) if t!='bueno' else R.randint(-2,4))
    fp=min(max(fp,mes_ini),mes_fin);w=isow(fp)
    fac[(f['c']['cid'],f['num'],w)]+=s;o=cli.setdefault(f['c']['cid'],{'t':0,'s':{}});o['t']+=s;o['s'][str(w)]=o['s'].get(str(w),0)+s;porSem[str(w)]+=s
  for o in cli.values():o['t']=round(o['t']);o['s']={a:round(b) for a,b in o['s'].items()}
  tot=round(sum(porSem.values()))
  doc={'archivo':arch,'cargado':cargado,'cli':cli,'clientes':len(cli),'cruzado':tot,'facturas':len(fac),'filas':len(fac),'k':k,'mes':mes,'mk':mk,'por':'Administrador Demo',
       'porSem':{a:round(b) for a,b in porSem.items()},'sinCliente':[],'sinClienteN':0,'sinClienteV':0,'total':tot}
  txt='\n'.join(f'{c}\t{n}\t{w}\t{round(v)}' for (c,n,w),v in fac.items())
  return doc,{'fac':txt,'archivo':arch,'cargado':cargado},{(c,n):w for (c,n,w) in fac}
pm_nov,pf_nov,_=proyeccion(D0(2026,10,31),D0(2026,11,1),D0(2026,11,30),'Proyectado_Noviembre_2026_DEMO.xlsx','2026-11-03T13:00:00.000Z','m24322',24322,'noviembre 2026')
pm_dic,pf_dic,semDic=proyeccion(D0(2026,11,30),D0(2026,12,1),D0(2026,12,31),'Proyectado_Diciembre_2026_DEMO.xlsx','2026-12-01T13:00:00.000Z','m24323',24323,'diciembre 2026')
# ---------- cortes de cartera ----------
B=[(-99999,0),(1,10),(11,30),(31,60),(61,90),(91,120),(121,180),(181,360),(361,10**7)]
CORTES=[D0(2026,m+1,1)-datetime.timedelta(days=1) for m in range(1,12)]+[D0(2026,12,3),HOY]
def snapshot(d):
  return {f['num']:(f,saldo(f,d)) for f in FAC if saldo(f,d) is not None}
SN=[snapshot(d) for d in CORTES]
final=SN[-1];corte=HOY
cidx={};CL=[];FL=[];SEM=['']
def semi(v):
  if v not in SEM:SEM.append(v)
  return SEM.index(v)
for num,(f,s) in sorted(final.items(),key=lambda x:(x[1][0]['c']['i'],x[1][0]['em'])):
  c=f['c']
  if c['cid'] not in cidx:
    cidx[c['cid']]=len(CL);t=TER[c['ter']]
    CL.append([c['cid'],c['nit'],c['nombre'],float(c['cupo']),c['ven'],c['ter'],['COVIFACTURA','DIRECTO','SEGUREXPO','SOLUNION'].index(seguro(t)),c['suc'],'CO',1 if t=='JURIDICO' else 0])
  t=TER[c['ter']];sg=seguro(t)
  w=semDic.get((c['cid'],num))
  sem='juridico' if t=='JURIDICO' else (str(w) if w else ('conciliacion' if R.random()<.01 else ''))
  FL.append([cidx[c['cid']],num,'',ymd(f['em']),ymd(f['ve']),s,f['suc'],f['lin'],round(max(0,s)*FACTOR[sg]),num,['COVIFACTURA','DIRECTO','SEGUREXPO','SOLUNION'].index(sg),semi(sem)])
DATOS={'corte':corte.isoformat(),'cargado':'2026-12-10T20:00:00Z','fuente':'Cartera DEMO (datos ficticios), corte 10/12/2026','V':VEN,'SUC':SUC,'LIN':LIN,'TER':TER,'SEG':['COVIFACTURA','DIRECTO','SEGUREXPO','SOLUNION'],'SEM':SEM,'C':CL,'F':FL,
  'proySem':{'archivo':pm_dic['archivo'],'aplicado':'2026-12-10T21:00:00+00:00','semanas':[49,53]}}
# ---------- histórico ----------
H={'cortes':[],'VEN':VEN,'SUC':SUC,'LIN':LIN,'cl':{},'serie':collections.defaultdict(lambda:[0]*len(CORTES)),'movs':[]}
for k,(d,sn) in enumerate(zip(CORTES,SN)):
  tot=venc=m90=aseg=0;bk=[0]*9;nc=set()
  for num,(f,s) in sn.items():
    dd=(d-f['ve']).days;tot+=s;nc.add(f['c']['cid'])
    if dd>0:venc+=s
    if dd>90:m90+=s
    aseg+=max(0,s)*FACTOR[seguro(TER[f['c']['ter']])]
    for j,(a,b) in enumerate(B):
      if a<=dd<=b:bk[j]+=s;break
    H['serie'][f['c']['cid']][k]=round(H['serie'][f['c']['cid']][k]+s,2)
    H['cl'][f['c']['cid']]=[f['c']['nombre'],f['c']['nit'],f['c']['ven']]
  H['cortes'].append({'fecha':d.isoformat(),'total':round(tot,2),'venc':round(venc,2),'m90':round(m90,2),'aseg':round(aseg),'b':[round(x,2) for x in bk],'nf':len(sn),'nc':len(nc)})
  if k:
    p=SN[k-1];mv=[]
    for num,(f,s) in sn.items():
      if num not in p:mv.append([num,num,f['c']['cid'],0,s,'N' if s>=0 else 'R',f['suc'],f['lin']])
      elif abs(s-p[num][1])>=.5:mv.append([num,num,f['c']['cid'],p[num][1],s,'A' if s<p[num][1] else 'U',f['suc'],f['lin']])
    for num,(f,s) in p.items():
      if num not in sn:mv.append([num,num,f['c']['cid'],s,0,'C' if s>0 else 'X',f['suc'],f['lin']])
    H['movs'].append({'de':k-1,'a':k,'rows':mv})
H['serie']=dict(H['serie'])
# ---------- pagos consolidados (hasta 09/11/2026) y recaudo diario (10/11 a 10/12) ----------
PC=D0(2026,11,9);RD=D0(2026,11,10)
pm=collections.defaultdict(lambda:collections.defaultdict(lambda:[0,0,0,0,0,0,0,0,0,0]));ptot=collections.defaultdict(lambda:[0,0,0]);pfil=0
dd=collections.defaultdict(lambda:collections.defaultdict(float));fp=collections.defaultdict(list);rfil=0
fk=lambda nit,fac:nit.lstrip('0')+'|'+re.sub(r'\D','',fac).lstrip('0')
for f in FAC:
  for d,v in f['pagos']:
    if d>HOY:continue
    nit=f['c']['nit']
    if d<=PC:
      a=pm[nit][ymi(d)];a[1]+=v;a[2]+=v;a[3]+=v*(d-f['em']).days;mora=max(0,(d-f['ve']).days);a[4]+=v*mora;a[6]=max(a[6],mora);pfil+=1
      t=ptot[ymi(d)];t[0]+=v;t[1]+=v;t[2]+=v*(d-f['em']).days
    elif d>=RD:
      dd[nit][dn70(d)]+=v;fp[fk(nit,f['num'])].append([dn70(d),round(v,2)]);rfil+=1
PAGOS={'fuente':'Pagos consolidados DEMO.xlsx','corte':PC.isoformat(),'desde':24299,'hasta':24322,'filas':pfil,'omit':0,'usadas':pfil,
  'tot':{str(k):[round(x) for x in v] for k,v in ptot.items()},'m':{n:{str(k):[round(x) for x in v] for k,v in o.items()} for n,o in pm.items()}}
alld=[d for o in dd.values() for d in o]
RECAUDO={'fuente':'Recaudo DEMO.xlsx','cargado':'2026-12-10T21:00:00+00:00','desde':min(alld),'pcorte':max(alld),'filas':rfil,'omit':0,'total':round(sum(v for o in dd.values() for v in o.values())),
  'dd':{n:{str(d):round(v,2) for d,v in o.items()} for n,o in dd.items()},'fp':dict(fp)}
# ---------- ventas (oct 2025 a nov 2026) ----------
vm=collections.defaultdict(lambda:collections.defaultdict(lambda:[0,0,0,0,0]));vt=collections.defaultdict(lambda:[0,0,0,0])
for f in FAC:
  k=ymi(f['em'])
  if 24309<=k<=24322 and f['tot']>0:
    a=vm[f['c']['nit']][k];a[0]+=f['tot'];a[3]+=f['tot'];a[4]+=1
for nit,o in vm.items():
  for k,a in o.items():
    if R.random()<.35:x=round(a[0]*R.uniform(.05,.3));a[1]+=x;a[3]+=x
    if R.random()<.15:x=-round(a[0]*R.uniform(.01,.08));a[2]+=x;a[3]+=x
    t=vt[k];[t.__setitem__(i,t[i]+a[i]) for i in range(4)]
VENTAS={'fuente':'Ventas DEMO.xlsx (datos ficticios)','fin':24321,'corteVentas':'2026-11-30','desde':24309,'hasta':24322,'filas':sum(a[4] for o in vm.values() for a in o.values()),'omit':0,'usadas':sum(a[4] for o in vm.values() for a in o.values()),
  'tot':{str(k):[round(x) for x in v] for k,v in vt.items()},'sinBase':{'clientes':0,'credito':{}},'m':{n:{str(k):[round(x) for x in a] for k,a in o.items()} for n,o in vm.items()}}
# ---------- riesgo externo ----------
T={'RIIM':['Máximo','Mínimo','Elevado','Moderado','Default','NC'],'Comportamiento en Pagos (ICP)':['Crítico','Deficiente','Bueno','Aceptable','Impago','ND'],'Antigüedad':['ND','Consolidación','Afianzada','Desarrollo','Embrionaria'],
   'Incidencias Judiciales':['ND','Gravedad media','Sin gravedad','Gravedad baja','En concurso','Gravedad alta','Gravedad elevada'],'Forma legal':['ND','Otras','Anónimas','Empresario Individual','Limitadas'],'Antigüedad Ventas':['Cliente Antiguo','Cliente Nuevo','Desconocido'],'Volumen Ventas':['Gran Cuenta','Mediana Cuenta','Pequeña Cuenta','Desconocido']}
RM={}
for c in C:
  if R.random()<.08:continue
  riim={'bueno':R.choice([1,3]),'tarde':R.choice([3,2]),'malo':R.choice([2,0,4])}[c['tipo']];icp={'bueno':R.choice([2,3]),'tarde':R.choice([3,1]),'malo':R.choice([1,0,4])}[c['tipo']]
  RM[c['nit']]=[c['cid'],riim,icp,R.choice([1,2,3]),R.choice([2,2,2,3,1]),3 if len(c['nit'])<9 else R.choice([1,2,4]),0 if c['alta']==ini else 1,{'gran':0,'med':1,'peq':2}[c['tam']],round(c['cupo']*R.uniform(.6,1.5),-5)]
RIESGO={'mes':'noviembre 2026','fuente':'Riesgo DEMO.xlsx','filas':len(RM),'sinLimite':0,'T':T,'cols':list(T.keys()),'m':RM}
# ---------- acceso: perfiles (estructura) y usuarios ficticios ----------
A=json.load(open(perf));A=A.get('data',A)
U=lambda i,n,e,p,est='Activo':{'id':i,'nombre':n,'doc':'','email':e,'perfil':p,'vendedor':'','acceso':'Microsoft 365 (inicio de sesión único)','estado':est,'ultimo':'','atrib':'','segs':[],'sel':None}
ACC={'param':A.get('param',{}),'perfiles':A['perfiles'],'segCob':A.get('segCob',{'constr':[]}),'pbi':[],'actualizado':'2026-12-10T21:00:00.000Z',
  'usuarios':[U('U1','Administrador Demo','admin@demo.example','P-admin'),U('UG1','Laura Gómez (demo)','laura.gomez@demo.example','P-gh30'),U('UG2','Carlos Ruiz (demo)','carlos.ruiz@demo.example','P-gconst'),
              U('UG3','Diana Torres (demo)','diana.torres@demo.example','P-gm30'),U('UA1','Julián Pérez (demo)','julian.perez@demo.example','P-mwmkz2wh'),U('UC1','Sofía Herrera (demo)','sofia.herrera@demo.example','P-comercial','Inactivo')]}
# ---------- gestiones de ejemplo ----------
venc_cli=[c for c in CL if any(f[0]==cidx[c[0]] and (HOY-datetime.datetime.strptime(str(f[4]),'%Y%m%d').date()).days>0 and f[5]>0 for f in FL)]
G=[];ges=['Laura Gómez (demo)','Carlos Ruiz (demo)','Diana Torres (demo)']
for j,c in enumerate(R.sample(venc_cli,min(24,len(venc_cli)))):
  fecha=HOY-datetime.timedelta(days=R.randint(0,20));tipo=R.choice(['Llamada','Correo','WhatsApp','Visita'])
  prom=R.random()<.55;fc=fecha+datetime.timedelta(days=R.randint(2,12))
  g={'id':f'GD{j:03d}','cid':c[0],'fecha':fecha.isoformat(),'hora':f'{R.randint(8,17):02d}:{R.choice(["05","20","35","50"])}','tipo':tipo,
     'resultado':'Promesa de pago' if prom else R.choice(['Sin respuesta','Envía soporte de pago','Solicita estado de cuenta','Novedad: diferencia de precio']),
     'gestor':R.choice(ges),'obs':'Gestión de ejemplo (datos ficticios).'}
  if prom:g.update({'fcomp':fc.isoformat(),'vcomp':round(R.uniform(2,40))*1_000_000,'estado':'pendiente'})
  G.append(g)
# ---------- salida ----------
W=lambda n,g,o:open(f'{out}/{n}.js','w',encoding='utf-8').write(f'window.{g}='+json.dumps(o,ensure_ascii=False,separators=(',',':'))+';\n')
W('datos','CARTERA',DATOS);W('historico','HIST',H);W('recaudo','RECAUDO',RECAUDO);W('pagos','PAGOS',PAGOS);W('ventas','VENTAS',VENTAS);W('riesgo','RIESGO',RIESGO)
json.dump(pm_nov,open(f'{out}/pm_m24322.json','w'),ensure_ascii=False);json.dump(pm_dic,open(f'{out}/pm_m24323.json','w'),ensure_ascii=False)
json.dump(pf_nov,open(f'{out}/pf_m24322.json','w'),ensure_ascii=False);json.dump(pf_dic,open(f'{out}/pf_m24323.json','w'),ensure_ascii=False)
json.dump(ACC,open(f'{out}/acceso.json','w'),ensure_ascii=False)
for g in G:json.dump(g,open(f'{out}/gestiones/{g["id"]}.json','w'),ensure_ascii=False)
json.dump({'k':base64.b64encode(os.urandom(32)).decode(),'alg':'AES-256-GCM','creado':datetime.datetime.now(datetime.timezone.utc).isoformat()},open(f'{out}/llave.json','w'))
c=H['cortes'][-1]
print('clientes',len(CL),'facturas',len(FL),'cartera',round(c['total']/1e6),'vencida',round(c['venc']/1e6),'>90',round(c['m90']/1e6),'| recaudo nov10-dic10',round(RECAUDO['total']/1e6),'filas',rfil,
      '| proy nov',round(pm_nov['total']/1e6),'dic',round(pm_dic['total']/1e6),pm_dic['porSem'],'| gestiones',len(G),'| riesgo',len(RM))
