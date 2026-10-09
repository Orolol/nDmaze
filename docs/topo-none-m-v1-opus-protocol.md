# M étiré, sans repère, Topology-Only, Claude Opus 5.5 — `topo-none-m-v1`

Fixé le 2026-10-09 avant l'appel. **Descriptif** : 1 épisode, aucun test.

## Question

Sur le même monde, Opus 5.5 a réussi avec des distances qualitatives
([hard-m-v1](hard-m-v1-opus-results.md)) en combinant estimation approchée et
reconnaissance de structure. Sans aucun récit de traversée (ni rotations ni
distances), et sans aucun repère, ne restent que la structure du graphe
(nombre de sorties, paires de sorties opposées, liaisons parcourues, retour
par la sortie arrière) et les coffres fermés. Réussit-il encore ?

## Plan

Identique à hard-m-v1 sauf l'odométrie : monde **7100**, taille **M**,
disposition `stretched`, landmarks `none`, odométrie **`topology-only`**,
`claude-opus-5-5` effort `high`, `max_tokens` 16 000, prompt v3 avec énoncé
d'objectif, budget de 200 actions, notes de 9 600 caractères.

## Budget

Plafond : **10 USD** de coût calculé. Répertoire `results/topo-none-m-v1-opus-s7100`.
