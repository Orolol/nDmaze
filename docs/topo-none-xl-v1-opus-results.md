# XL étiré, sans repère, Topology-Only, Claude Opus 5.5 — résultats `topo-none-xl-v1`

Date : 2026-10-09. Descriptif, 1 épisode ([protocole](topo-none-xl-v1-opus-protocol.md),
fixé avant l'appel). Monde 7300, taille XL (50 salles, 6 coffres, budget de
420 actions, notes de 20 000 caractères), disposition `stretched`, aucun
landmark, coffres invisibles une fois ouverts, aucun récit de traversée.

**Premier échec d'Opus 5.5 imputable à la navigation : budget de 420 actions
épuisé, artefact en main.** Le modèle ouvre les 6 coffres (Key 1 à l'action
18, artefact à l'action 345), mais ne revient pas déclarer le départ. Il
**passe 11 fois par la salle de départ** après l'artefact (actions 352 à 406)
sans la reconnaître. Aucun refus, aucune action invalide. Optimum omniscient :
40 actions ; baseline à carte exacte (odométrie exacte) : 68.

## Pourquoi il échoue

Il a construit, comme en M, un graphe de salles identifiées par leur nombre
de sorties, et noté un chemin de retour depuis le dernier coffre : « Path
home: K->J->I->G->F->E->D->C->B->H. Room sizes: J 5 exits, I 4, G 5, F 2, E 4,
D 5, C 2, B 4, H 5. » Or la salle de départ H est en réalité **voisine
directe** de K, par une boucle que son graphe n'avait pas identifiée. À
l'action 352, il entre dans H depuis K et la prend pour J, l'autre salle à
5 sorties attendue sur son chemin : « K left -> 5-exit room … = N or J ». Il
repasse ensuite par H à dix reprises en cherchant la longue chaîne
J-I-G-F-E-D-C-B-H, sans jamais la déclarer.

En XL, beaucoup de salles partagent le même degré (5 sorties pour H, J, N,
G, D…), et sans orientation ni repère, une boucle non détectée suffit à rendre
le départ indiscernable de ses sosies. Ses notes indiquent aussi une
hypothèse fausse, abandonnée ensuite : « rotations seem unreported but assume
none ».

## Coût et incident de plafond

**20,536 USD** calculés pour 420 appels, environ 0,05 USD par appel. Le
plafond fixé à 15 USD a été franchi à l'action 265 et détecté par le
garde-fou, mais l'arrêt n'a pas fonctionné : le signal d'interruption était
envoyé à un processus d'arrière-plan d'un shell non interactif, qui l'ignore.
Le dépassement est de **5,54 USD**. Le runner rétablit désormais lui-même
SIGINT et SIGTERM (vérifié sur un processus d'arrière-plan) ; l'épisode est
conservé tel quel, complet.

## Lecture

En M, la reconnaissance de graphe suffisait ; en XL, avec 50 salles dont
beaucoup de même degré, elle casse sur une boucle non détectée près du
départ. Le point de rupture n'est pas la quête (6 coffres ouverts) mais la
reconnaissance du départ. Un seul épisode, sur le monde XL le plus facile pour
la baseline : c'est une observation.
