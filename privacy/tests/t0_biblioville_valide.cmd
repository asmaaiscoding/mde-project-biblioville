-- Q2 - tests des invariants sur BiblioVille (attendu : 3 invariants OK)
open ../biblioville.soil
check -v
-- Piège de portée : une version "globale" de Q2.2 serait FAUSSE sur
-- BiblioVille, car d1 et d4 (deux catégories différentes) s'appellent "nom".
?PersonalData.allInstances()->isUnique(d | d.name)
-- Le bibliothécaire a une donnée portable sans droit Portability : Q2.1 est
-- une implication, pas une équivalence (attendu : true).
?s2.data->exists(d | d.portable) and not s2.rights->exists(r | r.kind = RightKind::Portability)
