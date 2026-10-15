# Décisions d'implémentation du premier lot

La spec v0.3 est la base ; ce document rend explicites les corrections retenues
après revue. Les valeurs numériques sont des paramètres provisoires.

## Géométrie et conventions

Les coordonnées de départ ne sont jamais exposées par le moteur. Dans les
fixtures, le départ interne est `(0, 0, 0)`. Le repère initial définit forward=+X,
left=+Y, up=+Z ; right vaut donc −Y. Une orientation est décrite par ses vecteurs
forward et up, axes unitaires orthogonaux. Les 24 paires forment exactement le
groupe des rotations propres du cube.

Les transformations sont définies par leurs effets sur les vecteurs : yaw left
envoie forward vers left ; pitch up envoie forward vers up ; roll clockwise
envoie up vers right. Ce dernier est positif au sens de la main droite autour
de forward, vu en regardant dans le sens du déplacement.

Un couloir contient une suite simple de cellules voisines. Sa longueur est
`len(cells) - 1`, en déplacements unitaires, et non le nombre de cellules
incluant les deux extrémités. Deux couloirs peuvent partager une salle endpoint,
jamais une cellule intérieure ; aucun intérieur ne contient une autre salle.
Des cellules adjacentes ne créent pas de connexion implicite : les parois et les
jonctions sont définies par le graphe des couloirs. Le déplacement est une action
atomique entre salles ; aucune action n'est possible au milieu d'un couloir.

## Événements de twist et inversion

`Twist(segment=i, sign=+1)` désigne un quart de tour horaire à `cells[i+1]`,
autour de la direction `cells[i+1] - cells[i]`, après le déplacement sur ce
segment et avant le coude suivant. Plusieurs twists au même segment respectent
leur ordre dans la liste.

Au retour : parcourir les segments en ordre inverse, s'aligner sur la direction
inverse, appliquer les twists dans l'ordre inverse **avant** le déplacement,
avec le **même signe local**. Cela inverse la rotation physique, puisque l'axe
du déplacement est lui-même inversé. Cette représentation lève l'ambiguïté
« après une cellule » à un coude ; elle n'est pas équivalente à renverser une
liste de primitives textuelles.

En Full-24, notons P la composition locale des rotations du passage aller, Q
celle du retour, sans les rotations de départ, et U le yaw de 180° du demi-tour.
La convention de composition est `orientation_finale = orientation_entree * P`.
L'invariant I4 est exactement :

```text
Q = U * inverse(P) * U
```

Ainsi, un aller-retour retrouve l'orientation d'entrée, suivie de U, et un nouvel
aller retrouve exactement la première pose d'arrivée. Les tests couvrent toutes
les orientations initiales, y compris celles nécessitant une rotation de départ.

## Global-up

Full-24 conserve le transport géométrique et tous les twists. Global-up utilise
les mêmes cellules et ignore les twists du couloir, puis ajoute les corrections
nécessaires pour stabiliser l'orientation :

- sur un segment horizontal, up=+Z ;
- sur un segment vertical de signe s, up=−s × dernier forward horizontal.

Le dernier forward horizontal est récupérable depuis le frame vertical courant :
`f_prev = -forward.z * up`. Un demi-tour vertical conserve la règle générale de
départ (deux yaw right), puis ajoute si nécessaire deux rolls pour rétablir
l'héritage. Les rotations correctives sont toutes présentes dans l'odométrie.

Il existe 4 orientations horizontales et 8 verticales, donc 12 états. La
stabilisation se fait avant le déplacement sur le segment, pas nécessairement
après chaque rotation intermédiaire. I4 exprime la réversibilité du transport
Full-24 ; on ne l'impose pas à une projection stabilisant l'orientation.

Cette ablation compare une orientation stabilisée à un transport libre avec
twists. Elle ne permet pas à elle seule d'attribuer une différence exclusivement
aux twists. Les sondes H1 incluent donc un contrôle `transport-only` conservant
le transport Full-24 et retirant seulement les twists. Les fixtures permettent
aussi de construire ce contrôle en remplaçant leurs couloirs par des copies
sans twists.

## Observations et quête

Chaque observation expose landmark, directions locales des sorties, objets et
événements locaux ; l'inventaire est réinjecté. Les numéros de sorties sont
réattribués à chaque observation dans l'ordre forward, back, left, right, up,
down. Ils ne codent ni un nœud cible ni une identité permanente d'arête.

