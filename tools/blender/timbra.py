"""Timbratrice: il punto di sosta del gioco. Un totem ad arco del 1978 coi quattro nastri della catena che fanno il giro del quadrante, la macchina timbracartellini sotto, le rastrelliere ai lati.
Misure vere: macchina 27 x 34 x 19 cm, feritoia a 1,22 m, cartellino 85 x 185 mm, passo della rastrelliera 62 mm. Origine a terra, dorso a z=-.07, fronte +Z.
Le parti che si muovono (lancette, leva, cartellino) sono pezzi a parte con il perno nell'origine; le posizioni stanno in src/timbra.js."""
from raccolta import *
N={}
def pezzo(f): N[f.__name__]=f; return f
CX,CY=0,1.50; R=.52; BANDA=.030                                                    # centro dell'arco, raggio esterno, larghezza di un nastro
FER=(0,1.262,.150)                                                                 # feritoia
def arco(r0,r1,z,basso,n=36,nr=2):
    """Fascia piana che sale, gira attorno al quadrante e riscende."""
    def f(u,v):
        L=CY-basso; g=math.pi*(r0+r1)/2; s=u*(2*L+g); r=r0+(r1-r0)*v
        if s<L: return V3(-r,basso+s,z)
        if s<L+g: a=math.pi*(1-(s-L)/g); return V3(r*math.cos(a),CY+r*math.sin(a),z)
        return V3(r,CY-(s-L-g),z)
    return fog(f,n*2,nr,0,60)
def sagoma(r,basso,n=40): return [(r,basso)]+[(r*math.cos(a),CY+r*math.sin(a)) for a in np.linspace(0,math.pi,n)]+[(-r,basso)]
def rastrelliera(A,x,seme,vuoti=()):
    W=.176; H=.56; y0=.905; A([sca(W,H,.004,(x,y0+H/2,.006),.001)],'vernice','#4d1512',.9); A([sca(.007,H+.012,.036,(x+s*(W/2+.002),y0+H/2,.022),.002) for s in(-1,1)]+[sca(W+.018,.010,.040,(x,y0-.006,.024),.002),sca(W+.018,.008,.036,(x,y0+H+.004,.022),.002)],AC,'#d9d4c6')
    g=np.random.RandomState(seme); n=8
    for i in range(n):
        y=y0+.012+i*.066; A(sca(W-.006,.030,.0025,(x,y+.014,.0365),.0008,(-9,0,0)),AC,'#cfc9ba'); A(sca(W-.006,.0025,.030,(x,y,.022),.0006),AC,'#a9a497')
        for q in(-1,1):
            if (i*2+(q>0)) in vuoti: continue
            a=g.uniform(-1.6,1.6); h=.108; T=lambda m,z=0:uno(m).mv((x+q*.043,y+.004+h/2+g.uniform(0,.006),.0215+z),(-9,0,a)); m=T(sca(.079,h,.0011,(0,0,0),0)); A(m,'vernice','#dcc894',1.4,0,.4); A(uno(et('scheda',.077,h-.004,(0,0,.0012))).mv(m.v.mean(0),(-9,0,a)),'cose')
