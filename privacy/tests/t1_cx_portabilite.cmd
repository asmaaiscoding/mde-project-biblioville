-- Contre-exemple Q2.1 : le bibliothécaire reçoit le droit Portability.
-- Étape 1 : d4 ("nom") est portable -> Q2.1 reste satisfaite (implication).
open ../biblioville.soil
!new Right('r5')
!r5.kind := RightKind::Portability
!insert (s2, r5) into SubjectRights
check
-- Étape 2 : plus aucune donnée portable pour s2 -> Q2.1 violée (seule).
!d4.portable := false
check