L'odométrie exacte contient chaque quart de tour et chaque distance entière,
y compris le départ et les corrections Global-up. Topology-Only expose `null`
pour cette observation de traversée. Les erreurs sont identiques entre modes.
Le renderer de ce lot utilise un anglais contrôlé, sans paraphrases aléatoires.

Key 1 se ramasse automatiquement à l'entrée dans sa salle. Chest k consomme Key k
et contient Key k+1 ; le dernier coffre contient l'artefact. Les coffres sont
numérotés et restent visibles après ouverture. Le départ possède un landmark
ordinaire du même type que les autres salles, sans marqueur « départ ». Cela
permet sa reconnaissance dans la condition à aliasing faible.

## Rappel, budgets et homing

L'unité de `l_i` et `p_i` est le mouvement entre deux salles, indépendamment de la
longueur géométrique. Le nombre d'unités parcourues est reporté séparément. Cela
évite qu'un choix de routage change la valeur d'une action de navigation ; sa
complexité d'odométrie reste visible dans la distribution des longueurs.

Un événement naît lors de l'acquisition de Key k si Chest k avait déjà été observé
avant cette acquisition. Un coffre vu pour la première fois dans la salle où
sa clé vient d'être ramassée ne constitue pas une rencontre anticipée. Le
déplacement qui a permis l'acquisition appartient au graphe connu mais ne compte
pas dans `p_i` : le rappel commence depuis la position d'acquisition.

`l_i` est figé sur les arêtes traversées. `observed_oracle_shortest` est calculé
sur les arêtes incidentes aux salles observées, avec leurs destinations internes :
c'est une borne inférieure oracle réservée à l'évaluateur, pas une information
prétendument disponible à l'agent.

Le budget d'actions est `ceil(beta * l_i) + 1`, avec beta=3 par défaut. Les
déplacements, ouvertures et erreurs consomment tous ce budget. L'action qui
acquiert la clé est exclue. Une ouverture lors de la dernière action autorisée
réussit. Sinon, l'événement expire après cette action ; une ouverture tardive peut
faire progresser la quête, mais ne répare pas le score de rappel. Les événements
actifs à la fin de l'épisode deviennent des échecs. Un rapport en cours
d'épisode est provisoire et indique explicitement le nombre d'événements actifs.

RecallSPL suit la moyenne par événement avec succès dans le budget. Pour une
cible déjà sur place (`l_i=0`), une ouverture sans déplacement vaut 1 et toute
excursion vaut 0. Aucun événement (`N=0`) donne des métriques `null`. La
complétion de quête et le nombre d'événements sont systématiquement reportés.

`micro_path_ratio` est littéralement `sum(l_i) / sum(p_i)` sur tous les événements,
échecs compris, avec `p_i` arrêté à la clôture de l'événement. Il vaut `null` si
le dénominateur est nul et peut dépasser 1 lorsqu'un raccourci est découvert
après l'acquisition de la clé. Ce ratio descriptif ne remplace pas RecallSPL.

HomingSPL utilise le plus court chemin sur le graphe complet, figé à l'acquisition
de l'artefact, et les mouvements ultérieurs. Seule une déclaration au départ
réussit ; une mauvaise déclaration termine l'épisode. Une déclaration avant
l'artefact est une action invalide. Le budget global inclut `open` et
`declare_home`. Une déclaration correcte sur la dernière action autorisée réussit.

## Mémoire et périmètre expérimental

Le scratchpad est limité en points de code Unicode, sans estimation de tokens.
Le dépassement lève une erreur et préserve le contenu précédent. Le contexte
contient le système, l'inventaire, l'observation courante, les K dernières paires
action/observation et le scratchpad. Aucun champ de raisonnement intermédiaire
n'est conservé avec l'action.

Le runner LLM ajouté au lot H1 applique ces règles : chaque réponse, même
mal formée ou dépassant le scratchpad, consomme son appel d'inférence et une
action. Un dépassement préserve l'ancien scratchpad. Il journalise prompt,
configuration, sorties visibles, usages disponibles et état de l'environnement.
Les garanties exactes des adaptateurs et le protocole d'inférence H1 sont
décrits dans [h1-protocol.md](h1-protocol.md). Les contrôles mécaniques restent
distincts des mesures sur modèles authentifiés.

