# Script vidéo BiblioVille — une voix

## Slide 1

Bonjour. Je vais présenter notre projet d’ingénierie dirigée par les modèles, réalisé avec Asmaa Nouali. Nous avons choisi BiblioVille, une application de bibliothèque municipale.

## Slide 2

Notre objectif était de partir d’un modèle qui décrit les données personnelles et les droits des usagers, puis de produire un backlog de fonctionnalités. ATL produit d’abord un modèle de backlog. OCL le met ensuite en texte. Je vais suivre le droit de portabilité d’un abonné à travers ces étapes.

## Slide 3

Partons du niveau M1. Notre modèle contient deux catégories de personnes, les abonnés et les bibliothécaires. Une abonnée réelle qui demande son export relève de M0. En M2, le métamodèle Privacy définit les classes utilisées pour construire le modèle, par exemple DataSubject et PersonalData. En M3, Ecore fournit les concepts qui permettent de décrire ces classes, leurs attributs et leurs références. Le modèle BiblioVille est conforme à Privacy, qui est lui-même conforme à Ecore.

## Slide 4

Nous avons écrit trois contraintes en OCL. Celle qu’on voit ici dit que si une catégorie possède le droit de portabilité, elle doit avoir au moins une donnée portable. Pour les abonnés, le nom et le courriel satisfont cette règle. L’historique des emprunts est marqué comme non portable. Le bibliothécaire a une donnée portable et possède seulement le droit d’accès. Les deux autres contraintes vérifient que les noms des données et les types de droits sont uniques dans chaque catégorie.

## Slide 5

Côté cible, un backlog contient des epics. Un epic regroupe des stories et chaque story a au moins un critère d’acceptation. Nous avons construit un backlog de référence en appliquant nos règles aux quatre droits. Pour la portabilité, la story attendue s’adresse à l’abonné. Elle a une priorité basse et une estimation de cinq points, selon la table choisie pour le TP.

## Slide 6

ATL transforme ensuite le modèle de confidentialité en backlog. La règle qui correspond à l’application crée le backlog et l’epic. Chaque droit donne une story et un critère. La règle de portabilité filtre les données à l’aide de l’attribut portable. On obtient quatre stories, trois pour l’abonné et une pour le bibliothécaire. La comparaison avec le backlog manuel donne les mêmes valeurs dans le même ordre.

## Slide 7

La dernière transformation met le backlog en texte. Les opérations OCL lisent les champs et assemblent les lignes dans l’ordre du modèle. La grammaire EBNF décrit la forme que le texte doit respecter. Par exemple, une story contient un rôle, un souhait, un bénéfice et au moins un critère. L’analyseur accepte le texte généré et rejette une story dont on a retiré le seul critère.

## Slide 8

On retrouve ici la story de portabilité et son critère. Étant donné un abonné authentifié, quand il demande un export, alors le fichier doit contenir son nom et son courriel. Son historique des emprunts reste exclu. C’est le résultat qu’on peut suivre depuis le droit dans le modèle de départ jusqu’au texte final. Merci.
