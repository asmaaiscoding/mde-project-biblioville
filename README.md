# TP HAI919I — Du RGPD aux user stories (application n°1 : BiblioVille)

Chaîne IDM complète : MM privacy → (ATL, M2M) → MM user stories → (OCL → String, M2T) → texte
du backlog, conforme à une grammaire EBNF.

- **Rapport** : [rapport/rapport.pdf](rapport/rapport.pdf). La version Markdown
  [rapport/rapport.md](rapport/rapport.md) est générée depuis `rapport/rapport.src.md` ; les codes
  cités y sont inclus directement depuis les artefacts.
- **Script de la vidéo** : [rapport/script_video.md](rapport/script_video.md)

## Artefacts par question

| Question | Artefacts |
|---|---|
| Q1 | `figures/q1_niveaux_privacy.svg`, `privacy/privacy.ecore`, `privacy/biblioville.xmi` |
| Q2 | `privacy/privacy.use` (MM + 3 invariants), `privacy/biblioville.soil`, `privacy/tests/*.cmd` |
| Q3.a | `figures/q3_mm_userstories.svg`, `userstories/userstories.ecore` |
| Q3.b | `userstories/userstories.use` (section `constraints`), `userstories/tests/*.cmd` |
| Q4.a | `figures/q4a_niveaux_userstories.svg` |
| Q4.b | `userstories/backlog_manuel.soil` (oracle écrit à la main) et `backlog_manuel.xmi` (forme EMF dérivée) |
| Q5.b | `atl/privacy2backlog.atl` |
| Q5.c | `atl/backlog_atl.xmi` (sortie ATL réelle), `atl/backlog_atl.soil` (même modèle pour USE) |
| Q6.a | `m2t/backlog.ebnf` (+ `m2t/backlog.lark`, transcription exécutable) |
| Q6.b | `figures/q6b_niveaux_grammaires.svg` |
| Q6.c | opérations `toText()` de `userstories/userstories.use` |
| Q6.d | `m2t/backlog.txt` |

## Reproduire

Prérequis : Java 17+, Maven, Python 3 (`pip install pyecore lark markdown`),
[USE 7.x](https://github.com/useocl/use) (variable `USE_HOME`, sinon le chemin par défaut de
`verif/verifier.py`), Graphviz (pour les figures).

```powershell
powershell -File outils\atl-runner\run-atl.ps1   # compile et exécute la transformation ATL (ATL 4.9, EMFVM)
python verif\verifier.py                         # rejoue et vérifie toute la chaîne (31 vérifications)
python outils\build_rapport.py                   # régénère rapport.md / rapport.html / rapport.pdf
```

Pour régénérer les figures : `dot -Tsvg figures\X.dot -o figures\X.svg` (idem en `-Tpng`).
