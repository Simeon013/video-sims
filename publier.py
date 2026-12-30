# Envoie une video sur les comptes via Buffer.
#   python3 publier.py --comptes                      liste les comptes connectes
#   python3 publier.py devine_0004 [--heure 2027-01-02T17:00:00Z] [--essai]
# comptes.json : {"devine":["id_du_compte", ...], "course":[...], "arene":[...]}
# La cle n'est jamais dans le code : le proxy de l'environnement l'ajoute aux requetes.
import json, os, sys, base64, random, argparse, urllib.request, urllib.error
CLE=os.environ.get('BUFFER_API_KEY','cle-ajoutee-par-le-proxy')
def http(url,data,h):
    q=urllib.request.Request(url,data=data,headers={'Authorization':'Bearer '+CLE,'User-Agent':'video-sims',**h})
    try: return json.loads(urllib.request.urlopen(q,timeout=300).read())
    except urllib.error.HTTPError as e: sys.exit(f'Buffer a repondu {e.code} : {e.read()[:300].decode(errors="replace")}')
def gql(q,**v):
    d=http('https://api.buffer.com',json.dumps(dict(query=q,variables=v)).encode(),{'Content-Type':'application/json'})
    if d.get('errors'): sys.exit('Buffer : '+json.dumps(d['errors'])[:400])
    return d['data']
def org(): return gql('{account{organizations{id name}}}')['account']['organizations'][0]['id']
def comptes(): return gql('query($o:OrganizationId!){channels(input:{organizationId:$o}){id name service type}}',o=org())['channels']
def envoyer(f):
    b=lambda s:base64.b64encode(s.encode()).decode(); d=open(f,'rb').read()
    a=http('https://uploads.buffer.com/uploads',d,{'Tus-Resumable':'1.0.0','Content-Type':'application/offset+octet-stream','Upload-Length':str(len(d)),'Upload-Metadata':f'filename {b(os.path.basename(f))},organizationId {b(org())}'}); assert a['status']=='ready',a; return a['id']
TXT=dict(devine=['Can you get 5 out of 5? Comment your score','Nobody gets the last one. Your score?','5 rounds, easy to impossible. How far did you get?','What was your score? Be honest','The last one has no colors. Did you get it?'],arene=['Which color did you pick? Be honest','Did your color win?','Red, blue, yellow or green? Pick before it starts','Pick a color and stay loyal. Who is yours?','Your color won or lost? Tell us','Which color should win next time?'],
 course=['Marble World Cup, {g}. Did your country make it?','{g}. Biggest comeback so far? Who did you pick?','{g}. Comment your country before the start'],survie=['{g}. Last one is out. Did your country survive?','{g}. Every stage, one country is gone. Who did you pick?'],duel=['{g}. One on one, no second chance. Who did you pick?','{g}. Did your country survive the knockouts?'])
TAG=dict(devine='#guess #quiz #satisfying',arene='#pickacolor #satisfying #simulation',course='#marblerace #countries #satisfying')
def texte(nom):
    t=nom.split('_')[0]; e=json.load(open('episodes.json'))[nom]; return random.Random(nom).choice(TXT[e.get('mode',t)]).format(g=e.get('groupe','').title())+' '+TAG[t]
def publier(nom,heure,essai):
    f=f'sorties/{nom}.mp4'; t=nom.split('_')[0]; tx=texte(nom)
    if essai: print('ESSAI',nom,round(os.path.getsize(f)/1e6,1),'Mo |',tx); return
    J=json.load(open('publies.json')) if os.path.exists('publies.json') else {}; a=None
    for c in json.load(open('comptes.json'))[t]:
        if c in J.get(nom,{}): print('deja envoye',nom,c); continue
        a=a or envoyer(f); i=dict(text=tx,channelId=c,schedulingType='automatic',mode='customScheduled' if heure else 'shareNow',assets=[dict(video=dict(id=a))]); 
        if heure: i['dueAt']=heure
        r=gql('mutation($i:CreatePostInput!){createPost(input:$i){... on PostActionSuccess{post{id dueAt status}} ... on MutationError{message}}}',i=i)['createPost']
        if 'post' not in r: sys.exit('refuse par Buffer : '+r.get('message','?'))
        J.setdefault(nom,{})[c]=r['post']['id']; json.dump(J,open('publies.json','w'),indent=1); print('programme',nom,r['post'])
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('nom',nargs='?'); p.add_argument('--comptes',action='store_true'); p.add_argument('--heure'); p.add_argument('--essai',action='store_true'); a=p.parse_args()
    if a.comptes: [print(c) for c in comptes()]
    else: publier(a.nom,a.heure,a.essai)