@pezzo
def timbra_corpo():
    A=Pezzo(fit=.10,raggi=64,R=.5); b=.50
    # telaio: due montanti di tubo, basamento con le viti, dorso chiuso
    A([sca(.86,.030,.36,(0,.015,.02),.006)],'vernice','#2b2321',1.1,.6); A([cil(.011,.008,6,(s*.38,.034,z),(0,0,0),.0015) for s in(-1,1) for z in(-.12,.16)],AC)
    A([cil(.024,.60,24,(s*.36,.32,-.035),(0,0,0),.002) for s in(-1,1)],AC,'#cfcabb',.9); A([tor([(.024,-.012),(.040,-.012),(.040,-.006),(.028,.010),(.024,.010)],28,(s*.36,.042,-.035)) for s in(-1,1)],AC); A(cil(.013,.70,18,(0,.30,-.035),(0,0,90),.001),AC)
    A(est(sagoma(R,b),.052,(0,0,-.030),s=.006),'vernice','#3a1210',1.)
    for i,c in enumerate((CREMA,'#e0782c',ROSSO,'#6f1c18')): r1=R-.006-i*BANDA; A(arco(r1-BANDA+.0025,r1,-.0022+.0006*i,b+.006,40,2),'vernice',c,.9,.3,.2)
    # filetto di metallo che chiude i nastri e bordo esterno
    for r,q in((R-.005-4*BANDA,.0045),(R+.001,.0060)): A(fil([(x,y,.000) for x,y in sagoma(r,b)],q,10),AC,'#d8cfb6')
    # quadrante: cassa tornita, vetro con la luce dentro, visiera
    A(tor([(.158,-.010),(.176,-.010),(.184,.004),(.184,.040),(.178,.052),(.166,.058),(.157,.055),(.1535,.047),(.1535,.030)],72,(CX,CY+.02,0),(90,0,0)),AC,OTT,.8); A(disco('orologio',.1555,.003,56,5).mv((CX,CY+.02,.034)),'quadro')
    # targa sotto il quadrante e macchina
    A(sca(.300,.030,.150,(0,1.300,.062),.008),'vernice',CREMA,.8); mac=[(-.004,1.316),(.120,1.316),(.182,1.276),(.196,1.240),(.196,.985),(.186,.972),(-.004,.972)]
    A(est([(z,y) for z,y in mac][::-1],.270,(0,0,0),(0,-90,0),.006),'vernice',CREMA,1.,.25,.4); A([sca(.274,.012,.190,(0,.978,.098),.003)],'vernice',NE); A([sca(.2715,.007,.002,(0,1.128-i*.012,.1965),0) for i in range(4)],'vernice',CREMA)
    for i,c in enumerate(('#e0782c',ROSSO,'#6f1c18')): A(sca(.2716,.0095,.0024,(0,1.122-i*.0105,.1962),0),'vernice',c)
    A(et('marca',.150,.075,(0,1.045,.1975)),'smalto'); A([cil(.0038,.004,14,(s*.120,y,.197),(90,0,0),.0008) for s in(-1,1) for y in(1.000,1.225)],AC); A([cil(.0105,.006,24,(.105,1.045,.1975),(90,0,0),.001)],AC,OTT); A(sca(.0022,.010,.001,(.105,1.045,.2010),0),'vernice',NE)
    # feritoia sul piano inclinato: bocca, invito di metallo, spia
    an=math.degrees(math.atan2(.040,.062)); P=V3(0,1.297,.1510); T=lambda m:uno(m).mv(P,(90-an if 0 else an,0,0)); A(T(sca(.128,.004,.036,(0,.0010,0),.001)),AC,'#dcd6c6'); A(T(sca(.094,.005,.009,(0,.0012,.002),0)),'vernice','#050505',1,0,0,occ=False); A(T([sca(.004,.012,.030,(s*.052,.006,0),.001) for s in(-1,1)]+[sca(.100,.014,.0025,(0,.008,-.0125),.0008)]),AC)
    A(T(cil(.0095,.006,24,(.092,.004,.002),(0,0,0),.001)),AC); A(T(cil(.0065,.007,20,(.092,.0055,.002),(0,0,0),.0015)),'luce','#ffb040')
    # fianco destro: mozzo della leva; fianco sinistro: feritoie d'aria e cavo che scende
    A([cil(.021,.014,28,(.140,1.175,.105),(0,0,90),.002)],AC); A([sca(.002,.004,.070,(-.1360,1.02+i*.012,.100),0) for i in range(8)],'vernice',NE)
    A(fil([(-.10,.972,.03),(-.10,.93,.03),(-.115,.88,.012),(-.12,.70,.008),(-.12,.505,.006)],.0045,10),'vernice',NE)
    # rastrelliere, targhe, istruzioni
    rastrelliera(A,-.282,3,(5,11)); rastrelliera(A,.282,8,(0,2,3,6,7,9,10,12,13,15)); A(et('entrata',.150,.040,(-.282,1.533,.0105)),'cose'); A(et('uscita',.150,.040,(.282,1.533,.0105)),'cose')
    A([sca(.160,.050,.006,(s*.282,1.533,.004),.001) for s in(-1,1)],AC); A(sca(.262,.134,.006,(0,.830,.004),.001),AC); A(et('istruzioni',.250,.125,(0,.830,.0078)),'cose'); A([cil(.003,.004,10,(sx*.120,.830+sy*.058,.0075),(90,0,0),.0006) for sx in(-1,1) for sy in(-1,1)],AC,OTT)
    return A
@pezzo
def timbra_ore(): A=Pezzo(False,fit=9,raggi=16,R=.05); A(est([(-.0075,-.022),(.0075,-.022),(.0105,.055),(0,.084),(-.0105,.055)],.0026,s=.0006),'vernice','#17110e',.5,0,0); return A
@pezzo
def timbra_minuti():
    A=Pezzo(False,fit=9,raggi=16,R=.05); A(est([(-.0055,-.030),(.0055,-.030),(.0070,.085),(0,.118),(-.0070,.085)],.0022,s=.0005),'vernice','#17110e',.5,0,0); A(cil(.0100,.007,24,(0,0,.002),(90,0,0),.0015),AC,OTT); return A
@pezzo
def timbra_leva():
    """Leva laterale: perno nell'origine, asta in avanti, pomello rosso."""
    A=Pezzo(False,fit=.05,raggi=24,R=.08); A([cil(.0135,.012,24,(0,0,0),(0,0,90),.002),fil([(.002,0,0),(.008,.006,.03),(.012,.016,.085),(.012,.022,.115)],[.0068,.0062,.0055,.0050],12)],AC); m=fog(lambda u,v:V3(.012+.0165*math.sin(math.pi*v)*math.cos(6.2832*u),.024+.0165*math.cos(math.pi*v),.128+.0165*math.sin(math.pi*v)*math.sin(6.2832*u)),20,12,0,80); A(m,'vernice',ROSSO,.6,0,0); return A
@pezzo
def timbra_cartellino():
    """Cartellino del protagonista: origine al centro, scritta verso +Z."""
    A=Pezzo(False,fit=9,raggi=8,R=.05); A(sca(.085,.185,.0009,(0,0,-.0006),0),'vernice','#dcc894',1.2,0,0); A(et('cartellino',.084,.184,(0,0,.0004)),'cose'); return A
def registra(D): D.update(N)
