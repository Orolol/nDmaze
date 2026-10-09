# M étiré, sans repère, Topology-Only, Claude Opus 5.5 — résultats `topo-none-m-v1`

Date : 2026-10-09. Descriptif, 1 épisode ([protocole](topo-none-m-v1-opus-protocol.md),
fixé avant l'appel). Même monde que [hard-m-v1](hard-m-v1-opus-results.md)
(7100, M, `stretched`, aucun landmark, coffres invisibles une fois ouverts),
mais **aucun récit de traversée** : ni rotations ni distances.

**Succès en 57 actions, sans refus ni action invalide** : moins qu'avec les
distances qualitatives (64). Les 4 coffres sont ouverts (Key 1 à l'action 25,
artefact à l'action 48), RecallSPL 0,67, retour en 8 actions pour un chemin
optimal de 2 (HomingSPL 0,25). Optimum omniscient : 23 ; baseline à carte
exacte, qui exige l'odométrie exacte : 47. Notes de 2 716 caractères au plus.
Coût calculé : 1,940 USD pour 57 appels.

## Comment il s'en sort

Il déclare d'emblée que son orientation n'est plus fiable (« rotations
unreported, frame tracking unreliable; rely on topology ») et construit un
**graphe** : chaque salle a une lettre, son nombre de sorties, ses liaisons et
ses coffres (« C (bare, 5 exits…) », « F … has CHEST 3 closed »). Il reconnaît
les salles revisitées par leur nombre de sorties et leurs liaisons (« M fwd ->
F again »).

Pour revenir, il s'appuie sur les **paires de sorties opposées**, la seule
relation entre sorties que les rotations inconnues ne changent pas : « C (5
exits; A and D are opposite exits of C) … at C take FORWARD (opposite of D)
-> A (4 exits). At A, … A's exit opposite B leads to S; S has 3 exits.
Declare_home at S. » La déclaration finale repose sur la structure : « arrived
at a bare chamber with 3 exits … This matches home S (3 exits, adjacent to A),
not B (1-exit dead end). »

## Lecture

Sans odométrie ni repère, la quête M reste à la portée d'Opus 5.5 : il
remplace l'intégration géométrique par une reconnaissance de graphe fondée sur
des invariants (degré, paires opposées, liaisons) et sur les coffres fermés.
Dans ce régime, la 4D n'intervient plus que par le nombre de directions
possibles et la structure des sorties opposées. Un seul épisode : c'est une
observation.

Ce qui reste pour le mettre en difficulté vise ces invariants et sa mémoire :
labyrinthes plus grands (davantage de salles de même degré), coffres non
numérotés ou invisibles tant qu'on n'a pas la clé, notes plus courtes, moins
d'interactions retenues.
