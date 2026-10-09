# Taille M sans aucun repère, Claude Opus 5.5 — résultats `none-m-v1`

Date : 2026-10-08. Descriptif ([protocole](none-m-v1-opus-protocol.md), fixé
avant les appels). Labyrinthes 4D de taille M, mode `none` (aucun landmark,
départ compris ; coffres invisibles une fois ouverts), odométrie exacte,
`claude-opus-5-5` à effort `high` avec l'énoncé d'objectif.

**Un succès, un échec, et l'échec est causé par des refus du modèle, pas par
la navigation.** Sur 7101, Opus 5.5 ouvre les 4 coffres et revient déclarer le
départ exactement, en se repérant uniquement par l'intégration de son
odométrie 4D. Sur 7100, 16 refus consécutifs ont fait sortir de sa mémoire le
seul récit d'un déplacement non encore intégré : le modèle a perdu son repère
et a déclaré un mauvais départ.

## Par monde

| Monde | Optimum omniscient | Baseline | Opus 5.5, `none` | sol, `start-only` | sol, `all` |
|---:|---:|---:|---|---|---|
| 7100 | 29 | 46 | **mauvais départ**, 116 actions dont 20 refus | succès, 84 | succès, 57 |
| 7101 | 24 | 29 | **succès**, 75 actions dont 18 refus, HomingSPL 1,0 | succès, 55 | succès, 59 |

Les épisodes `sol` sont ceux de [sizes-v1](sizes-v1-sol-results.md), sur les
mêmes mondes, avec plus de repères et sans énoncé d'objectif : la comparaison
est descriptive.

Les 4 coffres sont ouverts dans les deux épisodes. RecallSPL : 0,83 et 0,75.
Hors refus, aucune action invalide. Aucune réponse tronquée.

## Les refus en cours d'épisode

L'énoncé d'objectif a levé le refus systématique du premier appel, mais pas
tous les refus : **20 appels sur 116** (7100) et **18 sur 75** (7101) ont reçu
`stop_reason: refusal`, sans contenu. Chaque refus compte comme une action
invalide, sans déplacement. Le runner n'enregistrait pas encore la catégorie
du refus ; celui du premier appel, sans énoncé, était `reasoning_extraction`.

Sur 7100, le modèle se déplace à l'action 43 ; le récit exact de ce
déplacement arrive dans l'observation suivante. Les actions **44 à 59 sont 16
refus consécutifs**. La mémoire bornée ne retient que les 4 dernières
interactions : les refus ont chassé de la fenêtre le seul récit de ce
déplacement avant que le modèle ait pu l'intégrer dans ses notes. Sans aucun
repère pour se recaler, il ne peut plus retrouver son orientation. Ses notes
finales le disent : « Frame tracking LOST after step43 […] best HOME
candidate. Step116: declaring home here. »