Les seuils mean≤6 et max≤12 déplacements unitaires sont vérifiés pour les fixtures.
Ils ne sont pas imposés à tous les mondes manuels : aucun générateur de seeds
n'est encore présent. Le bruit d'odométrie et l'aliasing fort restent hors de ce
lot. Les micro-environnements valident la mécanique ; ils ne constituent pas
seuls un critère d'arrêt de H1.

## Révisions du 2026-09-09

**Le générateur procédural n'est plus conditionné à H1.** Le critère d'arrêt
initial faisait dépendre la construction du générateur d'une pénalité Full-24
démontrée. Or les quatre pilotes étaient sous-puissants (voir
[RESULTS.md](RESULTS.md)), et un benchmark de navigation à mémoire bornée reste
utile que cette pénalité existe ou non. H1 reste une hypothèse ouverte ; le
[protocole v5](roll-timing-v5-protocol.md) teste seulement le placement d'un roll
unique, pas le contraste Global-up / Full-24. Le générateur peut avancer
indépendamment de ces deux questions.

**Taille d'échantillon.** Tout nouveau protocole fixe un effet minimal
d'intérêt et vérifie la puissance de sa règle de décision avec
`python -m maze_bench.power` avant les appels.

**Homing sans artefact vaut `null`.** `homing_spl` suit désormais la même
convention que les métriques de rappel : `null` quand aucune phase de homing
n'a commencé, 0 quand elle a échoué. Les rapports de quête antérieurs
affichent 0,0 dans le premier cas.

**Reprise à code identique.** `resume` des sondes exige maintenant, comme le
runner multi-tours, que tous les fichiers sources soient identiques au
manifeste source. L'exemption de `experiments.py` et `h1.py` est supprimée.

**Générateur procédural (2026-09-09).** Les mondes générés respectent les
mêmes validations que les fixtures, plus les seuils mean ≤ 6 et max ≤ 12.
Le placement de la quête est une heuristique documentée dans
[generator.md](generator.md) ; la sélection des seeds n'utilise que la
baseline mécanique, jamais un score de modèle, et liste toutes les seeds
parcourues avec leur motif.

**Intervention sur le retour (après revue).** Le protocole
[homing-reminder v1](homing-reminder-v1-protocol.md) utilise un préfixe LLM
commun jusqu'à l'artefact, puis deux continuations de 40 actions, avec ou sans
réinjection du seul landmark initial. Full-24 et effort `medium` sont fixes.
Le succès apparié de déclaration est le critère principal ; présence au vrai
départ et occasions manquées sont des diagnostics évaluateur, pas une mesure
de croyance interne. Cette intervention ne teste pas H1. Les anciennes données
restent intactes ; la revue corrige seulement leurs interprétations documentaires.

**Géométrie à n dimensions (2026-09-09).** `geometry.py` reste le moteur 3D
du labyrinthe : `Orientation` (forward, up) et le produit vectoriel n'existent
qu'en dimension 3. `ndgeometry.py` représente une orientation de Z^n par un
repère complet, une matrice de permutation signée de déterminant +1, et une
rotation élémentaire par un quart de tour dans un plan du repère courant
(« envoyer l'axe i vers l'axe j »). Le groupe a 2^(n−1)·n! éléments, vérifié
par clôture (24 en 3D, 192 en 4D). La correspondance avec le moteur 3D est
testée sur les 24 orientations et 6 rotations : yaw = plan (forward, left),
pitch = (forward, up), roll = (left, up). Aucun code 3D n'est modifié ; le
protocole [nd-pose-v1](nd-pose-v1-protocol.md) se branche par le nom du
scorer et du type de cas dans le manifeste, et les runs antérieurs restent
recalculables à l'identique.

**Langage de rotation uniforme pour les sondes de dimension.** Le bras 3D des
sondes de dimension n'utilise pas yaw/pitch/roll mais le même langage
générique que le bras 4D, pour que la dimension soit le seul facteur qui
change. Il n'est donc comparable aux pilotes v1 à v5 que descriptivement.

