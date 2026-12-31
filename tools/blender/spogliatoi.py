"""Spogliatoi: l'armadietto da cui si comincia, file chiuse, docce, lavabi, porta a un battente, secchio dello spazzolone.
Misure da schede tecniche: armadio sporco/pulito a due ante 800x500x1800 con feritoie e portacartellino (Holity H471, Sir Safety FH1212), qui alto 1950 perche' dentro
ci sta in piedi una persona. Origine a terra, fronte +Z; i pezzi da muro hanno la schiena a z=0."""
from modulo import *
from negozio import NE,GO,RO,GI,CR
from appesi import felpa
N={}
def pezzo(f): N[f.__name__]=f; return f
AC='acciaio'; T_='#6f8187'; T2='#5d6d72'; L_,H_,P_=.80,1.95,.52
bul=lambda c,r=.006,h=.004,rot=(90,0,0):cil(r,h,6,c,rot,.001)
def _cassa(A,soglia=.055):                                                    # soglia: chi ne esce camminando non deve inciampare
    A([sca(L_,h,P_,(0,y,0),.002) for y,h in((.012,.02) if soglia>.03 else (.005,.008),(H_-.01,.02))]+[sca(L_,H_-.03,.014,(0,H_/2,-P_/2+.007),.002)]+[sca(.016,H_-.03,P_,(s*(L_/2-.008),H_/2,0),.003) for s in(-1,1)],'vernice',T_,1.,1.5)
    A([sca(.018,H_-.06,.022,(s*(L_/2-.022),H_/2,P_/2-.014),.002) for s in(-1,1)]+[sca(L_-.04,.05,.018,(0,H_-.04,P_/2-.012),.002),sca(L_-.04,soglia,.018,(0,.018+soglia/2,P_/2-.012) if soglia>.03 else (0,soglia/2,P_/2-.012),.002)],'vernice',T2,1.,1.6)
def _porta(A,s,f=lambda m:m):
    """Anta di 383 mm: cardine nell'origine, si estende verso s*X; feritoie in alto e in basso, rinforzo dietro, cartellino, maniglia col lucchetto."""
    X=lambda x:s*x; w=.381; cx=X(w/2+.001); A([f(m) for m in [sca(w,1.82,.016,(cx,.985,0),.004)]],'vernice',T_,1.,1.7); A([f(m) for m in [sca(w-.05,.030,.014,(cx,y,-.014),.003) for y in(.13,.985,1.84)]+[sca(.05,1.68,.012,(cx,.985,-.013),.003)]],'vernice',T2,1.,1.2)
    L=[(cx,y) for b in(.27,1.60) for y in(b,b+.032,b+.064,b+.096)]; A([f(sca(.19,.007,.0045,(x,y,.0082),.001)) for x,y in L],'vernice','#0f1416',1.3,0,occ=False); A([f(sca(.20,.006,.010,(x,y+.007,.010),.002)) for x,y in L],'vernice',T_,1.,1.2)
    A([f(m) for m in [sca(.085,.036,.003,(cx,1.50,.0095),.001),sca(.030,.115,.007,(X(w-.035),1.03,.011),.003)]],'zinco'); A(f(sca(.072,.024,.0015,(cx,1.50,.0115),0)),'vernice','#e6dfc8',1.4,0); A([f(m) for m in [fil([(X(w-.035),1.055,.014),(X(w-.035),1.055,.040),(X(w-.035),.995,.040),(X(w-.035),.995,.014)],.0055,6)]],AC); A([f(cil(.006,.055,8,(X(.0),y,.004),(0,0,0),.001)) for y in(.22,.985,1.75)],'zinco')
@pezzo
def armadio():
    """L'armadietto 0417 senza le ante: divisorio svitato, ripiano appoggiato al fondo, ometto storto, foto e un calendario di turni."""
    A=Pezzo(fit=.40,raggi=36,R=.55); _cassa(A,.014); A(fil([(-.38,1.885,-.10),(.38,1.885,-.10)],.009,8),'zinco'); A(fil([(-.27,1.89,-.10),(-.27,1.84,-.10),(-.19,1.79,-.13),(-.35,1.785,-.07),(-.27,1.84,-.10)],.003,5),'zinco')
    A(sca(.36,.30,.010,(.17,.165,-P_/2+.030),.002,(-5,0,3)),'vernice',T2,1.,1.6); A([bul((x,y,-P_/2+.016)) for x in(-.02,) for y in(.35,.75,1.15,1.5)],'zinco',occ=False)
    A(st('turni',.17,.12,(-.20,1.52,-P_/2+.0155),(0,0,-3)),'stampe'); A(st('foglio',.11,.15,(.19,1.50,-P_/2+.0155),(0,0,4)),'stampe'); return A
