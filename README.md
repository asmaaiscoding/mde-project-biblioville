# NACEF-NOUALI-PROJET-IDM

**BiblioVille — HAI919I · Salah-Eddine Nacef et Asmaa Nouali**

- [Rapport PDF](rapport/rapport.pdf) et [source LaTeX](rapport/rapport.tex)

| Question | Fichiers à consulter |
| --- | --- |
| Q1 | [Schéma des niveaux](figures/q1_niveaux_privacy.png), [métamodèle Privacy](privacy/privacy.ecore), [modèle BiblioVille](privacy/biblioville.xmi) |
| Q2 | [Contraintes OCL](privacy/privacy.use), [modèle USE](privacy/biblioville.soil), [tests](privacy/tests/) |
| Q3 | [Schéma du métamodèle cible](figures/q3_mm_userstories.png), [Ecore](userstories/userstories.ecore), [contraintes USE](userstories/userstories.use) et [tests](userstories/tests/) |
| Q4 | [Schéma des niveaux](figures/q4a_niveaux_userstories.png), backlog manuel en [SOIL](userstories/backlog_manuel.soil) et [XMI](userstories/backlog_manuel.xmi) |
| Q5 | [Transformation ATL](atl/privacy2backlog.atl), résultats [XMI](atl/backlog_atl.xmi) et [SOIL](atl/backlog_atl.soil) |
| Q6 | [Grammaire EBNF](m2t/backlog.ebnf), [schéma des niveaux](figures/q6b_niveaux_grammaires.png), [opérations OCL](userstories/userstories.use), [texte généré](m2t/backlog.txt) |

Le [journal de vérification](verif/resultats_verification.txt) contient les résultats de l’exécution initiale. Le rapport détaille les contrôles rejoués pendant la finalisation. Pour reproduire la chaîne avec Java, Maven, Python, USE et un accès réseau aux dépendances ATL, lancer `powershell -File outils\atl-runner\run-atl.ps1`. Puis installer `pyecore` et `lark`, définir `USE_HOME` sur le dossier de USE contenant `bin/use.bat` et lancer `python verif\verifier.py`. USE 7.5.0 nécessite Java 21 ou ultérieur.

## Présentation et fiches individuelles

- [Vidéo de présentation](video-projet-idm.mp4)
- [Diapositives](rapport/presentation_video_BiblioVille.pdf) et [script à une voix](rapport/script_video_par_slide.md)
- [Quatre rectos individuels de S2 et S3](fiches/)