**Labyrinthe 4D par défaut (2026-10-06).** Le moteur de quête accepte des
mondes de dimension 3 ou 4, détectée à partir des coordonnées des salles. La
dimension 3 garde intégralement le chemin d'origine (`geometry.py`, rolls à
signe local, renderer `exact-en-v1`, prompt inchangé) : mondes générés,
baselines et rejeu des 80 épisodes de quête archivés sont identiques avant et
après le changement. La dimension 4 utilise les repères de `ndgeometry.py`,
un seul mode d'orientation `full-192` (toutes les rotations conservées, 192
orientations), des twists définis par un plan du monde et le langage uniforme
des sondes nd-v1. Le choix de ce langage plutôt que d'un vocabulaire à la
yaw/pitch/roll étendu suit le résultat nd-v1 : il ne coûte rien de mesurable
au modèle et ne lui offre aucun mot familier pour le quatrième axe. Les
commandes `play`, `baseline`, `generate` et `h1 quest --seed` produisent
désormais des mondes 4D, sauf `--dimension 3`. Le protocole homing-reminder v1
reste figé en 3D. Aucun mode stabilisé n'est défini en 4D : stabiliser up ne
fixerait pas le repère, et le choix d'une convention serait une hypothèse
nouvelle à préenregistrer.

**Densité de landmarks (2026-10-06).** Avec un landmark distinct par salle,
reconnaître le départ suffit à rentrer : les quêtes XS mesurent surtout la
mémoire de ce landmark, pas la géométrie. Les modes `sparse` (départ + 20 %
des salles) et `start-only` (départ seul) rendent les autres salles
indiscernables, pour que la localisation passe par l'odométrie. Le départ
garde son landmark dans tous les modes, à la demande : le retour reste
déclarable par reconnaissance, mais le chemin et le rappel des coffres
deviennent géométriques.

**Transport : `IncompleteRead` rejouable (2026-10-06).** Une réponse HTTP
coupée pendant la lecture n'a jamais été reçue : la redemander n'est pas un
rééchantillonnage. Elle rejoint SSLEOFError, ConnectionResetError et
TimeoutError dans les deux retries de transport. Les quatre épisodes de la
variante gpt-6-luna interrompus ainsi restent tels quels.

**Prompt de quête v2 (2026-10-08).** La phrase « Intermediate reasoning is not
retained. » est retirée ; le scratchpad est décrit seulement comme la mémoire
persistante entre les tours. Elle n'apportait rien au jeu et, lue hors
contexte, pouvait passer pour une demande de recopier le raisonnement du modèle
dans sa sortie : Claude Opus 5.5 refusait le format (`reasoning_extraction`),
et en refusait encore environ 20 % des appels avec l'énoncé d'objectif
([none-m-v1](none-m-v1-opus-results.md)). `h1 quest` utilise v2 par défaut ;
la version est enregistrée dans le manifeste (`prompt_version`) et vérifiée au
rejeu. Tous les runs antérieurs restent en v1 et se rejouent à l'identique
(173 épisodes vérifiés) ; homing-reminder v1 reste figé en v1. Les résultats
v1 et v2 ne sont comparables que descriptivement.

**Prompt de quête v3 (2026-10-09).** Anthropic a répondu au
[signalement](anthropic-refusal-report.md) : la catégorie `reasoning_extraction`
se déclenche quand un prompt demande au modèle de rendre son raisonnement,
textuellement ou dans un format fixe (un « scratchpad », une section
`<thinking>`, un champ de trace dans une sortie structurée), et non à cause du
contenu du labyrinthe. Leur recommandation : demander un bref résumé des faits
de navigation utiles plutôt qu'un scratchpad ouvert. En v3, le champ libre
s'appelle `navigation_notes`, le prompt le décrit comme « a brief summary of
navigation facts: your position and orientation relative to your initial
frame, known chambers and their connections, and quest progress », et le mot
« scratchpad » disparaît du prompt, du schéma et du contexte envoyé. La mémoire
interne, sa limite et son traitement par le runner ne changent pas. `h1 quest`
utilise v3 par défaut ; v1 et v2 restent rejouables à l'identique (174
épisodes vérifiés). Les résultats v3 ne sont comparables aux précédents que
descriptivement : la consigne de concision peut changer ce que le modèle garde
en mémoire.

