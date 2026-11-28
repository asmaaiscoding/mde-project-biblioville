-- Q3.b / Q4.b : l'oracle respecte les 4 invariants (attendu : 0 failure)
open ../backlog_manuel.soil
check -v
?UserStory.allInstances()->size()
?AcceptanceCriterion.allInstances()->size()
