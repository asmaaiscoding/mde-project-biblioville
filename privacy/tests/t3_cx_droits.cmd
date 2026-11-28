-- Contre-exemple Q2.3 : l'abonné reçoit un second droit Access.
open ../biblioville.soil
!new Right('r6')
!r6.kind := RightKind::Access
!insert (s1, r6) into SubjectRights
check
