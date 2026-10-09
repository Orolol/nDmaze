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

Le rejeu salle par salle montre que l'erreur date des **toutes premières
actions** :

| Action | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|---|
| Salle réelle | R0 (départ) | R1 | R27 | R15 | R1 | R27 | R15 | R1 | **R0** | R3 |
| Nom dans ses notes | **H** | B | C | D | E | F | G | I | **J** | K |

Le modèle fait deux tours et demi d'une petite boucle de trois salles (R1,
R27, R15) sans la détecter, alors que la suite des nombres de sorties se
répète (4, 2, 5, puis 4, 2, 5), et revient au départ à l'action 8, qu'il
baptise « J ». Il croit avoir parcouru une longue chaîne de neuf salles ; sa
carte est fausse à partir de là. K (R3), où il trouvera plus tard le dernier
coffre, est en réalité voisine directe du départ.

La quête aboutit malgré tout : les coffres numérotés restent des points
d'ancrage indépendants de sa carte. Après l'artefact, il cherche le chemin de
retour imaginaire (« Path home: K->J->I->G->F->E->D->C->B->H ») et passe
onze fois par le vrai départ, qu'il prend pour l'étape intermédiaire J
(« K left -> 5-exit room … = N or J »), sans jamais le déclarer.

C'est un échec de **fermeture de boucle** : sans orientation ni repère, il n'a
pas reconnu qu'il revenait dans des salles déjà vues. En XL, quatre salles ont
le même nombre de sorties que le départ (5). Ses notes contiennent aussi une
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

En M, la reconnaissance de graphe suffisait ; en XL, elle casse dès le début
sur une petite boucle non détectée près du départ, et l'erreur se propage à
toute la carte. Le point de rupture n'est pas la quête (6 coffres ouverts,
grâce aux coffres numérotés) mais la reconnaissance du départ. Un seul épisode, sur le monde XL le plus facile pour
la baseline : c'est une observation.
