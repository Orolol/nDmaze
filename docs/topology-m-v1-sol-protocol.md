# Taille M en Topology-Only, avec et sans landmarks, `gpt-6.1-sol` — `topology-m-v1`

Fixé le 2026-10-08 avant tout appel. **Descriptif** : 4 épisodes, aucun test.

## Question

En odométrie exacte, `gpt-6.1-sol` réussit toutes les quêtes jusqu'en XL en
intégrant son mouvement dans une carte 4D ([sizes-v1](sizes-v1-sol-results.md)).
Que devient-il quand le récit des traversées disparaît ? En Topology-Only,
après chaque déplacement, il ne voit que la nouvelle salle : landmark,
sorties en directions locales, objets. Ni la longueur du couloir ni ses
rotations ne sont rapportées ; seule la sortie empruntée est garantie être
derrière lui. Les noms de sorties d'une salle dépendent de l'orientation
d'arrivée : sans odométrie, une même sortie ne se reconnaît pas d'une visite à
l'autre.

## Plan

- Taille **M** (24 salles, 4 coffres, 10 boucles, budget de 200 actions,
  scratchpad de 9 600 caractères), Z⁴, `full-192`.
- Mondes **7100 et 7101**, ceux de sizes-v1 : chaque épisode est apparié avec
  l'épisode en odométrie exacte du même monde et du même mode de landmarks.
- Modes de landmarks : **`all`** et **`start-only`**. En `start-only`, les
  salles à coffre restent reconnaissables par leur coffre numéroté, ce qui
  fait cinq salles identifiables sur 24 (départ et 4 coffres).
- Odométrie **`topology-only`**. Le prompt 4D de ce mode dit explicitement que
  ni les rotations ni les longueurs des passages ne sont rapportées (la
  formulation du mode exact, « every such rotation is reported », y était
  fausse et a été corrigée avant les appels ; le prompt exact est inchangé).
- `openai/gpt-6.1-sol` via OpenRouter, fournisseur OpenAI unique, effort
  `high`, plafond combiné 4096 tokens, `--transport-retries 2` (pannes de
  transport, `IncompleteRead` et réponses `failed` sans sortie), 4 épisodes en
  parallèle.

La sélection des mondes a été faite par la baseline à carte exacte, qui exige
l'odométrie exacte : elle garantit que les quêtes sont solubles, pas qu'elles
le sont en Topology-Only. Il n'y a pas de baseline dans ce mode.

## Budget

Crédit au moment du protocole : **11,60 USD**. Les épisodes M en odométrie
exacte ont coûté de 0,76 à 1,51 USD ; un épisode qui épuise ses 200 actions
coûterait environ 3 USD. Plafond : **9,00 USD** de baisse du solde, relevé
chaque minute ; au-delà, les épisodes en cours sont interrompus et signalés.

## Ce qui est rapporté

Par épisode : issue, coffres ouverts, artefact, actions, HomingSPL,
RecallSPL, actions invalides, réponses tronquées, taille du scratchpad, et la
comparaison avec l'épisode exact du même monde. Une lecture des notes finales
indique comment le modèle se repère sans odométrie.
