# Taille M sans aucun repère, Claude Opus 5.5 — `none-m-v1`

Fixé le 2026-10-08 avant les appels de test. **Descriptif** : 2 épisodes,
aucun test.

## Question

Avec un landmark au départ seulement, `gpt-6.1-sol` réussit les quêtes M en
odométrie exacte comme en Topology-Only. Que devient la quête quand **aucune
salle n'est reconnaissable** : aucun landmark, départ compris, et chaque
coffre disparaît de l'observation une fois ouvert ? Le départ ne peut alors
être déclaré qu'en sachant, par l'odométrie, que l'on est revenu à sa
position.

## Plan

- Taille **M** (24 salles, 4 coffres, budget de 200 actions, scratchpad de
  9 600 caractères), Z⁴, `full-192`, odométrie **exacte**.
- Mode de landmarks **`none`** : mondes 7100 et 7101, même géométrie et même
  quête que dans sizes-v1 et topology-m-v1.
- Modèle **`claude-opus-5-5`** via l'API Anthropic (SDK officiel 1.12.1),
  effort **`high`**, réflexion adaptative (toujours active), `max_tokens`
  16 000 partagés entre réflexion et réponse, sortie JSON structurée sur le
  schéma d'action, aucun fallback de refus : un refus compte comme une action
  invalide et est signalé.
- **Énoncé d'objectif** en tête du prompt (`--purpose-statement`) : le premier
  appel sans cet énoncé a été refusé (`reasoning_extraction`), ce qui rend le
  format inutilisable sur ce modèle autrement. L'énoncé est exact : il dit que
  l'épisode est un benchmark de navigation et que le scratchpad contient les
  notes de jeu. Il n'a été essayé qu'une fois et il est enregistré dans chaque
  manifeste. Les runs `gpt` précédents n'avaient pas cet énoncé : la
  comparaison entre modèles est descriptive.
- 2 épisodes en parallèle.

## Budget

Les crédits Anthropic ne sont pas lisibles depuis le runner : le plafond porte
sur le coût calculé au prix catalogue (4 USD et 20 USD par million de tokens en
entrée et en sortie) à partir de l'usage renvoyé par l'API. Estimation : 2 à
7 USD par épisode. Plafond : **12 USD** de coût calculé cumulé, vérifié chaque
minute ; au-delà, les épisodes en cours sont interrompus et signalés.

## Ce qui est rapporté

Par épisode : issue, coffres ouverts, actions, rapport à la baseline et à
l'optimum omniscient, HomingSPL, RecallSPL, actions invalides, refus, réponses
tronquées, scratchpad, coût calculé ; et la comparaison avec les épisodes
`gpt-6.1-sol` des mêmes mondes dans les modes `all` et `start-only`.

## Addendum du 2026-10-08 : essai en prompt v2

Fixé avant l'appel. Un seul épisode supplémentaire, monde **7100**, mêmes
réglages (dont l'énoncé d'objectif), avec le prompt de quête **v2** (phrase sur
le raisonnement intermédiaire retirée, voir [décisions](decisions.md)). Seule
question : le taux de refus baisse-t-il ? La catégorie de chaque refus est
désormais journalisée. Plafond : 8 USD de coût calculé. Répertoire
`results/none-m-v1-opus-v2-s7100`.

## Addendum du 2026-10-09 : essai en prompt v3

Fixé avant l'appel, après la réponse d'Anthropic au
[signalement](anthropic-refusal-report.md). Un seul épisode, monde **7100**,
mêmes réglages (dont l'énoncé d'objectif, dans sa forme v3), prompt de quête
**v3** (champ `navigation_notes`, bref résumé de faits de navigation, voir
[décisions](decisions.md)). Question : les refus `reasoning_extraction`
disparaissent-ils ? Plafond : 8 USD de coût calculé. Répertoire
`results/none-m-v1-opus-v3-s7100`. S'il reste des refus, leurs identifiants
sont renvoyés à Anthropic, sans autre changement de formulation.
