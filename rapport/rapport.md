# Du RGPD aux user stories : métamodèles, OCL et transformations

**HAI919I — Ingénierie Dirigée par les Modèles — Master Informatique, spécialité Génie Logiciel**

**Application n°1 : BiblioVille (bibliothèque municipale)**

**Binôme : Nacef Salah-Eddine — Nouali Asmaa**

---

## Sommaire

1. [Introduction et vue d'ensemble de la chaîne](#1-introduction-et-vue-densemble-de-la-chaine)
2. [Ambiguïtés du sujet et décisions de conception](#2-ambiguites-du-sujet-et-decisions-de-conception)
3. [Question 1 — Les quatre niveaux pour MM privacy et BiblioVille](#3-question-1-les-quatre-niveaux-pour-mm-privacy-et-biblioville)
4. [Question 2 — Contraintes OCL sur MM privacy](#4-question-2-contraintes-ocl-sur-mm-privacy)
5. [Question 3 — Le métamodèle des user stories](#5-question-3-le-metamodele-des-user-stories)
6. [Question 4 — Les quatre niveaux pour les user stories](#6-question-4-les-quatre-niveaux-pour-les-user-stories)
7. [Question 5 — Transformation modèle-à-modèle en ATL](#7-question-5-transformation-modele-a-modele-en-atl)
8. [Question 6 — Grammaire du backlog et transformation M2T](#8-question-6-grammaire-du-backlog-et-transformation-m2t)
9. [Vérification de cohérence finale](#9-verification-de-coherence-finale)
10. [Limites et perspectives](#10-limites-et-perspectives)
11. [Annexe A — Artefacts et reproduction](#11-annexe-a-artefacts-et-reproduction)
12. [Annexe B — Proposé par l'IA / corrigé par nous](#12-annexe-b-propose-par-lia-corrige-par-nous)

---

## 1. Introduction et vue d'ensemble de la chaîne

Le fil rouge du projet est de produire automatiquement, à partir du modèle décrivant comment
l'application **BiblioVille** gère les données personnelles, un **backlog de user stories**
exprimant les droits RGPD des personnes concernées. La chaîne réalisée est la suivante :

![Chaîne IDM réalisée](../figures/chaine_idm.svg)

| Étape | Niveau | Artefact | Question |
|---|---|---|---|
| Métamodèle source + contraintes | M2 | `privacy/privacy.ecore`, `privacy/privacy.use` | Q1, Q2 |
| Modèle source BiblioVille | M1 | `privacy/biblioville.xmi`, `privacy/biblioville.soil` | Q1 |
| Métamodèle cible + contraintes | M2 | `userstories/userstories.ecore`, `userstories/userstories.use` | Q3 |
| Backlog écrit à la main (oracle) | M1 | `userstories/backlog_manuel.soil` (+ `.xmi`) | Q4.b |
| Transformation M2M | — | `atl/privacy2backlog.atl` | Q5.b |
| Backlog produit par ATL | M1 | `atl/backlog_atl.xmi` (+ `.soil`) | Q5.c |
| Grammaire du texte | « M2 » | `m2t/backlog.ebnf` (+ `m2t/backlog.lark`) | Q6.a |
| Transformation M2T (OCL → String) | — | opérations `toText()` de `userstories/userstories.use` | Q6.c |
| Texte du backlog | « M1 » | `m2t/backlog.txt` | Q6.d |

**Outillage effectivement utilisé.** Ecore/XMI (EMF) pour les métamodèles et modèles ;
**USE 7.5.0** pour toutes les contraintes OCL et pour la M2T ; **ATL 4.9 (compilateur ATL2006,
machine virtuelle EMFVM)** exécuté hors Eclipse pour la M2M (exécution facultative selon le sujet,
mais réalisée) ; Graphviz pour les figures ; Python (pyecore, Lark) pour la comparaison automatique
des modèles et l'analyse syntaxique du texte. Un script unique, `verif/verifier.py`, rejoue toute la
chaîne et vérifie **31 propriétés** (section 9).

**Enchaînement des questions.** Q1–Q2 fixent le côté source ; Q3 fixe le côté cible ; les tables de
décision (section 2) sont **gelées avant** d'écrire le backlog manuel (Q4.b) et l'ATL (Q5.b), qui en
dérivent tous deux indépendamment ; Q5.c compare la sortie ATL à l'oracle ; Q6.a et Q6.c se
valident mutuellement en Q6.d ; Q4.c et Q6.b se répondent.

---

## 2. Ambiguïtés du sujet et décisions de conception

### 2.1 Ambiguïtés relevées et levée

| # | Ambiguïté | Décision |
|---|---|---|
| A1 | Q1 (M0) parle du « centre sportif ». | Le M0 décrit la bibliothèque municipale BiblioVille (notre application remplace FitClub). |
| A2 | Le sujet ne dit pas qui **contient** les `PersonalData` ; le partage d'un même type de donnée entre catégories est autorisé. | `subjects` et `rights` sont des compositions ; `data` est une **référence non-containment** (sinon le partage serait impossible). Les `PersonalData` sont donc des racines du fichier XMI. Le métamodèle commun n'est pas modifié. |
| A3 | `subject` est « inverse de `rights` ». | Paire `eOpposite` en Ecore ; `rights` est en containment, `subject` est la référence vers le conteneur. |
| A4 | « un backlog contenant **un** epic » : exactement un, ou au moins un ? | La transformation produit exactement **un** epic ; le métamodèle et la grammaire en autorisent plusieurs. |
| A5 | « un critère par story » (Q5.b) mais « un ou plusieurs » (Q6.a). | Le langage (MM, BNF) autorise 1..* ; l'instance produite en contient exactement 1 par story. |
| A6 | Les exemples de contraintes de Q3.b doublonnent des multiplicités possibles. | Multiplicités `0..*` dans le MM, règles portées par OCL (pas de redondance). |
| A7 | Q4.a : « un extrait » du backlog. | Extrait `Backlog → Epic → US-03 → critère` (story la plus riche : portabilité). |
| A8 | Q5.c : « appliquez » alors que l'exécution est facultative. | Exécution réelle (ATL 4.9 hors Eclipse) **et** trace d'exécution détaillée. |
| A9 | Q2.1 : « au moins une donnée portable » — parmi lesquelles ? | Parmi les données **de cette catégorie** (`self.data`). |
| A10 | M2 : deux vues ; M1 : une seule vue. | Respecté en Q1. En Q4.a, M1 reçoit en plus la « carte » textuelle de la story, car les user stories ont une syntaxe concrète usuelle. |

### 2.2 Décisions gelées (source unique pour Q4.b et Q5.b)

Ces tables ont été figées **avant** l'écriture du backlog manuel et de l'ATL. Le backlog manuel
(Q4.b) et les helpers ATL (Q5.b) en sont deux applications indépendantes.

**D1 — Métamodèle cible.** `Backlog`, `Epic`, `UserStory`, `AcceptanceCriterion` + énumération
`Priority` (section 5).

**D2/D3 — Priorité et estimation (informations non déductibles de la source).**

| `RightKind` | Priorité | Estimation (points) | Justification |
|---|---|---|---|
| `Access` | `High` | 2 | droit « d'entrée », préalable à l'exercice des autres ; lecture seule |
| `Rectification` | `Medium` | 3 | modification de données, contrôles de validité |
| `Portability` | `Low` | 5 | export structuré + filtrage des données portables ; plus coûteux, moins fréquent |

**D4 — « je veux » / « afin de ».** (Le texte de « afin de » est un infinitif : « afin de *que* … »
serait agrammatical.)

| `RightKind` | `want` | `soThat` |
|---|---|---|
| `Access` | consulter mes données personnelles | savoir ce qui est traité sur moi |
| `Rectification` | rectifier mes données personnelles inexactes | garantir l’exactitude des informations me concernant |
| `Portability` | récupérer mes données portables dans un format structuré | pouvoir les réutiliser ou les transmettre à un autre service |

**D5 — Critères Given / When / Then.** `‹rôle›` = `subject.role` ; `‹données›` = noms des
données de la catégorie, dans l'ordre de `data`, séparés par « , ».

| `RightKind` | `givenClause` | `whenClause` | `thenClause` |
|---|---|---|---|
| `Access` | un ‹rôle› authentifié | il demande l’accès à ses données personnelles | toutes ses données personnelles lui sont présentées : ‹toutes les données› |
| `Rectification` | un ‹rôle› authentifié | il soumet la correction d’une de ses données personnelles | la donnée corrigée est enregistrée et sa nouvelle valeur lui est présentée |
| `Portability` | un ‹rôle› authentifié | il demande l’export de ses données personnelles | seules ses données portables lui sont fournies, dans un format structuré et lisible par machine : ‹données `portable = true`› [ (données non exportées : ‹données `portable = false`›) ] |

La mention entre crochets n'apparaît que s'il existe au moins une donnée non portable.

**D6 — Identifiants et ordre déterministe.** Les droits sont parcourus dans l'ordre
`app.subjects`, puis `subject.rights` (références ordonnées). Le rang *n* d'un droit dans ce parcours
donne l'identifiant `US-nn` (deux chiffres au moins) ; ce même ordre fixe `Epic.stories` et l'ordre du
texte.

**D7 — Format du texte.** Format orienté lignes : chaque élément commence par un mot-clé indenté,
et le texte libre s'arrête à la fin de ligne (les listes « nom, courriel » contiennent des virgules :
la virgule ne peut pas servir de délimiteur).

**D8 — Typographie.** Apostrophe typographique ’ dans tous les textes générés, fichiers en UTF-8
sans BOM.

---

## 3. Question 1 — Les quatre niveaux pour MM privacy et BiblioVille

![Les quatre niveaux pour MM privacy et BiblioVille](../figures/q1_niveaux_privacy.svg)

**M3 — Ecore.** L'extrait du document de référence (`EClass`, `EAttribute`, `EReference`,
`eAttributes`, `eReferences`, `eReferenceType`) ne suffit pas à décrire MM privacy. Nous l'avons
complété (en orange sur la figure) par :

- `EDataType` et la référence `eAttributeType` (type d'un attribut : `EString`, `EBoolean`…) ;
- **`EEnum`** (sous-classe de `EDataType`) et **`EEnumLiteral`** (composition `eLiterals`),
  nécessaires pour `RightKind` ;
- `eOpposite` (paire `rights` / `subject`) et les attributs `containment`, `lowerBound`,
  `upperBound` d'`EReference` (compositions et multiplicités).

Ecore est réflexif : chacune de ces métaclasses est elle-même une instance d'`EClass`.

**M2 — MM privacy, deux vues.** À droite, le diagramme de classes (4 classes, 1 énumération). À
gauche, le même métamodèle en diagramme d'instances d'Ecore : `Application : EClass`,
`subjects : EReference` (`containment = true`, `1..*`), `RightKind : EEnum` avec ses trois
`EEnumLiteral`, `kind : EAttribute` dont l'`eAttributeType` est `RightKind`, etc. Le fichier
`privacy/privacy.ecore` est exactement ce modèle sérialisé :

*Fichier `privacy/privacy.ecore`*

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!-- MM privacy (M2), conforme à Ecore (M3). Commun à tous les groupes.
     DataSubject.data est non-containment : un même type de donnée peut être
     partagé entre catégories ; rights/subject forment une paire eOpposite. -->
<ecore:EPackage xmi:version="2.0" xmlns:xmi="http://www.omg.org/XMI"
    xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
    xmlns:ecore="http://www.eclipse.org/emf/2002/Ecore"
    name="privacy" nsURI="http://hai919i/privacy" nsPrefix="privacy">
  <eClassifiers xsi:type="ecore:EClass" name="Application">
    <eStructuralFeatures xsi:type="ecore:EAttribute" name="name"
        eType="ecore:EDataType http://www.eclipse.org/emf/2002/Ecore#//EString"/>
    <eStructuralFeatures xsi:type="ecore:EReference" name="subjects" lowerBound="1"
        upperBound="-1" eType="#//DataSubject" containment="true"/>
  </eClassifiers>
  <eClassifiers xsi:type="ecore:EClass" name="DataSubject">
    <eStructuralFeatures xsi:type="ecore:EAttribute" name="role"
        eType="ecore:EDataType http://www.eclipse.org/emf/2002/Ecore#//EString"/>
    <eStructuralFeatures xsi:type="ecore:EReference" name="data" lowerBound="1"
        upperBound="-1" eType="#//PersonalData"/>
    <eStructuralFeatures xsi:type="ecore:EReference" name="rights" upperBound="-1"
        eType="#//Right" containment="true" eOpposite="#//Right/subject"/>
  </eClassifiers>
  <eClassifiers xsi:type="ecore:EClass" name="PersonalData">
    <eStructuralFeatures xsi:type="ecore:EAttribute" name="name"
        eType="ecore:EDataType http://www.eclipse.org/emf/2002/Ecore#//EString"/>
    <eStructuralFeatures xsi:type="ecore:EAttribute" name="portable"
        eType="ecore:EDataType http://www.eclipse.org/emf/2002/Ecore#//EBoolean"/>
  </eClassifiers>
  <eClassifiers xsi:type="ecore:EClass" name="Right">
    <eStructuralFeatures xsi:type="ecore:EAttribute" name="kind" eType="#//RightKind"/>
    <eStructuralFeatures xsi:type="ecore:EReference" name="subject" lowerBound="1"
        eType="#//DataSubject" eOpposite="#//DataSubject/rights"/>
  </eClassifiers>
  <eClassifiers xsi:type="ecore:EEnum" name="RightKind">
    <eLiterals name="Access"/>
    <eLiterals name="Rectification" value="1"/>
    <eLiterals name="Portability" value="2"/>
  </eClassifiers>
</ecore:EPackage>
```

**M1 — BiblioVille, diagramme d'instances uniquement.** Le domaine de la confidentialité n'a pas de
syntaxe concrète normalisée ; une seule vue suffit (pas de notation inventée). Deux points
méritent l'attention :

- **`d1` et `d4` sont deux objets distincts** qui portent le même nom « nom » (contrairement à
  FitClub où `d_prenom` est partagé). Ils ne sont pas fusionnés sur la figure.
- `PersonalData` décrit des **types** de données et `DataSubject` des **catégories** de personnes,
  pas des individus ni des valeurs.

*Fichier `privacy/biblioville.xmi`*

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!-- M1 : BiblioVille, conforme à privacy.ecore.
     data étant non-containment, les PersonalData sont des racines du fichier
     (d1..d5 = racines /1 à /5). d1 et d4 sont deux objets distincts. -->
<xmi:XMI xmi:version="2.0" xmlns:xmi="http://www.omg.org/XMI"
    xmlns:privacy="http://hai919i/privacy">
  <privacy:Application name="BiblioVille">
    <subjects role="abonné" data="/1 /2 /3">
      <rights kind="Access"/>
      <rights kind="Rectification"/>
      <rights kind="Portability"/>
    </subjects>
    <subjects role="bibliothécaire" data="/4 /5">
      <rights kind="Access"/>
    </subjects>
  </privacy:Application>
  <privacy:PersonalData name="nom" portable="true"/>
  <privacy:PersonalData name="courriel" portable="true"/>
  <privacy:PersonalData name="historique des emprunts" portable="false"/>
  <privacy:PersonalData name="nom" portable="true"/>
  <privacy:PersonalData name="identifiant professionnel" portable="false"/>
</xmi:XMI>
```

**M0 — le monde réel.** Léa Martin (une abonnée) obtient l'export de son nom et de son courriel,
sans son historique d'emprunts ; elle corrige son courriel ; Paul Durand (un bibliothécaire)
consulte ses données. **La flèche « représente » n'est pas une instanciation** : `s1` représente
l'*ensemble* des abonnés, `d2` le *type* « courriel » et non la valeur `lea.martin@exemple.fr`. Le
modèle M1 abstrait donc deux fois la réalité (classification des personnes et des données).

---

## 4. Question 2 — Contraintes OCL sur MM privacy

Les trois contraintes ont pour contexte `DataSubject` (catégorie de personnes) :

*Fichier `privacy/privacy.use`*

```ocl
constraints

-- Q2.1 Si une catégorie de personne possède un droit de portabilité,
--      alors elle a au moins une donnée portable.
context DataSubject
  inv PortabiliteImpliqueDonneePortable:
    self.rights->exists(r | r.kind = RightKind::Portability)
      implies self.data->exists(d | d.portable)

-- Q2.2 Les données personnelles d'une catégorie de personne ont toutes
--      des noms distincts (portée : la catégorie, pas l'application).
context DataSubject
  inv NomsDeDonneesDistincts:
    self.data->isUnique(d | d.name)

-- Q2.3 Une catégorie de personne ne possède pas deux droits de même type.
context DataSubject
  inv DroitsDeTypesDistincts:
    self.rights->isUnique(r | r.kind)
```

**Points d'attention.**

- **Q2.1 est une implication, pas une équivalence** : dans BiblioVille, le bibliothécaire a une
  donnée portable (« nom ») sans posséder le droit Portability, ce qui est parfaitement licite.
- **Portée de Q2.2** : l'unicité est *par catégorie*. Une version globale
  `PersonalData.allInstances()->isUnique(d | d.name)` serait **fausse** sur BiblioVille (deux objets
  « nom » dans deux catégories) — nous l'avons vérifié.
- `RightKind::Portability` (un **type de droit**) n'est pas `PersonalData.portable` (une **propriété
  de donnée**) : Q2.1 relie précisément les deux.
- Traduction en USE : les extrémités d'association `app` et `owners` sont techniques (USE impose
  des associations navigables dans les deux sens) ; `ordered` reproduit l'ordre des références
  Ecore.

**Validation dans USE.** BiblioVille (`privacy/biblioville.soil`) satisfait les trois invariants ;
chaque contre-exemple viole **exactement** l'invariant visé :

| Test (`privacy/tests/`) | Modification de BiblioVille | Résultat attendu et obtenu |
|---|---|---|
| `t0_biblioville_valide.cmd` | aucune | 3 invariants OK ; variante globale de Q2.2 = `false` |
| `t1_cx_portabilite.cmd` (étape 1) | Portability ajouté à `s2` | 3 OK (d4 « nom » est portable : l'implication reste vraie) |
| `t1_cx_portabilite.cmd` (étape 2) | + `d4.portable := false` | seule `PortabiliteImpliqueDonneePortable` échoue |
| `t2_cx_noms.cmd` | `d2.name := 'nom'` | seule `NomsDeDonneesDistincts` échoue |
| `t3_cx_droits.cmd` | second droit Access pour `s1` | seule `DroitsDeTypesDistincts` échoue |

Extrait de la sortie USE sur BiblioVille :

```text
checking invariant (1) `DataSubject::DroitsDeTypesDistincts': OK.
checking invariant (2) `DataSubject::NomsDeDonneesDistincts': OK.
checking invariant (3) `DataSubject::PortabiliteImpliqueDonneePortable': OK.
checked 3 invariants in 0.039s, 0 failures.
```

---

## 5. Question 3 — Le métamodèle des user stories

### 5.1 Q3.a — Concepts et relations

![MM user stories](../figures/q3_mm_userstories.svg)

| Facette | Concept | Attributs | Rôle |
|---|---|---|---|
| Organisation | `Backlog` | `name : String` | racine ; regroupe des epics |
| Organisation | `Epic` | `title : String` | regroupe des stories d'un même thème |
| Expression | `UserStory` | `id : String` | identifiant stable `US-nn` (traçabilité, ordre du texte) |
| | | `role : String` | « En tant que … » |
| | | `want : String` | « je veux … » |
| | | `soThat : String` | « afin de … » |
| | | `priority : Priority` | priorité (non déductible de la source : table D2) |
| | | `estimate : Integer` | estimation en points (table D3) |
| Expression | `Priority` (énumération) | `High`, `Medium`, `Low` | — |
| Validation | `AcceptanceCriterion` | `givenClause`, `whenClause`, `thenClause : String` | critère Given / When / Then |

| Relation | Nature | Multiplicité | Commentaire |
|---|---|---|---|
| `Backlog.epics` | composition, ordonnée | `0..*` | un epic appartient à au plus un backlog |
| `Epic.stories` | composition, ordonnée | `0..*` | « epic non vide » porté par l'OCL (C3) |
| `UserStory.criteria` | composition, ordonnée | `0..*` | « au moins un critère » porté par l'OCL (C1) |
| `UserStory.priority` | attribut typé par l'énumération | `1` | — |

**Choix justifiés.**

- **Compositions** : la suppression d'un backlog supprime ses epics, stories et critères (cycle de
  vie partagé), ce qui correspond à l'arbre du texte de Q6.
- **Multiplicités `0..*` + OCL** (A6) : on évite de dire deux fois la même chose ; les invariants
  sont des contraintes nommées, testables et signalées individuellement par USE.
- **`role` est une chaîne**, sans référence vers `DataSubject` : MM user stories reste indépendant de
  MM privacy (réutilisable pour d'autres backlogs).
- **Noms `givenClause`/`whenClause`/`thenClause`** : `then` est un mot-clé d'OCL (`if … then …`) et
  d'ATL.
- **Références ordonnées** (défaut Ecore, `ordered` en USE) : nécessaires à une sortie textuelle
  déterministe.
- **`priority` est `unsettable`** dans l'Ecore : `High` est le premier littéral, donc la valeur par
  défaut qu'EMF ne sérialise pas ; avec `unsettable`, une priorité affectée est toujours écrite et
  « non renseignée » se distingue de `High`.

*Fichier `userstories/userstories.ecore`*

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!-- MM user stories (M2), conforme à Ecore (M3).
     Facettes : organisation (Backlog, Epic), expression (UserStory, Priority),
     validation (AcceptanceCriterion). Références ordonnées (défaut Ecore).
     priority est "unsettable" : une priorité non renseignée se distingue de
     High (premier littéral, donc valeur par défaut non sérialisée sinon). -->
<ecore:EPackage xmi:version="2.0" xmlns:xmi="http://www.omg.org/XMI"
    xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
    xmlns:ecore="http://www.eclipse.org/emf/2002/Ecore"
    name="userstories" nsURI="http://hai919i/userstories" nsPrefix="us">
  <eClassifiers xsi:type="ecore:EClass" name="Backlog">
    <eStructuralFeatures xsi:type="ecore:EAttribute" name="name"
        eType="ecore:EDataType http://www.eclipse.org/emf/2002/Ecore#//EString"/>
    <eStructuralFeatures xsi:type="ecore:EReference" name="epics" upperBound="-1"
        eType="#//Epic" containment="true"/>
  </eClassifiers>
  <eClassifiers xsi:type="ecore:EClass" name="Epic">
    <eStructuralFeatures xsi:type="ecore:EAttribute" name="title"
        eType="ecore:EDataType http://www.eclipse.org/emf/2002/Ecore#//EString"/>
    <eStructuralFeatures xsi:type="ecore:EReference" name="stories" upperBound="-1"
        eType="#//UserStory" containment="true"/>
  </eClassifiers>
  <eClassifiers xsi:type="ecore:EClass" name="UserStory">
    <eStructuralFeatures xsi:type="ecore:EAttribute" name="id"
        eType="ecore:EDataType http://www.eclipse.org/emf/2002/Ecore#//EString"/>
    <eStructuralFeatures xsi:type="ecore:EAttribute" name="role"
        eType="ecore:EDataType http://www.eclipse.org/emf/2002/Ecore#//EString"/>
    <eStructuralFeatures xsi:type="ecore:EAttribute" name="want"
        eType="ecore:EDataType http://www.eclipse.org/emf/2002/Ecore#//EString"/>
    <eStructuralFeatures xsi:type="ecore:EAttribute" name="soThat"
        eType="ecore:EDataType http://www.eclipse.org/emf/2002/Ecore#//EString"/>
    <eStructuralFeatures xsi:type="ecore:EAttribute" name="priority" eType="#//Priority"
        unsettable="true"/>
    <eStructuralFeatures xsi:type="ecore:EAttribute" name="estimate"
        eType="ecore:EDataType http://www.eclipse.org/emf/2002/Ecore#//EInt"/>
    <eStructuralFeatures xsi:type="ecore:EReference" name="criteria" upperBound="-1"
        eType="#//AcceptanceCriterion" containment="true"/>
  </eClassifiers>
  <eClassifiers xsi:type="ecore:EClass" name="AcceptanceCriterion">
    <eStructuralFeatures xsi:type="ecore:EAttribute" name="givenClause"
        eType="ecore:EDataType http://www.eclipse.org/emf/2002/Ecore#//EString"/>
    <eStructuralFeatures xsi:type="ecore:EAttribute" name="whenClause"
        eType="ecore:EDataType http://www.eclipse.org/emf/2002/Ecore#//EString"/>
    <eStructuralFeatures xsi:type="ecore:EAttribute" name="thenClause"
        eType="ecore:EDataType http://www.eclipse.org/emf/2002/Ecore#//EString"/>
  </eClassifiers>
  <eClassifiers xsi:type="ecore:EEnum" name="Priority">
    <eLiterals name="High"/>
    <eLiterals name="Medium" value="1"/>
    <eLiterals name="Low" value="2"/>
  </eClassifiers>
</ecore:EPackage>
```

### 5.2 Q3.b — Contraintes de bonne formation

*Fichier `userstories/userstories.use`*

```ocl
constraints

-- C1 : toute story a au moins un critère d'acceptation
context UserStory
  inv AuMoinsUnCritere:
    self.criteria->notEmpty()

-- C2 : toute story possède une estimation strictement positive
context UserStory
  inv EstimationStrictementPositive:
    self.estimate.isDefined() and self.estimate > 0

-- C3 : un epic n'est pas vide
context Epic
  inv EpicNonVide:
    self.stories->notEmpty()

-- C4 : dans un backlog, les identifiants de stories sont uniques
--      (garantit un ordre total pour la production du texte, Q6.c)
context Backlog
  inv IdentifiantsUniques:
    self.epics.stories->isUnique(s | s.id)
```

C2 teste aussi `isDefined()` : une estimation absente (cas de la règle illustrative de Q5.a) doit
violer l'invariant. C4 garantit un ordre total des stories pour la M2T.

**Validation dans USE** (`userstories/tests/`) :

| Test | Contenu | Résultat |
|---|---|---|
| `t0_oracle_valide.cmd` | backlog manuel (Q4.b) | 4 invariants OK, 4 stories, 4 critères |
| `t1_contre_exemples.cmd` | epic vide, story sans critère et d'estimation 0, identifiant dupliqué | les 4 invariants échouent, chacun sur l'objet fautif |
| `t2_sortie_subject2story.cmd` | sortie de la règle illustrative de Q5.a | C1 et C2 échouent |

---

## 6. Question 4 — Les quatre niveaux pour les user stories

### 6.1 Q4.a — Niveaux M3 à M1

![Niveaux M3–M1 pour les user stories](../figures/q4a_niveaux_userstories.svg)

M3 est le **même** extrait complété d'Ecore qu'en Q1 (`EEnum`/`EEnumLiteral` servent ici pour
`Priority`, `EDataType` pour `EString`/`EInt`). M2 présente MM user stories en diagramme de classes et
en diagramme d'instances d'Ecore. M1 montre l'extrait `b → e → us3 → c3`, qui est **littéralement**
une partie du backlog complet de Q4.b, accompagné de sa syntaxe concrète usuelle (la « carte » de
story, produite par la M2T de Q6).

### 6.2 Q4.b — Backlog complet écrit à la main (oracle)

Obtenu en appliquant **mécaniquement** les tables D2 à D6 aux droits r1–r4, dans l'ordre D6, sans
regarder la transformation :

| Objet | Classe | Valeurs et liens |
|---|---|---|
| `b` | Backlog | name = "Backlog RGPD – BiblioVille" ; epics = {e} |
| `e` | Epic | title = "Droits des personnes concernées – BiblioVille" ; stories = {us1, us2, us3, us4} |
| `us1` | UserStory | id = "US-01" ; role = "abonné" ; want = "consulter mes données personnelles" ; soThat = "savoir ce qui est traité sur moi" ; priority = High ; estimate = 2 ; criteria = {c1} |
| `c1` | AcceptanceCriterion | givenClause = "un abonné authentifié" ; whenClause = "il demande l’accès à ses données personnelles" ; thenClause = "toutes ses données personnelles lui sont présentées : nom, courriel, historique des emprunts" |
| `us2` | UserStory | id = "US-02" ; role = "abonné" ; want = "rectifier mes données personnelles inexactes" ; soThat = "garantir l’exactitude des informations me concernant" ; priority = Medium ; estimate = 3 ; criteria = {c2} |
| `c2` | AcceptanceCriterion | givenClause = "un abonné authentifié" ; whenClause = "il soumet la correction d’une de ses données personnelles" ; thenClause = "la donnée corrigée est enregistrée et sa nouvelle valeur lui est présentée" |
| `us3` | UserStory | id = "US-03" ; role = "abonné" ; want = "récupérer mes données portables dans un format structuré" ; soThat = "pouvoir les réutiliser ou les transmettre à un autre service" ; priority = Low ; estimate = 5 ; criteria = {c3} |
| `c3` | AcceptanceCriterion | givenClause = "un abonné authentifié" ; whenClause = "il demande l’export de ses données personnelles" ; thenClause = "seules ses données portables lui sont fournies, dans un format structuré et lisible par machine : nom, courriel (données non exportées : historique des emprunts)" |
| `us4` | UserStory | id = "US-04" ; role = "bibliothécaire" ; want = "consulter mes données personnelles" ; soThat = "savoir ce qui est traité sur moi" ; priority = High ; estimate = 2 ; criteria = {c4} |
| `c4` | AcceptanceCriterion | givenClause = "un bibliothécaire authentifié" ; whenClause = "il demande l’accès à ses données personnelles" ; thenClause = "toutes ses données personnelles lui sont présentées : nom, identifiant professionnel" |

Soit 4 stories (une par `Right`) et 4 critères. US-03 cite **uniquement** nom et courriel
(`portable = true`) et mentionne l'exclusion de l'historique des emprunts. Ce backlog est écrit en
SOIL (`userstories/backlog_manuel.soil`) et respecte les 4 invariants de Q3.b dans USE ; sa forme EMF
`backlog_manuel.xmi` en est dérivée.

### 6.3 Q4.c — Qu'est-ce que M0 pour des user stories ?

Pour le modèle de confidentialité, M0 existe avant le modèle : la bibliothèque traite déjà les
données de Léa, et le modèle M1 la **décrit** (modèle *de* la réalité). Un backlog, lui, est un
modèle **prescriptif** (modèle *pour* une réalité) : il décrit un logiciel qui n'existe pas encore.
Plusieurs candidats au rôle de M0 se présentent :

1. **Les besoins réels des parties prenantes**, c'est-à-dire ce que Léa ou Paul attendent, plus
   l'obligation légale qui en découle. Mais c'est une réalité intentionnelle, en partie implicite
   et non observable directement.
2. **Le comportement futur du système** : le jour où Léa clique sur « exporter » et reçoit un fichier
   avec son nom et son courriel. C'est le candidat le plus « réel », et c'est exactement ce que
   vérifient les critères d'acceptation : un *Given/When/Then* est un scénario de test exécuté sur
   ce M0. La flèche « représente » devient alors une relation de **satisfaction** vérifiée *a
   posteriori* (le système réalise-t-il la story ?), et non une description *a priori*.
3. **Le travail de l'équipe** (cartes, conversations, sprint). Les « 3C » de Jeffries (*Card,
   Conversation, Confirmation*) rappellent que la story n'est qu'un aide-mémoire d'une conversation
   réelle.

Dans notre chaîne, le backlog est de plus **dérivé** d'un autre modèle M1 : son rapport au réel
passe par le modèle de confidentialité (BiblioVille), lui-même représentant la bibliothèque. La
relation « représente » est donc indirecte.

**Conclusion.** Les niveaux M1–M3 tiennent parfaitement (le backlog est conforme à MM user stories,
lui-même conforme à Ecore). L'analogie se fragilise au niveau M0 : il est multiple, futur et
intentionnel, et la flèche « représente » change de sens (prescription vérifiée par test plutôt que
description). Nous retrouvons la même difficulté en Q6.b pour le texte du backlog.

---

## 7. Question 5 — Transformation modèle-à-modèle en ATL

### 7.1 Q5.a — La notion de règle

```atl
rule Subject2Story {
  from s : Privacy!DataSubject
  to   u : US!UserStory (
         role   <- s.role,
         want   <- 'consulter mes données personnelles',
         soThat <- 'je sais ce qui est traité'
       )
}
```

Une **règle *matched*** ATL associe un motif source à un motif cible :

- **Motif source** (`from`) : `s : Privacy!DataSubject`, une variable typée par une classe du
  métamodèle source, ici **sans garde** (toutes les instances de `DataSubject` correspondent).
- **Motif cible** (`to`) : `u : US!UserStory`, un élément à créer, typé par une classe du métamodèle
  cible.
- **Bindings** (`propriété <- expression OCL`) : `role <- s.role` est une **navigation** dans le
  modèle source ; `want` et `soThat` reçoivent des **constantes**.

**Ce que la règle produit.** Le moteur exécute la règle **une fois par élément source
correspondant**, sans ordre imposé, et mémorise un lien de trace `s ↦ u`. Sur BiblioVille, elle crée
**2** stories : « abonné » et « bibliothécaire », avec le même « je veux ».

**Pourquoi elle est incomplète** (et nous l'avons vérifié dans USE, test
`t2_sortie_subject2story.cmd`) :

- elle crée une story par **catégorie** et non par **droit** : l'abonné, qui a 3 droits, n'obtient
  qu'une story, et le texte ne dépend pas du type de droit ;
- aucun critère d'acceptation : l'invariant C1 est violé ;
- ni priorité ni estimation : l'invariant C2 est violé ;
- les stories ne sont rattachées à aucun epic ni backlog (aucune organisation) ;
- « afin de je sais … » est agrammatical.

### 7.2 Q5.b — La transformation `privacy2backlog`

**Conception.**

| Élément source | Règle | Éléments cibles |
|---|---|---|
| `Application` | `Application2Backlog` | un `Backlog` contenant un `Epic` |
| `Right` (`kind = Access`) | `Access2Story` *extends* `Right2Story` | une `UserStory` + un `AcceptanceCriterion` |
| `Right` (`kind = Rectification`) | `Rectification2Story` *extends* `Right2Story` | idem |
| `Right` (`kind = Portability`) | `Portability2Story` *extends* `Right2Story` | idem |
| `DataSubject`, `PersonalData` | aucune règle | (consultés par navigation dans les helpers) |

- **Une règle par type de droit, avec garde** : les gardes `kind = #Access`, `#Rectification`,
  `#Portability` sont **exclusives et exhaustives** (exactement un littéral par droit), donc chaque
  `Right` est transformé une et une seule fois (deux règles correspondant au même élément
  provoqueraient une erreur d'exécution). La partie commune (identifiant, rôle, priorité,
  estimation, « étant donné ») est factorisée dans la **règle abstraite** `Right2Story`.
- **Résolution implicite** : `stories <- thisModule.orderedRights` affecte une séquence de `Right` ;
  ATL la remplace par les éléments cibles correspondants. C'est le **premier** élément du motif
  cible (`u : UserStory`, avant `c`) qui est retenu, d'où l'ordre des éléments `to`.
- **Helpers** : `orderedRights` et `storyId` (D6) ; `portableData`, `nonPortableData`,
  `joinNames` et `exclusionNote` (filtrage `portable = true` pour la portabilité, sans séparateur
  en tête) ; `priority` et `estimate` (tables D2/D3, une seule source).
- Littéraux d'énumération : `#Access` en ATL, `RightKind::Access` en OCL/USE.

*Fichier `atl/privacy2backlog.atl`*

```atl
-- @atlcompiler atl2006
-- @nsURI Privacy=http://hai919i/privacy
-- @nsURI US=http://hai919i/userstories
-- =====================================================================
-- Q5.b : transformation M2M privacy2backlog (MM privacy -> MM user stories)
-- HAI919I - TP "Du RGPD aux user stories" - application BiblioVille
--
-- Principe :
--  * Application  -> un Backlog contenant un Epic (organisation minimale) ;
--  * Right        -> une UserStory + un AcceptanceCriterion
--                    (une règle concrète par RightKind, gardes exclusives
--                    et exhaustives, partie commune factorisée dans la
--                    règle abstraite Right2Story) ;
--  * DataSubject, PersonalData : pas de règle, consultés par navigation.
-- Les informations non déductibles de la source (priorité, estimation,
-- identifiant) suivent les tables de décision D2, D3, D6 du rapport, les
-- mêmes que pour le backlog écrit à la main (Q4.b).
-- =====================================================================
module privacy2backlog;
create OUT : US from IN : Privacy;

-- ---------------------------------------------------------------------
-- Helpers : ordre déterministe et identifiants (table D6)
-- ---------------------------------------------------------------------

-- L'application source (une seule par modèle)
helper def : application : Privacy!Application =
	Privacy!Application.allInstances()->asSequence()->first();

-- Tous les droits, dans l'ordre : subjects, puis rights de chaque subject
helper def : orderedRights : Sequence(Privacy!Right) =
	thisModule.application.subjects->collect(s | s.rights)->flatten();

-- Identifiant "US-nn" = rang du droit dans orderedRights, sur 2 chiffres
helper context Privacy!Right def : storyId : String =
	let n : Integer = thisModule.orderedRights->indexOf(self) in
	'US-' + (if n < 10 then '0' else '' endif) + n.toString();

-- ---------------------------------------------------------------------
-- Helpers : données personnelles (portable = true / false)
-- ---------------------------------------------------------------------

helper context Privacy!DataSubject def : portableData : Sequence(Privacy!PersonalData) =
	self.data->select(d | d.portable);

helper context Privacy!DataSubject def : nonPortableData : Sequence(Privacy!PersonalData) =
	self.data->reject(d | d.portable);

-- "nom, courriel, ..." (sans séparateur en tête)
helper def : joinNames(ds : Sequence(Privacy!PersonalData)) : String =
	ds->iterate(d; acc : String = '' |
		if acc = '' then d.name else acc + ', ' + d.name endif);

-- " (données non exportées : ...)" ou '' s'il n'y en a aucune
helper context Privacy!DataSubject def : exclusionNote : String =
	if self.nonPortableData->isEmpty() then ''
	else ' (données non exportées : ' + thisModule.joinNames(self.nonPortableData) + ')'
	endif;

-- ---------------------------------------------------------------------
-- Helpers : tables d'attribution D2 (priorité) et D3 (estimation)
-- ---------------------------------------------------------------------

helper context Privacy!Right def : priority : US!Priority =
	if self.kind = #Access then #High
	else if self.kind = #Rectification then #Medium
	else #Low endif endif;

helper context Privacy!Right def : estimate : Integer =
	if self.kind = #Access then 2
	else if self.kind = #Rectification then 3
	else 5 endif endif;

-- ---------------------------------------------------------------------
-- Règles
-- ---------------------------------------------------------------------

-- Organisation : un Backlog contenant un Epic, qui regroupe toutes les
-- stories (résolution implicite Right -> UserStory, dans l'ordre D6).
rule Application2Backlog {
	from
		a : Privacy!Application
	to
		b : US!Backlog (
			name <- 'Backlog RGPD – ' + a.name,
			epics <- Sequence{e}
		),
		e : US!Epic (
			title <- 'Droits des personnes concernées – ' + a.name,
			stories <- thisModule.orderedRights
		)
}

-- Partie commune à toutes les stories. u est le PREMIER élément cible :
-- c'est lui que la résolution implicite associe à un Right.
abstract rule Right2Story {
	from
		r : Privacy!Right
	to
		u : US!UserStory (
			id <- r.storyId,
			role <- r.subject.role,
			priority <- r.priority,
			estimate <- r.estimate,
			criteria <- Sequence{c}
		),
		c : US!AcceptanceCriterion (
			givenClause <- 'un ' + r.subject.role + ' authentifié'
		)
}

rule Access2Story extends Right2Story {
	from
		r : Privacy!Right (r.kind = #Access)
	to
		u : US!UserStory (
			want <- 'consulter mes données personnelles',
			soThat <- 'savoir ce qui est traité sur moi'
		),
		c : US!AcceptanceCriterion (
			whenClause <- 'il demande l’accès à ses données personnelles',
			thenClause <- 'toutes ses données personnelles lui sont présentées : '
				+ thisModule.joinNames(r.subject.data)
		)
}

rule Rectification2Story extends Right2Story {
	from
		r : Privacy!Right (r.kind = #Rectification)
	to
		u : US!UserStory (
			want <- 'rectifier mes données personnelles inexactes',
			soThat <- 'garantir l’exactitude des informations me concernant'
		),
		c : US!AcceptanceCriterion (
			whenClause <- 'il soumet la correction d’une de ses données personnelles',
			thenClause <- 'la donnée corrigée est enregistrée et sa nouvelle valeur lui est présentée'
		)
}

-- Portabilité : seules les données portable = true sont exportées
-- (RightKind::Portability = type de droit ; PersonalData.portable = propriété
-- d'une donnée).
rule Portability2Story extends Right2Story {
	from
		r : Privacy!Right (r.kind = #Portability)
	to
		u : US!UserStory (
			want <- 'récupérer mes données portables dans un format structuré',
			soThat <- 'pouvoir les réutiliser ou les transmettre à un autre service'
		),
		c : US!AcceptanceCriterion (
			whenClause <- 'il demande l’export de ses données personnelles',
			thenClause <- 'seules ses données portables lui sont fournies, dans un format structuré et lisible par machine : '
				+ thisModule.joinNames(r.subject.portableData)
				+ r.subject.exclusionNote
		)
}
```

### 7.3 Q5.c — Application et vérification

**Exécution.** La transformation a été compilée (compilateur ATL2006) et exécutée sur la machine
virtuelle EMFVM d'**ATL 4.9**, hors Eclipse, grâce au lanceur `outils/atl-runner` (voir annexe A).
Deux problèmes techniques ont été rencontrés et corrigés :

1. **Encodage** : ATL 4.9 écrit le fichier `.asm` avec le jeu de caractères par défaut de la JVM
   (UTF-8 depuis Java 18, JEP 400) mais déclare `ISO-8859-1` dans l'en-tête : les littéraux
   accentués étaient relus doublement encodés (« donnÃ©es »). Le lanceur aligne l'en-tête sur
   l'encodage réel.
2. **Valeur par défaut** : EMF ne sérialisait pas `priority = High` (premier littéral, valeur par
   défaut) ; d'où `unsettable = true` sur `priority` (section 5.1).

**Trace d'exécution.**

| Règle déclenchée | Élément source | Garde | Éléments créés |
|---|---|---|---|
| `Application2Backlog` | `app` | — | `Backlog` « Backlog RGPD – BiblioVille », `Epic` |
| `Access2Story` | `r1` (s1, Access) | vraie | `US-01` + critère |
| `Rectification2Story` | `r2` (s1, Rectification) | vraie | `US-02` + critère |
| `Portability2Story` | `r3` (s1, Portability) | vraie | `US-03` + critère |
| `Access2Story` | `r4` (s2, Access) | vraie | `US-04` + critère |

Phase de résolution : `orderedRights = Sequence{r1, r2, r3, r4}` donne
`e.stories = Sequence{US-01, US-02, US-03, US-04}`, avec `b.epics = Sequence{e}` et
`u.criteria = Sequence{c}`. Au total, 10 objets cibles. Pour US-03,
`portableData = Sequence{d1, d2}` et `nonPortableData = Sequence{d3}`.

**Modèle cible obtenu** (`atl/backlog_atl.xmi`, tel que produit par ATL) :

*Fichier `atl/backlog_atl.xmi`*

```xml
<?xml version="1.0" encoding="UTF-8"?>
<us:Backlog xmi:version="2.0" xmlns:xmi="http://www.omg.org/XMI" xmlns:us="http://hai919i/userstories" name="Backlog RGPD – BiblioVille">
  <epics title="Droits des personnes concernées – BiblioVille">
    <stories id="US-01" role="abonné" want="consulter mes données personnelles" soThat="savoir ce qui est traité sur moi" priority="High" estimate="2">
      <criteria givenClause="un abonné authentifié" whenClause="il demande l’accès à ses données personnelles" thenClause="toutes ses données personnelles lui sont présentées : nom, courriel, historique des emprunts"/>
    </stories>
    <stories id="US-02" role="abonné" want="rectifier mes données personnelles inexactes" soThat="garantir l’exactitude des informations me concernant" priority="Medium" estimate="3">
      <criteria givenClause="un abonné authentifié" whenClause="il soumet la correction d’une de ses données personnelles" thenClause="la donnée corrigée est enregistrée et sa nouvelle valeur lui est présentée"/>
    </stories>
    <stories id="US-03" role="abonné" want="récupérer mes données portables dans un format structuré" soThat="pouvoir les réutiliser ou les transmettre à un autre service" priority="Low" estimate="5">
      <criteria givenClause="un abonné authentifié" whenClause="il demande l’export de ses données personnelles" thenClause="seules ses données portables lui sont fournies, dans un format structuré et lisible par machine : nom, courriel (données non exportées : historique des emprunts)"/>
    </stories>
    <stories id="US-04" role="bibliothécaire" want="consulter mes données personnelles" soThat="savoir ce qui est traité sur moi" priority="High" estimate="2">
      <criteria givenClause="un bibliothécaire authentifié" whenClause="il demande l’accès à ses données personnelles" thenClause="toutes ses données personnelles lui sont présentées : nom, identifiant professionnel"/>
    </stories>
  </epics>
</us:Backlog>
```

**Vérifications** (automatisées par `verif/verifier.py`) :

- le modèle cible, converti en SOIL (`atl/backlog_atl.soil`), **respecte les 4 invariants** de
  Q3.b dans USE, sans erreur de structure ;
- **il est identique à l'oracle de Q4.b**, attribut par attribut et dans le même ordre (comparaison
  des modèles chargés). Les deux fichiers XMI `backlog_atl.xmi` et `backlog_manuel.xmi` sont même
  identiques ligne à ligne ;
- **généralité** : la même transformation, appliquée au modèle FitClub du sujet (donnée « prénom »
  partagée entre deux catégories) et à un modèle de cas limites (portabilité sans donnée non
  portable, rôle commençant par un *h*, catégorie sans droit), produit des modèles valides.

---

## 8. Question 6 — Grammaire du backlog et transformation M2T

### 8.1 Q6.a — Grammaire EBNF

Notation ISO/IEC 14977. Le format est orienté lignes (D7) ; les multiplicités reprennent les
contraintes de MM user stories (epic non vide : `story, {story}` ; au moins un critère :
`critere, {critere}`). La règle d'élision est encodée par des classes lexicales.

*Fichier `m2t/backlog.ebnf`*

```ebnf
(* =====================================================================
   Q6.a : grammaire EBNF (notation ISO/IEC 14977) de la syntaxe textuelle
   d'un backlog de user stories.
   HAI919I - TP "Du RGPD aux user stories" - application BiblioVille
   ---------------------------------------------------------------------
   Conventions ISO 14977 : "," concaténation, "|" alternative,
   "{ }" répétition 0..n, "[ ]" option, "-" exception, "? ?" séquence
   spéciale (définie en langue naturelle).
   Le format est orienté lignes : chaque élément commence par un mot-clé
   (avec son indentation) et le texte libre s'arrête à la fin de la ligne,
   ce qui autorise des virgules dans le texte ("nom, courriel").
   Les multiplicités reprennent les contraintes du MM user stories :
   epic non vide (story, {story}) et au moins un critère par story.
   ===================================================================== *)

backlog            = "Backlog : ", texte, fin, { epic } ;

epic               = "Epic : ", texte, fin, story, { story } ;

story              = entete, role, souhait, benefice, critere, { critere } ;

entete             = "  Story ", identifiant,
                     " (priorité : ", priorite,
                     " ; estimation : ", estimation, ")", fin ;

(* élision : "qu’" devant une voyelle ou un h, "que " sinon *)
role               = "    En tant ",
                     ( "qu’", initiale-voyelle | "que ", initiale-consonne ),
                     [ texte ], ",", fin ;

souhait            = "    je veux ", texte, ",", fin ;

benefice           = "    afin de ", texte, ".", fin ;

critere            = "    Critère d’acceptation :", fin,
                     "      Étant donné ", texte, ",", fin,
                     "      quand ", texte, ",", fin,
                     "      alors ", texte, ".", fin ;

identifiant        = "US-", chiffre, chiffre, { chiffre } ;

priorite           = "haute" | "moyenne" | "basse" ;

estimation         = "1 point" | entier-au-moins-2, " points" ;

entier-au-moins-2  = chiffre-2-a-9
                   | chiffre-non-nul, chiffre, { chiffre } ;

initiale-voyelle   = "a" | "e" | "i" | "o" | "u" | "y" | "h"
                   | "à" | "â" | "é" | "è" | "ê" | "î" | "ô" | "û"
                   | "A" | "E" | "I" | "O" | "U" | "Y" | "H" | "É" ;

initiale-consonne  = caractere - initiale-voyelle ;

texte              = caractere, { caractere } ;

caractere          = ? tout caractère Unicode autre que le saut de ligne ? ;

fin                = ? saut de ligne (LF, U+000A) ? ;

chiffre            = "0" | chiffre-non-nul ;
chiffre-non-nul    = "1" | chiffre-2-a-9 ;
chiffre-2-a-9      = "2" | "3" | "4" | "5" | "6" | "7" | "8" | "9" ;
```

Pour vérifier mécaniquement la conformité, la grammaire a été transcrite règle pour règle en
**Lark** (analyseur Earley) dans `m2t/backlog.lark`.

### 8.2 Q6.b — Des niveaux pour les grammaires ?

![Modèles et grammaires](../figures/q6b_niveaux_grammaires.svg)

| Niveau | Espace des modèles | Espace des grammaires | Relation vers le niveau supérieur |
|---|---|---|---|
| M3 | Ecore (réflexif) | la notation **EBNF** (réflexive : ISO 14977 définit l'EBNF en EBNF) | « est écrit en » |
| M2 | MM user stories | **la grammaire du backlog** (`backlog.ebnf`) | « est écrite en EBNF » |
| M1 | backlog (`backlog_atl.xmi`) | **le texte** `backlog.txt` | « appartient au langage engendré par » / « est dérivable selon » |
| M0 | ? (cf. Q4.c) | **ce que décrit le texte** : le même référent flou | « décrit » |

**Ressemblances.**

- Même empilement : un niveau réflexif au sommet arrête la régression.
- La conformité est **vérifiable mécaniquement** dans les deux cas : un validateur de modèle d'un
  côté (USE `check`), un analyseur syntaxique de l'autre (Lark).
- Des **ponts** existent à chaque niveau : notre M2T (OCL → String) va de M1 à « M1 » ; une analyse
  syntaxique ferait le chemin inverse. Des outils comme Xtext relient même une grammaire (M2) à un
  métamodèle (M2), en faisant correspondre une règle à une classe, une répétition à une composition
  et un terminal à un attribut.
- C'est l'idée des **espaces techniques** (*grammarware*, *modelware*) de Kurtev, Bézivin et Akşit.

**Limites.**

1. Une grammaire décrit des **chaînes et des arbres**, un métamodèle des **graphes** : la paire
   inverse `rights`/`subject` ou la référence partagée `data` n'ont pas d'équivalent direct ; dans
   le texte, une référence devient un nom répété (le rôle est recopié dans chaque story).
2. Une grammaire non contextuelle n'exprime que la syntaxe : elle capture « au moins un critère »
   (répétition) et même l'élision (règle lexicale), mais **pas** l'unicité des identifiants (C4) ni
   une contrainte comme Q2.1. Les invariants OCL n'ont pas d'équivalent.
3. La relation de conformité diffère de nature : dans un modèle, **chaque objet** est instance d'une
   métaclasse, alors qu'un texte n'est pas fait d'« instances de règles ». C'est son **arbre de
   dérivation** qui l'est, et le vrai pendant du modèle M1 serait plutôt cet arbre que la chaîne
   elle-même.
4. M0 reste aussi flou qu'en Q4.c : le texte ne représente rien de plus que le modèle dont il est
   la projection, et la question « que décrit ce texte ? » renvoie aux mêmes candidats (besoins,
   logiciel futur, travail de l'équipe).

L'analogie tient donc bien pour M1–M3, avec les réserves 1 à 3, et bute au même endroit que pour
les user stories : le niveau M0.

### 8.3 Q6.c — Transformation M2T en OCL

La M2T est spécifiée par des **opérations OCL qui renvoient des `String`**, définies dans
`userstories/userstories.use` et évaluées par USE (navigation + `concat`) :

*Fichier `userstories/userstories.use`*

```ocl
class Backlog
attributes
  name : String
operations
  -- Q6.c : texte du backlog ; epics dans l'ordre de la collection ordonnée
  toText() : String =
    'Backlog : '.concat(self.name).concat('\n')
      .concat(self.epics->iterate(e; acc : String = '' | acc.concat(e.toText())))
end

class Epic
attributes
  title : String
operations
  -- stories triées par numéro d'identifiant (US-01, US-02, ...)
  orderedStories() : OrderedSet(UserStory) =
    self.stories->sortedBy(s | s.number())
  toText() : String =
    'Epic : '.concat(self.title).concat('\n')
      .concat(self.orderedStories()->iterate(s; acc : String = '' | acc.concat(s.toText())))
end

class UserStory
attributes
  id : String
  role : String
  want : String
  soThat : String
  priority : Priority
  estimate : Integer
operations
  -- partie numérique de l'identifiant "US-nn" (clé de tri numérique)
  number() : Integer =
    self.id.substring(4, self.id.size()).toInteger()
  -- élision : "En tant qu'abonné" / "En tant que bibliothécaire"
  rolePrefix() : String =
    if Set{'a','e','i','o','u','y','h','à','â','é','è','ê','î','ô','û',
           'A','E','I','O','U','Y','H','É'}->includes(self.role.substring(1, 1))
    then 'qu’' else 'que ' endif
  priorityLabel() : String =
    if self.priority = Priority::High then 'haute'
    else if self.priority = Priority::Medium then 'moyenne'
    else 'basse' endif endif
  estimateLabel() : String =
    self.estimate.toString().concat(if self.estimate = 1 then ' point' else ' points' endif)
  toText() : String =
    '  Story '.concat(self.id)
      .concat(' (priorité : ').concat(self.priorityLabel())
      .concat(' ; estimation : ').concat(self.estimateLabel()).concat(')\n')
      .concat('    En tant ').concat(self.rolePrefix()).concat(self.role).concat(',\n')
      .concat('    je veux ').concat(self.want).concat(',\n')
      .concat('    afin de ').concat(self.soThat).concat('.\n')
      .concat(self.criteria->iterate(c; acc : String = '' | acc.concat(c.toText())))
end

class AcceptanceCriterion
attributes
  givenClause : String
  whenClause : String
  thenClause : String
operations
  toText() : String =
    '    Critère d’acceptation :\n'
      .concat('      Étant donné ').concat(self.givenClause).concat(',\n')
      .concat('      quand ').concat(self.whenClause).concat(',\n')
      .concat('      alors ').concat(self.thenClause).concat('.\n')
end
```

**Ordre de production (sortie déterministe).**

1. **Epics** : dans l'ordre de la collection ordonnée `Backlog.epics`.
2. **Stories d'un epic** : triées par **numéro d'identifiant** (`sortedBy(s | s.number())`, partie
   numérique de `US-nn`). C'est un tri numérique, donc correct au-delà de 99 stories, et total grâce
   à C4. Cet ordre coïncide avec l'ordre D6 de production par ATL.
3. **Critères d'une story** : dans l'ordre de la collection ordonnée `UserStory.criteria`.

**Remarques.**

- `rolePrefix()` produit l'élision (« qu’abonné » / « que bibliothécaire »), avec une
  simplification : tout *h* est traité comme muet.
- Le saut de ligne s'écrit `'\n'`, séquence d'échappement acceptée par USE.
- Enfin, `toString()` convertit l'estimation, qui est un entier.

### 8.4 Q6.d — Texte obtenu et conformité

Évaluation de `Backlog::toText()` sur le backlog produit par ATL en Q5 (`m2t/backlog.txt`) :

*Fichier `m2t/backlog.txt`*

```text
Backlog : Backlog RGPD – BiblioVille
Epic : Droits des personnes concernées – BiblioVille
  Story US-01 (priorité : haute ; estimation : 2 points)
    En tant qu’abonné,
    je veux consulter mes données personnelles,
    afin de savoir ce qui est traité sur moi.
    Critère d’acceptation :
      Étant donné un abonné authentifié,
      quand il demande l’accès à ses données personnelles,
      alors toutes ses données personnelles lui sont présentées : nom, courriel, historique des emprunts.
  Story US-02 (priorité : moyenne ; estimation : 3 points)
    En tant qu’abonné,
    je veux rectifier mes données personnelles inexactes,
    afin de garantir l’exactitude des informations me concernant.
    Critère d’acceptation :
      Étant donné un abonné authentifié,
      quand il soumet la correction d’une de ses données personnelles,
      alors la donnée corrigée est enregistrée et sa nouvelle valeur lui est présentée.
  Story US-03 (priorité : basse ; estimation : 5 points)
    En tant qu’abonné,
    je veux récupérer mes données portables dans un format structuré,
    afin de pouvoir les réutiliser ou les transmettre à un autre service.
    Critère d’acceptation :
      Étant donné un abonné authentifié,
      quand il demande l’export de ses données personnelles,
      alors seules ses données portables lui sont fournies, dans un format structuré et lisible par machine : nom, courriel (données non exportées : historique des emprunts).
  Story US-04 (priorité : haute ; estimation : 2 points)
    En tant que bibliothécaire,
    je veux consulter mes données personnelles,
    afin de savoir ce qui est traité sur moi.
    Critère d’acceptation :
      Étant donné un bibliothécaire authentifié,
      quand il demande l’accès à ses données personnelles,
      alors toutes ses données personnelles lui sont présentées : nom, identifiant professionnel.
```

**Conformité à la grammaire.** Le texte est **accepté** par l'analyseur Lark dérivé de la grammaire
(4 nœuds `story` dans l'arbre). Esquisse de dérivation de la story US-04 :

```text
story
├── entete      "  Story " identifiant=US-04 " (priorité : " priorite=haute
│               " ; estimation : " estimation="2 points" ")" fin
├── role        "    En tant " "que " initiale-consonne=b "ibliothécaire" "," fin
├── souhait     "    je veux " texte="consulter mes données personnelles" "," fin
├── benefice    "    afin de " texte="savoir ce qui est traité sur moi" "." fin
└── critere     "    Critère d’acceptation :" fin
                "      Étant donné " texte="un bibliothécaire authentifié" "," fin
                "      quand " texte="il demande l’accès à ses données personnelles" "," fin
                "      alors " texte="toutes … : nom, identifiant professionnel" "." fin
```

**Autres contrôles.**

- **Contrôles négatifs** : la grammaire rejette une élision fautive (« que abonné »), une story sans
  critère et une priorité inconnue.
- **Cohérence** : la M2T appliquée à l'oracle de Q4.b donne exactement le même texte, et deux
  évaluations successives sont identiques (déterminisme).
- **Généralité** : les textes de FitClub et des cas limites sont eux aussi conformes.

---

## 9. Vérification de cohérence finale

Toutes les vérifications sont rejouées par `python verif/verifier.py` (sortie complète ci-dessous) :

| Vérification | Statut |
|---|---|
| BiblioVille (XMI et SOIL équivalents) satisfait les 3 invariants de Q2 | ✔ |
| Chaque contre-exemple de Q2 viole exactement l'invariant visé | ✔ |
| d1 et d4 distincts partout (figure M1, XMI, SOIL) | ✔ |
| Extension M3 identique en Q1 et Q4.a (EEnum, EEnumLiteral, EDataType, eOpposite, containment) | ✔ |
| Oracle (Q4.b) : 4 invariants de Q3.b OK ; XMI et SOIL équivalents | ✔ |
| Sortie ATL (Q5.c) : 4 invariants de Q3.b OK | ✔ |
| **Backlog ATL = backlog manuel**, attribut par attribut, ordre compris | ✔ |
| Priorités et estimations identiques dans la table D2/D3, l'oracle et les helpers ATL | ✔ |
| L'extrait de Q4.a est un sous-ensemble exact de Q4.b | ✔ |
| US-03 : uniquement nom et courriel ; US-04 présente | ✔ |
| Texte conforme à la grammaire ; élisions correctes ; sortie déterministe | ✔ |
| Multiplicités de la grammaire cohérentes avec les invariants de Q3 | ✔ |

*Fichier `verif/resultats_verification.txt`*

```text
Q1/Q2 - MM privacy, modèle BiblioVille, contraintes OCL
  OK    biblioville.xmi (EMF) == biblioville.soil (USE)
  OK    d1 et d4 : deux objets distincts nommés 'nom'
  OK    BiblioVille satisfait les 3 invariants
  OK    variante globale de Q2.2 fausse sur BiblioVille (piège de portée)
  OK    Q2.1 est une implication (bibliothécaire : donnée portable sans Portability)
  OK    cx Q2.1 étape 1 (d4 portable) : aucun invariant violé
  OK    cx Q2.1 étape 2 : seule PortabiliteImpliqueDonneePortable violée
  OK    cx Q2.2 : seule NomsDeDonneesDistincts violée
  OK    cx Q2.3 : seule DroitsDeTypesDistincts violée
Q3.b/Q4.b - MM user stories, contraintes OCL, backlog manuel (oracle)
  OK    oracle : 4 invariants satisfaits, structure correcte
  OK    oracle : 4 stories et 4 critères
  OK    oracle : backlog_manuel.xmi (EMF) == backlog_manuel.soil (USE)
  OK    contre-exemples : les 4 invariants sont violés
  OK    sortie de Subject2Story (5.a) : C1 et C2 violées
Q5.c - exécution ATL, conformité, comparaison avec l'oracle
  OK    privacy2backlog.atl compile et s'exécute (ATL 4.9 / EMFVM)
  OK    modèle cible : 4 invariants de Q3.b satisfaits, structure correcte
  OK    backlog ATL == backlog manuel (attribut par attribut, ordre compris)
  OK    4 user stories (une par Right)
  OK    généralité : ATL sur fitclub.xmi -> modèle cible valide
  OK    généralité : ATL sur cas_limites.xmi -> modèle cible valide
Q6.d - M2T OCL et conformité du texte à la grammaire
  OK    texte produit (m2t/backlog.txt)
  OK    M2T(sortie ATL) == M2T(oracle)
  OK    déterminisme : deux évaluations identiques
  OK    backlog.txt conforme à la grammaire (analyse Lark)
  OK    élision : « En tant qu’abonné » et « En tant que bibliothécaire »
  OK    US-03 : seules nom et courriel exportées
  OK    généralité : texte de fitclub conforme à la grammaire
  OK    généralité : texte de cas_limites conforme à la grammaire
  OK    grammaire rejette : élision fautive « que abonné »
  OK    grammaire rejette : story sans critère
  OK    grammaire rejette : priorité inconnue

31/31 vérifications réussies
```

---

## 10. Limites et perspectives

- **Précondition de la transformation** : l'ATL suppose un modèle source valide (invariants de Q2).
  Sans Q2.3, deux droits Access d'une même catégorie produiraient deux stories identiques (aux
  identifiants près).
- **Langue** : article et accord fixes (« un abonné authentifié ») ; tout *h* initial est traité
  comme muet.
- **Rectification** : MM privacy n'indique pas quelles données sont rectifiables ; le critère est
  donc générique (rectifier un « historique des emprunts » aurait peu de sens métier).
- **Portabilité** : les valeurs de `portable` sont des hypothèses de modélisation (apps20) ;
  l'historique des emprunts, donnée observée, pourrait juridiquement relever de l'article 20.
- **Une seule application par modèle source** (helper `application`), conformément au sujet.
- **Extensions possibles** : un epic par catégorie de personnes ; une règle ATL de traçabilité vers
  le droit source ; un critère supplémentaire pour la portabilité (format d'export).

---

## 11. Annexe A — Artefacts et reproduction

```text
projet-idm/
├── privacy/        privacy.ecore, privacy.use (MM + invariants Q2), biblioville.xmi/.soil, tests/
├── userstories/    userstories.ecore, userstories.use (MM + invariants Q3.b + M2T Q6.c),
│                   backlog_manuel.soil/.xmi (oracle Q4.b), tests/
├── atl/            privacy2backlog.atl (Q5.b), privacy2backlog.asm (compilé),
│                   backlog_atl.xmi (sortie ATL), backlog_atl.soil (même modèle pour USE)
├── m2t/            backlog.ebnf (Q6.a), backlog.lark (transcription exécutable), backlog.txt (Q6.d)
├── figures/        sources Graphviz (.dot) et rendus (.svg, .png)
├── verif/          verifier.py, resultats_verification.txt, modeles/ (FitClub, cas limites)
├── outils/         atl-runner/ (exécution ATL hors Eclipse), build_rapport.py
└── rapport/        rapport.src.md → rapport.md / rapport.html / rapport.pdf, script_video.md
```

Prérequis : Java 17+, Maven, Python 3 (`pip install pyecore lark markdown`), USE 7.x, Graphviz.

```powershell
powershell -File outils\atl-runner\run-atl.ps1   # compile et exécute privacy2backlog.atl
python verif\verifier.py                         # rejoue et vérifie toute la chaîne
python outils\build_rapport.py                   # régénère rapport.md / .html / .pdf
```

---

## 12. Annexe B — Proposé par l'IA / corrigé par nous

Nous avons utilisé un assistant d'IA générative pour : le plan de travail, une première version des
artefacts (Ecore, OCL, ATL, grammaire), les scripts d'outillage et les figures. Toutes ses
propositions ont été **exécutées et testées** ; le tableau ci-dessous recense celles qui ont dû être
corrigées.

| # | Proposé par l'IA | Constat | Corrigé par nous |
|---|---|---|---|
| 1 | « `role` est probablement un mot réservé de USE ; il faudra renommer l'attribut ». | Test dans USE 7.5.0 : `role` est accepté comme nom d'attribut. | Attribut conservé sous le nom `role` (fidèle au sujet). |
| 2 | Attributs `given` / `when` / `then` pour le critère. | `then` est un mot-clé d'OCL et d'ATL. | Renommés `givenClause` / `whenClause` / `thenClause`. |
| 3 | `soThat` = « que les informations me concernant soient exactes ». | Rendu « afin de que … » agrammatical. | « garantir l’exactitude des informations me concernant ». |
| 4 | `orderedStories() : Sequence(UserStory)`. | Erreur de typage USE : `sortedBy` sur un `OrderedSet` renvoie un `OrderedSet`. | Type de retour `OrderedSet(UserStory)`. |
| 5 | Exécution ATL avec les jars par défaut. | Accents doublement encodés (en-tête `.asm` ISO-8859-1 contre octets UTF-8). | Alignement de l'en-tête `.asm` ; sortie XMI forcée en UTF-8. |
| 6 | `priority` simple attribut énuméré. | `High` (valeur par défaut) absent du XMI produit : « non renseignée » et « haute » indiscernables. | `unsettable = true` dans l'Ecore. |
| 7 | Scripts de test USE avec `open biblioville.soil`. | Chemin résolu par rapport au `.cmd` : modèle vide et `check` **trivialement vrai**. | Chemins corrigés et assertions sur le nombre d'objets ajoutées au vérificateur. |
| 8 | Contre-exemple de Q2.1 : ajouter Portability au bibliothécaire. | Aucune violation : d4 « nom » est portable (implication). | Test en deux étapes (ajout du droit, puis `d4.portable := false`). |
| 9 | Commentaires XML dans les fichiers `.ecore`/`.xmi`. | Refusés par pyecore à l'intérieur des éléments. | Commentaires déplacés avant la racine. |

**À compléter par le binôme** : relecture critique personnelle des réponses ouvertes (Q4.c, Q6.b),
vérification des choix de rédaction des stories, et toute modification supplémentaire apportée
après cette version.
