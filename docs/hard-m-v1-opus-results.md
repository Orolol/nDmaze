# M étiré, sans repère, odométrie qualitative, Claude Opus 5.5 — résultats `hard-m-v1`

Date : 2026-10-09. Descriptif, 1 épisode ([protocole](hard-m-v1-opus-protocol.md),
fixé avant l'appel). Monde 7100, taille M, disposition `stretched`, aucun
landmark, coffres invisibles une fois ouverts, rotations exactes mais
distances en catégories (court 1-2, moyen 3-4, long 5+),
`claude-opus-5-5` effort `high`, prompt v3 avec énoncé d'objectif.

**Succès en 64 actions, sans aucun refus.** Opus ouvre les 4 coffres
(RecallSPL 0,79) et revient déclarer le départ avec un retour optimal
(HomingSPL 1,0). Optimum omniscient : 23 actions ; baseline à carte exacte
(odométrie exacte) : 47. Aucune action invalide, notes de 2 446 caractères au
plus sur 9 600. Coût calculé : 3,068 USD pour 64 appels.

## Comment il s'en sort

**Positions approchées par le milieu des catégories.** Les notes gardent une
carte en coordonnées 4D, avec des déplacements estimés : « C3 (approx C1 +
x-3.5,z-5) », « C7 (approx C6 + x-3.5,y+1.5,z+6.5,w+3.5) » : 3,5 est le
milieu de « some distance » (3-4), 1,5 celui de « short » (1-2).

**Détection des boucles par la structure.** Il identifie des salles revisitées
(« LOOP: C10=C1, C11=C3, C12=C4, C13=C5 ») à partir des directions de sortie
et des liaisons connues, pas seulement des coordonnées.

**Il détecte sa propre dérive et change de stratégie.** À l'action 51 : «
WARNING: computed orientation no longer matches old map axes (tracking error
somewhere around C26-C29); identify chambers by exit counts/structure. » Il
s'appuie alors sur le nombre de sorties et la structure du graphe, et sur les
coffres encore fermés, seuls objets visibles.

**Retour par la structure, avec une incertitude assumée.** Notes finales : «
arrived at a bare chamber with 3 exits (forward, back, up) after a long winding
path. This matches H0 (bare, 3 exits: +x toward C1 via the winding path, -x,
+z). Declaring home now. If this declaration fails, return through back to C1
and take C1's other side exit. » La déclaration était juste ; la dernière
phrase montre qu'il n'en était pas certain.

## Lecture

Retirer l'exactitude des distances ne suffit pas à perdre Opus 5.5 en M : il
combine estimation approchée, reconnaissance de structure et objets visibles.
Ce qui l'a le plus aidé à se recaler semble être la structure du graphe (degré
des salles, sorties connues) et les coffres fermés. Un seul épisode : c'est une
observation, pas une mesure.

Leviers restants pour augmenter la difficulté : taille L ou XL dans les mêmes
conditions, Topology-Only sans repère, notes plus courtes ou moins
d'interactions retenues, coffres fermés non numérotés ou invisibles depuis
l'extérieur.