@pezzo
def armadio_sx():
    A=Pezzo(False,fit=.45,raggi=30,R=.5); _porta(A,1); A(st('uomo',.10,.05,(.19,1.36,.0092),(0,0,-2)),'stampe'); A(st('eterna',.15,.05,(.19,1.45,-.0195),(0,180,0)),'stampe'); return A
@pezzo
def armadio_dx():
    A=Pezzo(False,fit=.45,raggi=30,R=.5); _porta(A,-1); return A
@pezzo
def armadi():
    """Lo stesso armadio, chiuso: si ripete in fila."""
    A=Pezzo(fit=.45,raggi=32,R=.55,fila=(0,L_)); _cassa(A); 
    for s in(1,-1): _porta(A,s,lambda m,s=s:m.mv((-s*.383,0,P_/2+.004),(0,-s*.6,0)))
    x=.383-.346; A([fil([(-x-.008,.985,P_/2+.046),(-x-.008,1.010,P_/2+.046),(-x+.008,1.010,P_/2+.046),(-x+.008,.985,P_/2+.046)],.0025,5),sca(.032,.032,.015,(-x,.968,P_/2+.046),.004)],AC); return A
@pezzo
def armadi_aperti():
    """Armadio lasciato di corsa: un'anta spalancata, dentro una felpa e un paio di scarpe."""
    A=Pezzo(fit=.42,raggi=34,R=.55); _cassa(A); _porta(A,1,lambda m:m.mv((-.383,0,P_/2+.004),(0,-118,0))); _porta(A,-1,lambda m:m.mv((.383,0,P_/2+.004),(0,1.5,0))); A(sca(.012,H_-.10,P_-.06,(0,H_/2,-.01),.002),'vernice',T2,1.,1.4)
    A(fil([(-.38,1.80,-.02),(0,1.80,-.02)],.009,8),'zinco'); A(fog(lambda u,v:(-.195+(u-.5)*(.20+.06*v),1.72-.66*v,.0+.055*math.sin(u*12+1.3)*(.35+v)*.6-.05*abs(u-.5)),16,9,.004,80),'tessuto','#8c1c18',1.7,0)
    for i,x in enumerate((-.27,-.14)): A(fog(lambda u,v,x=x:(x+.045*math.cos(2*math.pi*u)*(1-.30*v**3),.028+.085*v*(1 if math.sin(2*math.pi*u)<.2 else .62),.0+.125*math.sin(2*math.pi*u)*(1-.10*v)),16,6,.004,60),'vernice','#201d1c',1.3,.4); A(sca(.092,.024,.262,(x,.034,.0),.010),'vernice','#0f0f10',1.4,0)
    return A
@pezzo
def doccia():
    """Posto doccia da 1 m: setto piastrellato, soffione a fungo, miscelatore a vista, portasapone, calcare."""
    A=Pezzo(fit=.45,raggi=32,R=.6); A(sca(.09,1.98,1.02,(-.50,.99,.51),.004),'maiolica','#cfd0c6',1.,1.2); A(sca(.105,.03,1.035,(-.50,1.992,.515),.006),'vernice','#a9aaa2',.9,1.2); A([sca(.94,.05,.06,(.02,.025,1.0),.012)],'maiolica','#b9bab0',1.1)
    A(fil([(0,1.12,.035),(0,2.10,.035),(0,2.17,.06),(0,2.20,.12),(0,2.20,.26),(0,2.17,.31)],.011,10),AC); A(tor([(.012,.055),(.018,.04),(.060,.012),(.066,.004),(.062,0),(0,.001)],22,(0,2.115,.318),(-16,0,0)),AC); A(cil(.056,.003,20,(0,2.1125,.319),(-16,0,0)),'vernice','#23282a',1.2,0,occ=False)
    A([sca(.20,.055,.050,(0,1.10,.045),.018)],AC); A([cil(.024,.045,14,(s*.115,1.10,.045),(0,0,90)) for s in(-1,1)],AC); A([cil(.0245,.010,14,(s*.128,1.10,.045),(0,0,90)) for s in(-1,1)],'vernice',RO,.7); A([cil(.030,.008,16,(s*.075,1.10,.006),(90,0,0)) for s in(-1,1)]+[fil([(s*.075,1.10,.01),(s*.075,1.10,.03)],.012,8) for s in(-1,1)],AC)
    A([fil([(.26,1.22,.01),(.26,1.22,.10),(.40,1.22,.10),(.40,1.22,.01)],.004,6)]+[fil([(x,1.22,.01),(x,1.22,.10)],.0028,5) for x in(.285,.31,.335,.36,.385)],AC); A(sca(.075,.024,.045,(.33,1.237,.055),.010,(0,18,0)),'vernice','#d9c9a4',.6,0); return A
