# video-sims

Générateur de vidéos verticales (1080×1920, 30 i/s) : simulation physique en Python, rendu 3D avec three.js, son synthétisé.

| Nom | Contenu |
|---|---|
| `gelee` | Blocs de gelée qui s'emboîtent, puis reboucle |
| `animal` | Des billes tombent et dessinent un animal |
| `course` | Course de 8 billes-drapeaux |

## Utilisation

Il faut Python 3 (`pip install numpy numba pillow`), Node, Playwright avec Chromium, ffmpeg et la police Inter Black (chemin dans `rendre.mjs`).

```bash
npm install
```

```bash
./faire.sh animal
```

## Varier les vidéos

- `sim_gelee.py` : `main(seed=…)` change l'empilement.
- `sim_animal.py` : la fonction `renard()` dessine l'image à révéler.
- `sim_course.py` : `PAYS` et `piste()` ; les drapeaux et noms sont dans `videos.js`.
