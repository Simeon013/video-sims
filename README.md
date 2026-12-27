# video-sims

Générateur de vidéos verticales (1080×1920, 30 i/s) : simulation physique en Python, rendu 3D avec three.js, son synthétisé.

| Type | Contenu |
|---|---|
| `devine_*` | Des billes tombent et dessinent peu à peu une image à deviner |
| `course_*` | Course de 8 billes-drapeaux sur un circuit généré au hasard, les 2 premiers sont qualifiés |
| `gelee` | Blocs de gelée qui s'emboîtent, puis reboucle |

## Utilisation

Il faut Python 3 (`pip install numpy numba pillow`), Node, Playwright avec Chromium, ffmpeg et la police Inter Black (chemin dans `rendre.mjs`).

```bash
npm install
```

```bash
./faire.sh devine_01
```

La vidéo arrive dans `sorties/`. `./un.sh <nom>` reprend un rendu interrompu.

## Ajouter un épisode

Tout se décrit dans `episodes.json`.

- **Devinette** : `nom` est un fichier PNG transparent de `sujets/` (ou `eiffel`, dessiné par le code), puis titre, couleurs, `seed`, et `TF` pour la durée.
- **Course** : 8 `pays` (codes à 2 lettres, nom affiché dans `NOMS` de `videos.js`), numéro de `piste` (chaque numéro donne un autre circuit), `modules` pour la longueur, `cible` pour la durée visée en secondes. La course retenue parmi des centaines est la plus serrée ; le pays gagnant n'entre pas dans le choix.

## Images

`sujets/` vient de [Noto Emoji](https://github.com/googlefonts/noto-emoji) (Google, licence Apache 2.0). Les drapeaux viennent de [flag-icons](https://github.com/lipis/flag-icons) (MIT).
