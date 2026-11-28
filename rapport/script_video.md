# Script de la vidéo (5 minutes) — Du RGPD aux user stories, BiblioVille

Format : capture d'écran commentée à deux voix (**A** et **B**), enregistrée en 6 segments de
moins d'une minute, puis montés. Supports à l'écran : figures du dossier `figures/`, terminal,
fichiers du projet. Débit visé : environ 140 mots par minute.

| Temps | Voix | À l'écran | Texte dit |
|---|---|---|---|
| 0:00–0:30 | A | Titre, puis `figures/chaine_idm.svg` | « Notre objectif : produire automatiquement, à partir du modèle de confidentialité de BiblioVille, la bibliothèque municipale, un backlog de user stories exprimant les droits RGPD des abonnés et des bibliothécaires. La chaîne : un métamodèle source, une transformation ATL vers un métamodèle de user stories, puis une transformation modèle-à-texte en OCL, contrôlée par une grammaire. » |
| 0:30–1:20 | A | `figures/q1_niveaux_privacy.svg`, zoom sur M3 (orange), puis sur M1 (d1, d4) | « Les quatre niveaux. En M3, nous avons complété l'extrait d'Ecore par EDataType, EEnum et EEnumLiteral, indispensables pour l'énumération RightKind, et par eOpposite pour la paire rights/subject. En M2, MM privacy en diagramme de classes et en instances d'Ecore. En M1, BiblioVille : attention, d1 et d4 sont deux objets distincts qui s'appellent tous deux "nom". En M0, la réalité : Léa exporte son nom et son courriel, mais pas son historique d'emprunts. » |
| 1:20–2:10 | B | `privacy/privacy.use` (invariants), puis terminal USE sur `t0` et `t1` | « En OCL, trois invariants sur DataSubject. Le premier est une implication : le bibliothécaire a une donnée portable sans avoir le droit Portability, ce qui est permis. L'unicité des noms est par catégorie : une version globale serait fausse sur BiblioVille, nous l'avons montré dans USE. Chaque contre-exemple viole exactement l'invariant visé. » |
| 2:10–2:50 | B | `figures/q3_mm_userstories.svg`, puis tables D2–D5 du rapport | « Notre métamodèle de user stories : Backlog, Epic, UserStory, AcceptanceCriterion et l'énumération Priority. Les règles "au moins un critère" et "epic non vide" sont des invariants OCL. La priorité et l'estimation ne se déduisent pas de la source : nous les avons fixées par type de droit, dans une table gelée avant d'écrire à la main le backlog oracle. » |
| 2:50–3:50 | A | `atl/privacy2backlog.atl` (règle Portability2Story), puis `run-atl.ps1` en direct, puis `backlog_atl.xmi` | « La transformation ATL : une règle par type de droit, avec des gardes exclusives, et une règle abstraite pour la partie commune. Pour la portabilité, le helper portableData ne garde que les données portable = true. Nous l'exécutons réellement avec ATL 4.9 hors Eclipse : nous obtenons 4 stories, une par droit, et le modèle est identique à notre backlog écrit à la main, attribut par attribut. » |
| 3:50–4:35 | B | `m2t/backlog.txt`, puis `python verif/verifier.py` (31/31) | « La M2T : des opérations OCL qui renvoient des String, avec un ordre déterministe et l'élision "qu'abonné" ou "que bibliothécaire". Le texte est analysé par notre grammaire EBNF, qui rejette par exemple une story sans critère. Un script rejoue toute la chaîne : 31 vérifications sur 31. » |
| 4:35–5:00 | A | `figures/q6b_niveaux_grammaires.svg` | « Pour finir, les niveaux tiennent aussi pour les grammaires : EBNF, notre grammaire, le texte. Mais dans les deux cas, M0 est flou : un backlog est un modèle prescriptif, son "monde réel" est le logiciel à venir, que les critères d'acceptation permettront de tester. Merci. » |

**Check-list avant enregistrement.** Agrandir la police du terminal ; ouvrir à l'avance les
fichiers et figures dans l'ordre ; lancer `run-atl.ps1` et `verifier.py` une première fois pour
« chauffer » la JVM ; minuter chaque segment (5:00 maximum au montage).
