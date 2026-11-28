-- Q5.a : modèle que produirait la règle illustrative Subject2Story sur
-- BiblioVille (une story par DataSubject, sans critère, sans priorité ni
-- estimation, hors de tout epic). Attendu : C1 et C2 violées.
!new UserStory('u_s1')
!u_s1.role := 'abonné'
!u_s1.want := 'consulter mes données personnelles'
!u_s1.soThat := 'je sais ce qui est traité'
!new UserStory('u_s2')
!u_s2.role := 'bibliothécaire'
!u_s2.want := 'consulter mes données personnelles'
!u_s2.soThat := 'je sais ce qui est traité'
check -d
