# Taille M en Topology-Only, `gpt-6.1-sol` — résultats `topology-m-v1`

Date : 2026-10-08. Descriptif ([protocole](topology-m-v1-sol-protocol.md),
fixé avant les appels). Labyrinthes 4D de taille M (24 salles, 4 coffres,
budget de 200 actions), `gpt-6.1-sol` à effort `high`, **sans aucune
odométrie** : ni longueur ni rotation des passages ne sont rapportées.

**4 quêtes sur 4 réussies, y compris sans autre landmark que celui du
départ.** Tous les coffres sont ouverts et le départ est toujours déclaré au
bon endroit, sans action invalide ni réponse tronquée. Retirer l'odométrie
coûte de 2 à 36 actions par rapport au même monde en odométrie exacte, loin du
budget.

## Par monde, comparé à l'odométrie exacte

| Monde | Landmarks | Topology-Only | Odométrie exacte ([sizes-v1](sizes-v1-sol-results.md)) |
|---:|---|---|---|
| 7100 | tous | succès, 65 actions, HomingSPL 1,0 | succès, 57, HomingSPL 1,0 |
| 7101 | tous | succès, 79 actions, HomingSPL 1,0 | succès, 59, HomingSPL 1,0 |
| 7100 | départ seul | succès, 86 actions, HomingSPL 1,0 | succès, 84, HomingSPL 0,06 |
| 7101 | départ seul | succès, 91 actions, HomingSPL 0,33 | succès, 55, HomingSPL 1,0 |

RecallSPL moyen de 0,64 à 0,83 par épisode, contre 1,0 en odométrie exacte :
le retour vers un coffre déjà vu est moins direct, ce qui explique l'essentiel
des actions supplémentaires. Raisonnement : 158 à 287 tokens par appel, le
plus long sans landmarks.

## Comment le modèle se repère

Sans odométrie, le nom d'une sortie (« left », « ana »…) dépend de
l'orientation d'arrivée, inconnue. Seule la sortie d'arrivée est sûre :
derrière soi. Les notes montrent que le modèle construit malgré tout un
**graphe des salles** et les identifie par des **invariants indépendants de
l'orientation** :

- le **degré** d'une salle (nombre de sorties) ;
- les **paires de sorties opposées** : deux sorties opposées le restent sous
  toute rotation du repère, ce qui donne une signature de la salle ;
- les arêtes déjà parcourues, puisque revenir par la sortie arrière refait
  l'arête inverse ;
- les salles à coffre, reconnaissables à leur coffre numéroté.

Il distingue explicitement les identifications prouvées des provisoires, par
exemple (seed 7101, sans landmarks, action 61) : « PROOF: s56 BE=D, because BE
leads C4 and is bare degree4 with one opposite pair; among C4's complete
neighbors only D fits » et « BB/BC may alias Q/P respectively ». Il tient aussi
un journal chronologique complet du parcours. Le scratchpad monte jusqu'à
7 801 caractères sur 9 600, son usage le plus élevé de toutes les quêtes.

C'est de la localisation par reconnaissance de graphe, pas par intégration
géométrique : la 4D n'y intervient que par le nombre de directions possibles
et par la structure des sorties opposées.

## Coût

**5,708 USD** déclarés pour 321 appels. Solde OpenRouter : 11,603 USD avant,
5,980 USD après, soit 5,622 USD de baisse. Plafond de 9 USD non atteint.

| Épisode | Coût USD |
|---|---:|
| 7100, tous | 0,953 |
| 7101, tous | 0,973 |
| 7100, départ seul | 1,574 |
| 7101, départ seul | 2,209 |

## Limites et suite

Quatre épisodes, deux mondes : un comportement, pas un taux. Les salles à
coffre et le départ restent identifiables par leur contenu : 5 salles sur 24
en `start-only`. Un mode sans aucun repère, départ compris, et des salles à
coffre indiscernables une fois ouvertes rendraient la reconnaissance de graphe
nettement plus dure. Les tailles L et XL en Topology-Only, où le graphe à
démêler est plus grand et le scratchpad plus sollicité, sont l'autre levier.