Sur 7101, les refus sont dispersés (au plus 4 d'affilée, actions 61 à 65) et
n'ont pas fait perdre de récit non intégré.

## Comment Opus se repère sans repère

Les notes tiennent un repère global explicite (« Global frame = initial:
F=+x L=+y U=+z A=+w »), la règle de rotation, la position courante en
coordonnées 4D, et la signature du départ par ses directions de sortie
absolues (« HOME C0 at (0,0,0,0): bare chamber, exits global
+x,+y,-y,+w,-w »). Le retour est déclaré quand position et signature
coïncident : « Step74: arrived (0,0,0,0) with exits abs R,U,F,B matching
HOME. » C'est de la navigation à l'estime, sans aide extérieure.

## Coût

**7,964 USD** calculés au prix catalogue (4 et 20 USD par million de tokens),
pour 191 appels : 4,544 USD pour 7100, 3,420 USD pour 7101. Environ 4 100
tokens en entrée et 1 100 à 1 400 tokens en sortie par appel (réflexion
comprise). Plafond de 12 USD non atteint. Le solde Anthropic n'est pas lisible
depuis le runner.

## Suite

- Enregistrer la catégorie et l'explication de chaque refus (`stop_details`)
  dans les journaux, pour savoir quel classifieur se déclenche en cours
  d'épisode.
- Avec 17 à 24 % d'appels refusés, ce format n'est pas fiable sur Opus 5.5 :
  un épisode peut échouer pour une raison étrangère à la navigation. La
  question est à remonter à Anthropic avec des identifiants de requête, plutôt
  que de modifier le prompt jusqu'à ce que les refus disparaissent.
- Le même mode `none` sur `gpt-6.1-sol` donnerait une comparaison directe sans
  ce biais.

## Addendum : essai en prompt v2 (monde 7100)

Un épisode supplémentaire, mêmes réglages, prompt **v2** (phrase sur le
raisonnement intermédiaire retirée), selon l'[addendum du
protocole](none-m-v1-opus-protocol.md#addendum-du-2026-10-08--essai-en-prompt-v2).

**Les refus ne baissent pas, ils augmentent : 71 appels refusés sur 138
(51 %), tous dans la catégorie `reasoning_extraction`**, avec la même
explication que le premier refus. Ils sont regroupés : quelques-uns tôt
(actions 8 à 18), puis une série quasi continue de l'action 21 à l'action 76,
et des refus isolés ensuite. Le modèle ouvre pourtant les 4 coffres (RecallSPL
1,0), mais il a perdu son repère pendant la longue série de refus et déclare
un mauvais départ à l'action 138, sur une salle dont la structure de sorties
ressemble à celle du départ. Coût calculé : 4,336 USD.

Retirer la phrase ne suffit donc pas, et un seul épisode ne permet pas de
dire si v2 aggrave réellement la situation. Conformément à la règle fixée, la
formulation n'est pas modifiée davantage pour chercher à faire disparaître les
refus. Les identifiants de message des 71 refus sont dans
`results/none-m-v1-opus-v2-s7100/trials.jsonl` (`completion.response_id`).

## Addendum : essai en prompt v3 (monde 7100)

Un épisode supplémentaire, mêmes réglages, prompt **v3** (champ
`navigation_notes`, bref résumé de faits de navigation), suivant la
recommandation d'Anthropic en réponse au [signalement](anthropic-refusal-report.md),
selon l'[addendum du protocole](none-m-v1-opus-protocol.md#addendum-du-2026-10-09--essai-en-prompt-v3).

**Aucun refus sur 53 appels, et succès.** Opus 5.5 ouvre les 4 coffres
(RecallSPL 1,0) et revient déclarer le départ, sans aucun repère, avec un
retour optimal (HomingSPL 1,0), en **53 actions** : contre 29 pour l'optimum
omniscient, 46 pour la baseline, et sur le même monde 57 (`all`) et 84
(`start-only`) pour `gpt-6.1-sol`. Aucune action invalide. Notes de 2 295
caractères au plus. Coût calculé : 2,487 USD.

Ses notes finales identifient le départ par sa position et la signature
absolue de ses sorties : « At HOME S=(0,0,0,0) after moving kata from C13;
orientation f=K,l=U,u=R,a=F. Observed exits fwd=K,back=A,up=R,down=L,ana=F
match home exits F,L,R,A,K. »

| Monde 7100, Opus 5.5, `none` | v1 | v2 | **v3** |
|---|---:|---:|---:|
| Appels refusés | 20 / 116 | 71 / 138 | **0 / 53** |
| Issue | mauvais départ | mauvais départ | **succès** |

Un seul épisode : la disparition des refus est à confirmer sur plus d'appels,
mais le format v3 est utilisable sur Opus 5.5. Les deux échecs précédents
s'expliquent par les refus, pas par la navigation.

Note technique : le manifeste de cet épisode n'enregistre pas le drapeau
`purpose_statement` (bug corrigé le même jour) ; le prompt complet stocké
dans le manifeste en fait foi et le rejeu le reconnaît.