**Odométrie qualitative (2026-10-09).** Troisième mode d'odométrie,
`--odometry qualitative`, entre `exact` et `topology-only` : chaque rotation
reste rapportée exactement, mais chaque portion droite est rendue « a short
distance » (1 ou 2 unités), « some distance » (3 ou 4) ou « a long distance »
(5 et plus). La règle est annoncée telle quelle dans le prompt : le modèle
n'est jamais trompé, il reçoit une information exacte mais grossière. Les
couloirs générés sont très sinueux : sur 30 mondes M, 91 % des portions droites
font 1 unité, 8 % en font 2 et 1 % en font 3 ou plus. Le flou porte donc
surtout sur « short » (1 ou 2), environ une portion sur douze, et rend la
position à l'estime ambiguë dans une part notable des traversées. La baseline
à carte exacte exige toujours l'odométrie exacte.

**Disposition étirée (2026-10-09).** Pour que l'odométrie qualitative ait du
sens et que le labyrinthe soit moins dense à nombre de salles égal, le
générateur accepte `--layout stretched` : couloirs plus longs et plus droits,
moins de twists par case, boîte plus grande. Le paramètre de droiture ne
consomme aucun tirage quand il vaut 0, si bien que tous les mondes `compact`
existants restent identiques. Calibration et chiffres dans
[generator.md](generator.md#disposition---layout).

**Quête dispersée et coffres anonymes (2026-10-13).** Sans repère ni
odométrie, Claude Opus 5.5 s'appuyait encore sur les coffres numérotés, seuls
repères fiables de sa carte (voir [topo-none-xl-v1](topo-none-xl-v1-opus-results.md)).
Deux options de construction les neutralisent sans rien dissimuler :
`--quest scattered` (clés posées loin de leurs coffres, coffres ouverts dans
n'importe quel ordre) et `--chest-labels unlabeled` (coffres sans numéro,
identifiés en essayant une clé). Le prompt décrit chaque règle telle qu'elle
s'applique ; le refus d'ouvrir sans la bonne clé est le message d'erreur
existant. Les valeurs par défaut laissent tout l'existant identique (181
épisodes rejoués, mondes figés inchangés).

**Reprise des épisodes interrompus et lancement détaché (2026-10-15).** Les
appels sont sans état : la requête suivante d'un épisode est entièrement
déterminée par son journal. `h1 quest-resume --source-run <épisode>` reconstruit
l'état exact par rejeu, puis continue dans un **nouveau** répertoire avec le
même monde, le même prompt, la même mémoire et les mêmes réglages de modèle
(refus sinon). Le manifeste enregistre la lignée (`continuation.kind =
"resume"`, hash du manifeste et du journal parents, nombre d'actions héritées,
code source du parent) ; le rejeu du répertoire repris revérifie tout le
parent. Un épisode coupé par une panne d'infrastructure n'est donc plus
relancé de zéro. `scripts/detach.sh` lance un run dans sa propre session, pour
qu'il survive à la fermeture de la session qui l'a lancé (cause de la perte
de l'épisode `hard-xl-v1-sol-s7300-retry1`).

**Prompt de quête v4 (2026-10-15), défaut de `h1 quest`.** Mêmes règles que v3,
deux changements de forme visant le coût :
- **notes par entrées** : les notes sont des entrées nommées, rendues au
  modèle comme un objet JSON. Chaque réponse contient `notes_update` avec
  `set` (entrées créées ou remplacées) et `delete` (clés supprimées) ; les
  autres entrées sont conservées. Le modèle ne réécrit plus toutes ses notes à
  chaque action : sur les épisodes XL d'Opus et de sol, cette réécriture
  représentait environ 40 % des tokens de sortie, eux-mêmes 70 à 75 % du coût ;
- **contexte compact** : l'observation courante et les 4 dernières
  interactions sont envoyées sans champs constants ni répétés (`done`,
  `outcome`, inventaire dupliqué, récit nul en Topology-Only), les sorties sous
  la forme `{"1": "back", …}`, en JSON sans espaces. Sur les épisodes XL en
  Topology-Only, la partie hors notes du message passe de ~2 170 à ~980
  caractères (−55 %).

Le schéma de réponse reste compatible avec les sorties structurées strictes.
La limite des notes porte sur leur forme sérialisée. Les versions v1 à v3
restent rejouables (183 épisodes vérifiés). La mémoire change d'interface :
les résultats v4 ne se comparent aux précédents que descriptivement.
