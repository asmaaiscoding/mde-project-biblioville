-- Q3.b : un contre-exemple par invariant
-- C1 : story sans critère ; C2 : estimation nulle ; C3 : epic vide ;
-- C4 : deux stories avec le même identifiant.
!new Backlog('b')
!b.name := 'test'
!new Epic('vide')
!vide.title := 'epic vide'
!insert (b, vide) into BacklogEpics
!new Epic('e')
!e.title := 'epic'
!insert (b, e) into BacklogEpics
!new UserStory('sansCritere')
!sansCritere.id := 'US-01'
!sansCritere.role := 'abonné'
!sansCritere.want := 'w'
!sansCritere.soThat := 's'
!sansCritere.priority := Priority::High
!sansCritere.estimate := 0
!insert (e, sansCritere) into EpicStories
!new UserStory('doublon')
!doublon.id := 'US-01'
!doublon.role := 'abonné'
!doublon.want := 'w'
!doublon.soThat := 's'
!doublon.priority := Priority::Low
!doublon.estimate := 1
!new AcceptanceCriterion('c')
!c.givenClause := 'g'
!c.whenClause := 'w'
!c.thenClause := 't'
!insert (doublon, c) into StoryCriteria
!insert (e, doublon) into EpicStories
check -d
