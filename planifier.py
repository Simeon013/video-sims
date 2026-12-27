# Choisit les prochains episodes sans repetition et fait avancer le championnat.
#   python3 planifier.py            -> ajoute un episode de chaque type, affiche leurs noms
#   python3 planifier.py --publie course_0005  -> episode parti ; pour une course, enregistre les qualifies
# Un episode non publie est repris le lendemain au lieu d'etre remplace
import json, sys, random, datetime
from banque import CAT, ARTICLE, PAYS, image
lire=lambda f:json.load(open(f)); 
def ecrire(f,d): json.dump(d,open(f,'w'),indent=1,ensure_ascii=False)
E=lire('etat.json'); EP=lire('episodes.json'); G='ABCDEFGH'
SOMBRE=['#2b2f5c','#4a2358','#123f52','#5a2433','#1f4a3a','#3b2a6b']; VIF=[[38,176,160],[74,120,240],[255,150,80],[60,190,235],[120,96,235],[240,96,130],[250,196,60],[90,190,90]]
PISTE=[['#25cbd8','#7a6cf0','#ff8f6b','#3fc97f'],['#ff7a9c','#ffb347','#5ec8f2','#9b7bff'],['#45d0a0','#4d8df5','#ffd05a','#f77f7f'],['#ff9d5c','#58c4f6','#b58cff','#6fdc8c']]; DUO=[['#6a4df5','#ff7a3d'],['#19a8c9','#ff5b8a'],['#ff9d2e','#5b3df0'],['#22b07d','#ffcf3d'],['#e8486b','#3dc8ff'],['#3a5bff','#ffb52e']]
def neuf(cle,choix,r,garde):
    """Un element pas utilise recemment ; les demandes des commentaires passent d'abord"""
    vus=E['vus'].setdefault(cle,[]); dem=[z for z in E['demandes'].get(cle,[]) if z in choix and z not in vus[-10:]]
    z=dem[0] if dem else r.choice([c for c in choix if c not in vus[-min(garde,len(choix)-2):]])
    if dem: E['demandes'][cle].remove(z)
    vus.append(z); return z
def devine(n,r):
    c=r.choice([k for k in CAT if k!=E.get('derniere_cat')]); E['derniere_cat']=c; nom=neuf('devine',list(CAT[c]),r,999); image(nom); m=r.choice(SOMBRE)
    return dict(nom=nom,titre='GUESS THE '+c,fond=r.choice(VIF),theme=dict(mur=m,bande='#ffd34d',encre=m),seed=n+100)
def matiere(n,r):
    o=neuf('matiere',list(ARTICLE),r,999); image(o); a=[z for z in('press','ball','grid') if z!=E.get('derniere_action')]; act=r.choice(a); E['derniere_action']=act
    # le caoutchouc ne passe pas la grille
    dur=r.choice([['ICE','SAND'],['JELLY' if act=='grid' else 'RUBBER','ICE'],['SAND','JELLY']]); mats=(dur+[r.choice(['HONEY','CLAY','BUTTER'])]); r.shuffle(mats)
    return dict(objet=o,article=ARTICLE[o],matieres=mats,action=act,theme=r.choice(DUO),taille=.74 if act=='grid' else .84,duree=dict(press=4.2,ball=3.6,grid=5.)[act])
def course(n,r):
    c=E['coupe']; k=c['etape'] # 0-7 groupes, 8-9 demi-finales, 10 finale
    if k==0 and not c['groupes']:
        dem=[z for z in E['demandes'].get('course',[]) if z in PAYS][:20]; autres=[p for p in PAYS if p not in dem]; r.shuffle(autres); t=(dem+autres)[:64]; r.shuffle(t); c['groupes']=[t[i*8:i*8+8] for i in range(8)]; E['demandes']['course']=[]
    if k<8: p=c['groupes'][k]; q=2; titre=f'GROUP {G[k]}'; suite=f'Next: Group {G[k+1]}. Is your country in?' if k<7 else 'Next: the semi-finals!'
    elif k<10: s=c['qualifies']; p=s[(k-8)*8:(k-8)*8+8]; q=4; titre=f'SEMI-FINAL {k-7}'; suite='Next: Semi-final 2!' if k==8 else 'Next: THE FINAL!'
    else: p=c['demi']; q=1; titre='THE FINAL'; suite='New World Cup starts next. Is your country in?'
    assert len(p)==8,'la course precedente n a pas de resultat'
    return dict(groupe=titre,pays=p,q=q,suite=suite,piste=n+100,modules=6 if k<10 else 9,cible=19 if k<10 else 27,theme=r.choice(PISTE))
def resultat(nom):
    d=lire(f'data/{nom}.json'); c=E['coupe']; k=c['etape']; assert E['en_cours'].get('course')==nom,'deja enregistre'
    g=[d['pays'][i] for i in d['cl'][:d['q']]]
    if k<8: c['qualifies']+=g
    elif k<10: c['demi']+=g
    else: E['palmares'].append(dict(coupe=c['numero'],champion=g[0]))
    c['etape']+=1
    if k==10: E['coupe']=dict(numero=c['numero']+1,etape=0,groupes=[],qualifies=[],demi=[])
    E['en_cours'].pop('course'); print('qualifies',g)
if len(sys.argv)>2 and sys.argv[1]=='--publie':
    t=sys.argv[2].split('_')[0]
    if t=='course': resultat(sys.argv[2])
    else: E['en_cours'].pop(t,None)
else:
    r=random.Random(); L=[]
    for t,f in(('devine',devine),('course',course),('matiere',matiere)):
        if t in E['en_cours']: L.append(E['en_cours'][t]); continue
        E['numero'][t]+=1; n=E['numero'][t]; cle=f'{t}_{n:04d}'; EP[cle]=f(n,r); E['en_cours'][t]=cle; L.append(cle)
    ecrire('episodes.json',EP); print(*L)
ecrire('etat.json',E)
