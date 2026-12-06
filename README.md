# Dashboard aFRR Suisse 1 MW (GitHub Pages)

Copie statique de l'artefact Claude « aFRR Suisse 1 MW » (https://claude.ai/artifact/Pk4MZWYS3dk4BvCduFm8na).

- `index.html` : la page de l'artefact. Hors de claude.ai, elle lit `data.json` au lieu de la base de l'artefact
  (petit script ajouté juste avant le script principal). Sans `data.json`, elle affiche l'instantané intégré.
- `sec/AAAA-MM.json` : documents « énergie à la seconde » (trop gros pour l'export), poussés tels quels par la tâche « Mise à jour aFRR Suisse — énergie à la seconde (cloud) » (19 h 47), puis repris dans data.json.
- `data.json` : export des collections `meta/status`, `months`, `weekly`, `weeklyHist`, `market` et `sec` de la base,
  régénéré et poussé chaque jour par la tâche planifiée Claude « (tâche « Publication dashboard aFRR sur GitHub Pages (cloud) », 20 h 13, heure de Zurich).
- `tools/build_data.py` : assemble `data.json` à partir des documents exportés (`python3 -I tools/build_data.py --src DOSSIER --out data.json`).

Publication : Settings → Pages → Deploy from a branch → `main`, dossier `/ (root)`.