@pezzo
def tenda_doccia():
    """Tenda da doccia tirata a meta': anelli, pieghe che si aprono in basso, muffa al bordo. Origine a terra, larga 1 m lungo X."""
    A=Pezzo(False,fit=.4,raggi=26,R=.35); A(fil([(-.5,1.94,0),(.5,1.94,0)],.011,8),AC); w=.56; g=np.random.RandomState(5); fa=g.uniform(-.5,.5,3)
    f=lambda u,v:(-.46+w*u+.018*math.sin(9*v+3*u)*v,1.90-1.72*v+.012*math.sin(u*40)*v,(.034+.030*v)*math.sin(2*math.pi*(6*u+.10*math.sin(3*v+fa[0])))+.022*math.sin(2.1*u*math.pi+fa[1]*4)*v); A(fog(f,64,14,.0025,75),'tessuto','#b9b6a4',.95,.3,1.3)
    A([fil([(x+.016*math.cos(a),1.925+.022*math.sin(a),0) for a in np.linspace(0,2*np.pi,10,endpoint=False)],.0025,4,True) for x in np.linspace(-.45,.09,7)],AC); return A
@pezzo
def lavabi():
    """Lavabo a canale per tre, specchio lungo annerito ai bordi, rubinetti a croce, sapone, salviette finite."""
    A=Pezzo(False,fit=.4,raggi=32,R=.55); W=1.80; B=[(0,.62),(.46,.70),(.48,.86),(.445,.862),(.425,.74),(.06,.685),(.04,.862),(0,.865)]
    A(est([(-z,y) for z,y in B][::-1],W,(0,0,0),(0,90,0),.010),'vernice','#d8d6ca',.45,1.2); A([sca(.035,.25,.47,(s*(W/2-.015),.745,.237),.012) for s in(-1,1)],'vernice','#d8d6ca',.45,1.2)
    for x in(-.6,0,.6): A([fil([(x,1.0,.01),(x,1.0,.10),(x,.985,.17),(x,.955,.185)],.011,9),cil(.022,.030,12,(x,1.0,.022),(90,0,0)),cil(.010,.045,10,(x,1.028,.055))],AC); A([fil([(x-.032,1.054,.055),(x+.032,1.054,.055)],.006,7),fil([(x,1.054,.023),(x,1.054,.087)],.006,7)],AC); A(cil(.030,.004,14,(x,.700,.24),(0,0,0)),AC)
    A(fil([(0,.66,.22),(0,.44,.22),(.02,.39,.20),(.04,.44,.16),(.04,.46,.02)],.022,10),'zinco'); A(sca(W,.62,.010,(0,1.52,.010),.003),AC,'#d7dedc',.12,0); A(telaio(W-.004,.616,[(0,.010),(.004,.022),(.022,.022),(.026,0)],(0,1.52,.0)),'vernice','#8a8d86',1.,1.3)
    A([sca(.10,.18,.085,(1.02,1.42,.045),.012)],'vernice','#d5d2c4',.8,1.); A(sca(.05,.05,.004,(1.02,1.40,.089),.002),'vernice','#1f2426',.5,0); A(st('mani',.20,.20,(1.02,1.68,.008)),'stampe'); return A
