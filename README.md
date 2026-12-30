# video-sims

Générateur de vidéos verticales (1080×1920, 30 i/s) : simulation physique en Python, rendu 3D avec three.js, son synthétisé.

| Type | Contenu |
|---|---|
| `devine_*` | 5 images à deviner, de facile à impossible : billes qui tombent, cases retournées, image mélangée, zoom, sans couleurs |
| `course_*` | 8 billes-drapeaux sur un circuit tiré au hasard parmi 32 familles d'obstacles, en 5 niveaux. `mode` : `course` (remontées), `survie` (la dernière est éliminée à chaque étape), `duel` (1 contre 1, mis de côté pour l'instant) |
| `matiere_*` | 10 manches : 10 objets, 10 matières, 6 outils, part de l'objet qui survit et matière mystère à la fin |
| `gelee` | Blocs de gelée qui s'emboîtent, puis reboucle |

## Utilisation

Il faut Python 3 (`pip install numpy numba pillow`), Node, Playwright avec Chromium, ffmpeg et la police Inter Black (chemin dans `rendre.mjs`).

```bash
npm install
```

```bash
./faire.sh devine_t1
```

La vidéo arrive dans `sorties/`. `./un.sh <nom>` reprend un rendu interrompu.

## Tout automatique

| Commande | Rôle |
|---|---|
| `./installer.sh` | Prépare une machine neuve |
| `./jour.sh` | Choisit, fabrique et contrôle un épisode de chaque type |
| `./jour.sh --publier` | Fait la même chose, puis programme l'envoi par Buffer |
| `python3 publier.py --comptes` | Liste les comptes connectés à Buffer |

- `etat.json` retient ce qui a déjà servi, l'avancement du championnat et les demandes des commentaires (`demandes`).
- `banque.py` contient les sujets, les objets et les pays.
- `comptes.json` associe chaque type à ses comptes. Il n'est pas envoyé sur GitHub.

## Ajouter un épisode

Tout se décrit dans `episodes.json`.

- **Devinette** : 5 `manches`, chacune `[dessin, révélation, couleur du fond, couleur du mur]`. Le dessin est un PNG transparent de `sujets/` ; révélations : `chute`, `retourne`, `melange`, `zoom`, `gris`.
- **Course** : `mode`, 8 `pays` (codes à 2 lettres, noms dans `banque.py`), `q` qualifiés, numéro de `piste` (chaque numéro donne un autre circuit), `cible` pour la durée visée. La course retenue parmi 500 est la plus serrée ou la plus belle remontée ; le pays gagnant n'entre pas dans le choix.
- **Matières** : 10 `manches`, chacune `[objet, nom affiché, matière, outil, fond, socle]`. Matières et outils : `MAT`, `SPECIAL` et `OUTIL` dans `sim_matiere.py`.

## Images

`sujets/` vient de [Noto Emoji](https://github.com/googlefonts/noto-emoji) (Google, licence Apache 2.0). Les drapeaux viennent de [flag-icons](https://github.com/lipis/flag-icons) (MIT).
