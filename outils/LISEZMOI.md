# Outils de fabrication des vidéos

- `modele_quiz_ep06.py`, `modele_mythe_verite_ep05.py` : scripts complets (PIL + ffmpeg) du style Route Sûre Togo. Copier dans un dossier de travail avec `addons.py`, adapter TOPIC, les scènes `S(...)`, les chemins `wav/` et le fichier de sous-titres.
- `addons.py` : sous-titres mot à mot (pilules sombres, y≈1555, calées sur les silences de la voix) et écran final « barre de recherche @routesuretogo » (2,2 s).
- `epNN_soustitres.txt` : une ligne par scène, phrases séparées par « | » (même nombre de phrases que la voix off de la scène ; texte à l'écran : « zémidjan », chiffres en chiffres).
- Usage : `python3 script.py frames 3.0 12.5` (images de contrôle) puis `python3 script.py sortie.mp4`.