@pezzo
def anta_sp():
    """Battente singolo 1,20 x 2,10: cardine nell'origine, si estende verso +X. +Z guarda gli spogliatoi."""
    A=Pezzo(fit=.5,raggi=30,R=.5); T='#5f7a6e'; w=1.20; A(sca(w,2.09,.048,(w/2,1.055,0),.005),'vernice',T,1.,1.8)
    for z in(-1,1):
        f=z*.024; A(sca(w-.06,.30,.003,(w/2,.19,f+z*.0012),.001),AC,'#c9cdcc',1.2,1.); A(telaio(.26,.40,[(0,-.004),(.004,.016),(.026,.016),(.032,-.004)],(0,0,0)).mv((0,0,0),(0,0 if z>0 else 180,0)).mv((w/2,1.62,f)),'vernice','#39423f',.9,1.4); A(sca(.26,.40,.003,(w/2,1.62,f+z*.001),0),'vernice','#0d1417',.12,0,0)
        A([sca(.0016,.40,.001,(w/2+x,1.62,f+z*.003),0) for x in(-.09,-.045,0,.045,.09)]+[sca(.26,.0016,.001,(w/2,1.62+y,f+z*.003),0) for y in np.arange(-.16,.17,.054)],'zinco',occ=False)
        A(sca(.046,.23,.008,(w-.075,1.02,f+z*.004),.003),AC); A(fil([(w-.075,1.06,f+z*.006),(w-.075,1.06,f+z*.046),(w-.095,1.06,f+z*.054),(w-.205,1.055,f+z*.054)],.0095,8),AC); A(cil(.010,.010,10,(w-.075,.965,f+z*.009),(90,0,0)),AC)
    A([cil(.013,.13,10,(0,y,-.020)) for y in(.28,1.05,1.85)],'zinco'); A(sca(.24,.055,.042,(.22,1.99,-.046),.008),'vernice','#8d928e',.9); A(st('uscita',.32,.16,(w/2,1.30,.0255)),'stampe'); return A
@pezzo
def telaio_sp():
    """Cassa in lamiera piegata per un vano di 1,25 x 2,15 spesso 1 m: solo il filo verso il magazzino."""
    A=Pezzo(fit=.6,raggi=28,R=.5); A([sca(.05,2.17,.13,(s*.627,1.085,0),.006) for s in(-1,1)]+[sca(1.30,.05,.13,(0,2.15,0),.006)],'vernice','#39423f',1.,1.7); A(sca(1.24,.012,.12,(0,.006,0),.003),AC); return A
@pezzo
def secchio():
    """Secchio su ruote con strizzatore: dentro c'e' acqua del 1998."""
    A=Pezzo(fit=.35,raggi=34,R=.45); Y='#c99a1e'; q=lambda a,k:(math.copysign(abs(math.cos(a))**k,math.cos(a)),math.copysign(abs(math.sin(a))**k,math.sin(a)))
    pr=[(.0,.082),(.150,.082),(.160,.092),(.184,.345),(.196,.352),(.194,.362),(.178,.356),(.152,.100),(.0,.096)]; n=36
    v=np.concatenate([[(r*1.20*q(a,.55)[0],y,r*.86*q(a,.55)[1]) for a in np.linspace(0,2*np.pi,n,endpoint=False)] for r,y in pr]); t=[]
    for i in range(len(pr)-1):
        for j in range(n): k=(j+1)%n; t+=[[i*n+j,(i+1)*n+k,i*n+k],[i*n+j,(i+1)*n+j,(i+1)*n+k]]
    v,t=np.array(v),np.array(t); ok=np.linalg.norm(np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]),axis=1)>1e-9; A(Me(v,t[ok],ang=50),'vernice',Y,.9,1.5)
    A(fog(lambda u,v:((u-.5)*.376*min(1,.80+.9*min(v,1-v)),.255,(v-.5)*.272),10,8,0,80),'vernice','#2a2a22',.10,0,0,occ=False)
    for sx in(-1,1):
        for sz in(-1,1): A(cil(.032,.022,14,(sx*.135,.032,sz*.095),(0,0,90)),'vernice','#1b1c1e'); A([sca(.034,.045,.012,(sx*.135,.060,sz*.095+z),.002) for z in(-.019,.019)]+[sca(.040,.006,.050,(sx*.135,.080,sz*.095),.002)],'zinco')
    A([sca(.012,.16,.24,(-.215+.075*i,.40,0),.003,(0,0,s)) for i,s in((0,7),(1.75,-7))],'vernice','#3a4a5e',.9,1.4); A([sca(.012,.10,.012,(-.15,.39,z),.002) for z in(-.10,-.06,-.02,.02,.06,.10)],'vernice','#3a4a5e',.9); A(fil([(-.225,.44,.13),(-.245,.60,.135),(-.25,.72,.135)],.011,8),'zinco'); A(fil([(-.25,.70,.135),(-.253,.79,.135)],.016,8),'vernice',NE)
    A(fil([(.222,.34,-.10),(.262,.36,-.10),(.275,.37,0),(.262,.36,.10),(.222,.34,.10)],.0055,6),'zinco'); return A
def registra(D): D.update(N)
