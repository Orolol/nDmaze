# H1 v3 — suivi multi-tours à mémoire bornée

Protocole fixé avant les appels Luna de développement et de test. Les v1/v2,
toutes deux négatives, restent séparées et inchangées. Aucun arrêt anticipé
sur les scores, aucune sélection du prompt sur les réponses de test.

## Plan

8 seeds nouvelles `30000..30007`, 4 bras par seed, 16 traversées par épisode,
une réponse par traversée : **512 réponses de test**. Développement : seed `200`,
64 réponses, uniquement vérification technique. Contrôle mécanique sur le plan
complet avant test. Ordre des épisodes randomisé, appels entrelacés, au maximum
4 épisodes en vol ; chaque épisode reste strictement séquentiel.

Chaque seed tire une des deux fixtures, une rotation rigide parmi les 24 du cube,
et les signes des twists existants. La géométrie des dix salles et la route de
démonstration restent fixes (les actions open/declare_home sont supprimées).
Ces seeds échantillonnent embeddings et twists, **pas des topologies de maze
indépendantes**. Le parcours inclut des boucles, une excursion coudée 3D et sa
traversée inverse. Aucun futur trajet n'est révélé au modèle, y compris le retour
final à l'origine. La route n'est jamais adaptée aux réponses.

| Orientation | Historique | Notes persistantes |
|---|---|---|
| Global-up | 4 interactions précédentes | 4000 caractères maximum |
| Full-24 | 4 interactions précédentes | 4000 caractères maximum |
| Global-up | toutes les interactions précédentes | 4000 caractères maximum |
| Full-24 | toutes les interactions précédentes | 4000 caractères maximum |

Les quatre bras d'une seed ont exactement les mêmes cellules parcourues.
Dans une orientation, les deux politiques de contexte reçoivent exactement les
mêmes mouvements. Entre orientations, les primitives locales diffèrent :
Global-up supprime les twists et rend explicitement ses rotations correctrices.
Comme en v1, un même prompt générique énonce seulement les conventions exactes,
sans divulgation des invariants Global-up. Il n'y a pas de nouveau prompt informé.

## Information et erreurs

Entrée : instructions, politique de contexte, mouvement courant, historique
autorisé et dernière version du scratchpad écrite par le modèle. L'historique
ne contient que les mouvements et estimations de pose précédents, **pas les
anciens scratchpads**, pas de vérité terrain ni de signal de correction.
Ni landmarks, ni sorties, ni identités de salles : ce pilote isole le suivi de
pose ; la reconnaissance de sorties après roll reste hors de ce test.

Sortie structurée : `position`, `forward`, `up`, `scratchpad`. Les notes sont
comptées en points de code Unicode (`len(str)`), pas en octets ni en tokens.
Réponse mal formée, frame invalide, sortie incomplète ou notes trop longues :
score nul sur ce tour, anciennes notes conservées, estimation historique nulle,
trajet avancé d'une traversée. Une mauvaise pose bien formée est conservée sans
correction. Aucune réponse reçue n'est resamplée. Le raisonnement caché n'est
jamais réinjecté ; requêtes API sans conversation ni previous_response_id.

Une pose tient facilement dans 4000 caractères : ce protocole impose une mémoire
bornée mais **ne teste pas la saturation de cette capacité**. L'historique complet
contrôle la possibilité de recalculer depuis le début ; ce n'est pas une garantie
que le modèle utilisera cette possibilité.

## Critère fixé

Principal : moyenne de l'orientation exacte aux tours **9 à 16**, puis différence
appariée **Global-up borné − Full-24 borné** par seed. La deuxième moitié est
choisie pour mesurer l'accumulation d'erreurs, sans faire dépendre tout le verdict
d'un unique endpoint. Les tours ne sont jamais traités comme observations
statistiquement indépendantes. Bootstrap 10 000 rééchantillonnages de seeds,
IC95 % percentile, permutation appariée des signes, unilatéral positif.

Signal H1 uniquement si run de test complet, modèle unique, au moins 8 seeds,
borne inférieure IC > 0 et p ≤ 0,05. Même positif, signal conditionnel à cette
famille fixe de fixtures, ce prompt générique et ce modèle. Ni preuve de SLAM,
ni de performance de quête, ni effet pur des twists (stabilisation confondue).

Secondaires exploratoires : orientation finale, orientation/position/pose sur
tous les tours, premier tour erroné, contraste d'orientation avec historique
complet, replay − borné dans chaque orientation, interaction entre ces deux
effets de contexte. Aucun de ces résultats ne remplace le critère principal.

## Exécution et audit

`openai/gpt-5.6-luna` via OpenRouter, seul upstream OpenAI, sans fallback ni
outils, effort `low`, plafond commun raisonnement + sortie de 4096 tokens par
tour, température omise, timeout 120 s. Deux retries maximum, uniquement pour
les erreurs de transport transitoires déjà définies dans `resilience.py`, avec
tentatives journalisées. Le coût reçu est rapporté ; d'éventuels appels sans
réponse peuvent avoir un coût inconnu.

La documentation officielle [Responses](https://developers.openai.com/api/reference/cli/resources/responses/methods/create)
confirme le rôle de `previous_response_id` et le plafond combiné. On conserve
l'adaptateur stateless existant : la mémoire contrôlée vient exclusivement du
contexte reconstruit localement.

Manifeste avant appels : tous stimuli et gold privés, paramètres, prompt,
schéma et empreintes du code. Journal : chaque requête exacte, réponse visible,
état de mémoire résultant, scores et usages. Audit en lecture seule : référence
d'intégration indépendante sur chaque préfixe, géométrie appariée, reconstruction
de tous les contextes depuis les seules réponses reçues, identifiants API uniques
et recalcul du rapport. Reprise après panne dans un nouveau dossier seulement,
à paramètres/code identiques, en conservant les réponses reçues et en reconstruisant
les notes et historiques propres à chaque épisode. Aucun rejeu d'un tour déjà reçu.
