# Quête sur mondes générés — résultats descriptifs `quest-smoke-v1`

Date : 2026-09-09. Huit épisodes, quatre mondes générés, deux orientations,
`openai/gpt-5.6-luna` à effort `medium`, mémoire bornée (4 interactions,
scratchpad 4000 caractères). Le [protocole](quest-smoke-v1-protocol.md) a été
fixé avant les appels. **Aucune inférence** : ces épisodes servent à vérifier
le runner sur mondes générés et à observer les premiers comportements.

## Résultats par épisode

| Seed | Orientation | Issue | Actions | Coffres ouverts | Rappel : événements / SPL | Homing SPL | Actions invalides | Coût USD |
|---:|---|---|---:|---:|---|---:|---:|---:|
| 1001 | Full-24 | budget épuisé | 80 | 2/2 | 2 / 0,25 | 0 | 3,7 % | 0,056 |
| 1001 | Global-up | **succès** | 29 | 2/2 | 1 / 0 | 0,33 | 0 % | 0,023 |
| 1002 | Full-24 | mauvaise déclaration | 52 | 2/2 | 1 / 1,0 | 0 | 1,9 % | 0,036 |
| 1002 | Global-up | budget épuisé | 80 | 0/2 | 1 / 0 | null | 3,7 % | 0,056 |
| 1003 | Full-24 | mauvaise déclaration | 58 | 2/2 | 2 / 1,0 | 0 | 5,2 % | 0,044 |
| 1003 | Global-up | mauvaise déclaration | 76 | 2/2 | 2 / 0,5 | 0 | 0 % | 0,055 |
| 1005 | Full-24 | mauvaise déclaration | 61 | 2/2 | 2 / 0,75 | 0 | 1,6 % | 0,045 |
| 1005 | Global-up | mauvaise déclaration | 24 | 2/2 | 1 / 0,36 | 0 | 4,2 % | 0,017 |

Coût total des huit épisodes : **0,332 USD**. Aucune erreur de format,
aucune réponse tronquée, aucune interruption réseau. Scratchpad maximal
observé : 640 caractères sur 4 000 autorisés.

## Ce que l'on observe

**La quête elle-même est réussie, le retour échoue.** Sept épisodes sur huit
ouvrent les deux coffres et acquièrent l'artefact. Un seul déclare le départ
au bon endroit. Cinq déclarent dans une mauvaise salle, ce qui termine
l'épisode en échec.

**Les cinq mauvaises déclarations s'accompagnent d'une confusion du départ
dans les notes.** Dans chaque cas, ses notes finales nomment un
landmark de départ qui n'est pas celui de la salle initiale :

| Seed, orientation | Départ réel | Départ selon les notes finales |
|---|---|---|
| 1002, Full-24 | polished clay vase | rusted wooden bowl |
| 1003, Full-24 | woven glass screen | charred clay sundial (salle de Chest 1) |
| 1003, Global-up | woven glass screen | painted ceramic pillar |
| 1005, Full-24 | woven copper carving | striped copper bowl (salle de Chest 1) |
| 1005, Global-up | woven copper carving | painted iron bell |

Dans trois de ces épisodes, le landmark correct apparaissait dans les notes du
premier tour. Il a ensuite été remplacé : le modèle réécrit un scratchpad court
à chaque tour et le nom du départ dérive, parfois vers la salle du coffre
qu'il vient d'ouvrir. La capacité de 4 000 caractères n'est jamais utilisée à
plus de 16 %. L'épisode réussi (1001, Global-up) est celui où le landmark de
départ est resté stable du premier au dernier tour.

**Le rôle causal de la mémoire reste à tester.** Le rejeu montre que trois
épisodes échoués atteignent pourtant le vrai départ après l'artefact :
1001 Full-24 aux steps 76, 78 et 80 ; 1003 Full-24 aux steps 47, 49, 51, 53 et 55 ;
1003 Global-up au step 65. Ils ne déclarent pas correctement à ces occasions.
Cela étaye un problème de reconnaissance ou de déclaration, mais la pose estimée
par le modèle n'est pas mesurée séparément. On ne peut donc pas affirmer que la
mémoire est le premier facteur limitant, ni exclure des erreurs géométriques.

**Les événements de rappel fonctionnent sur les mondes générés.** Douze
événements éligibles sur huit épisodes, avec des SPL de 0 à 1. Le placement
heuristique de la quête produit bien des rencontres anticipées de coffres.

**Full-24 contre Global-up** : rien à conclure avec quatre seeds. Trois épisodes
n'ont pas de mauvaise déclaration : le succès et un budget épuisé en Global-up,
ainsi qu'un budget épuisé après l'artefact en Full-24 (1001).

## Implications pour la suite

1. Un protocole de navigation à mémoire bornée devrait mesurer séparément
   la reconnaissance du départ et le suivi de pose, par exemple avec une
   métrique « déclaration dans la bonne salle » et un contrôle où le landmark
   de départ est rappelé dans le prompt système.
2. Le prompt de quête pourrait rappeler explicitement de conserver le landmark
   de départ dans les notes. Ce serait une intervention à tester, pas un
   correctif silencieux : elle change la tâche.
3. Avec 0,02 à 0,06 USD par épisode à effort `medium`, un pilote de 16 seeds
   × 2 orientations × 2 répétitions coûterait environ 2,50 USD. Une simulation
   de puissance sur le taux de succès est nécessaire avant de le lancer ; à
   1/8 de succès observé, un tel pilote ne détecterait qu'un effet énorme.

## Artefacts

Un répertoire par épisode, `results/quest-smoke-v1-s<seed>-<orientation>/`,
avec le manifeste (monde généré complet, prompt, schéma, empreintes du code),
le journal de chaque appel et le rapport. Le monde est reproductible par
`python -m maze_bench.generate show --seed <seed>`.

Suite de cette étude descriptive : [homing-reminder v1](homing-reminder-v1-results.md)
teste désormais l'intervention de rappel du landmark initial sur de nouveaux
préfixes appariés. Ses résultats sont distincts de ces huit épisodes.
