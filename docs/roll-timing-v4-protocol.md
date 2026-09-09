# V4 — diagnostic de placement du roll, distinct de H1 historique

Fixé avant les appels Luna v4. Les v1/v2/v3 restent séparées, leurs critères et
résultats ne sont pas modifiés. Ce diagnostic répond à la revue de l'ablation,
pas à une recherche itérative d'une configuration donnant H1 positive.

## Pourquoi revoir la comparaison

Global-up ne signifie pas simplement « mêmes mouvements sans twists » : sa
stabilisation produit des rolls correcteurs. Dans v3, les nombres moyens de
quarts de tour par traversée sont 1,9375 en Global-up contre 1,78125 en Full-24.
La comparaison combine donc espace des orientations, stabilisation et nombre
d'opérations. Les épisodes v3 présentent aussi une forte persistance d'erreurs.

On retire Global-up de ce diagnostic. Tous ses bras utilisent **Full-24 sans
stabilisation**, même prompt générique et mêmes conventions. On revient à des
sondes indépendantes en un appel pour isoler le placement d'un roll, sans mélange
avec l'accumulation d'erreurs entre tours. Les niveaux de performance v3/v4 ne
sont donc pas directement comparables.

## Intervention et témoins

Chaque seed produit le même couloir auto-évitant sur Z³ de **24 unités** pour
les trois bras. On réutilise le générateur de géométrie de sondes v1, en supprimant
tous ses anciens twists. Le premier coude vient après la première unité ; les
trois premiers segments sont orthogonaux. Le signe du roll est tiré par seed,
indépendamment de la géométrie, identique entre les deux bras qui en comportent un.

| Bras | Twist | Règle d'orientation |
|---|---|---|
| roll-early | un quart de tour après la première unité, avant le premier coude | Full-24 |
| roll-late | le même quart de tour après le dernier déplacement | Full-24 |
| no-roll | aucun twist | Full-24, sans stabilisation |

La comparaison principale **late − early** conserve exactement :

- cellules parcourues et position initiale ;
- orientation initiale et **pose finale complète attendue** ;
- nombre de rotations, un unique roll et son signe ;
- nombre total de primitives rendues et séquence de distances forward.

Les mots yaw/pitch et leur sens changent lorsque le roll précède les coudes :
c'est l'effet de référentiel étudié. La longueur en caractères et en tokens n'est
pas artificiellement égalisée et sera rapportée. Le témoin no-roll a une primitive
de moins : il n'est **pas** un témoin à longueur égale et reste secondaire.

### Justification géométrique

Un coude de 90° transporte le repère par la rotation minimale qui envoie la
tangente entrante vers la sortante. Transporter un roll autour de la tangente
avant ce coude revient à appliquer le même roll autour de la tangente sortante
après le coude. Les chemins sont sans demi-tour interne (auto-évitants) ; leur
départ déterministe est identique dans les deux bras. On peut donc repousser
l'unique roll jusqu'à la fin sans changer la pose d'arrivée. Le renderer **dérive
à nouveau** les primitives de chaque géométrie twistée : on ne déplace pas une
phrase dans un texte dont on conserverait incorrectement les autres rotations.

Le renderer compactant ne crée pas de différence parasite de distance : le twist
early est à une frontière de coude, pas au milieu d'un segment droit. Le texte
late est exactement le texte no-roll suivi du roll terminal.

Tests avant appels : ces égalités, référence d'intégration indépendante, les
24 orientations initiales sur des exemples de développement, parse/render,
absence de gold/condition/seed dans les requêtes, fidélité des reprises.

## Plan et critère

Test : seeds **40000..40015**, deux répétitions par bras, 16 × 2 × 3 =
**96 réponses**. Développement : seeds **300..301**, une répétition, **6 réponses**,
uniquement vérification technique. Contrôles exact et ignore-roll sans réseau
sur le plan de test. Aucun tri de seeds sur les scores, aucun arrêt anticipé.
Ordre de blocs seed/répétition randomisé, ordre des trois bras randomisé dans
chaque bloc. Quatre appels indépendants maximum en vol.

Principal : **pose complète exacte**, roll-late − roll-early à 24 unités. Le
choix pose complète est fait avant les réponses : le roll peut perturber la
translation intégrée même lorsque l'orientation finale est correcte. C'est un
nouvel estimand, pas un changement rétroactif du critère d'orientation de H1.

Les deux répétitions sont moyennées par seed avant bootstrap percentile 95 %
(10 000 rééchantillonnages) et permutation appariée des signes, unilatéral positif.
Signal pour ce diagnostic uniquement si test complet, modèle unique, au moins
16 seeds, IC inférieur > 0 et p ≤ 0,05. Même positif :
`roll_timing_effect_supported_not_original_H1`, jamais une validation H1.

Secondaires exploratoires non corrigés : late − early sur orientation et
position séparées ; no-roll − early et no-roll − late sur pose complète.
Pas de verdict tiré des secondaires. Un résultat nul ne démontre pas l'absence
d'effet, notamment avec un seul roll par parcours.

## API, mémoire et traçabilité

Luna `openai/gpt-5.6-luna` via OpenRouter, unique upstream OpenAI, sans fallback,
outils ou plugins. Effort `low`, plafond combiné raisonnement + sortie 4096 tokens,
température omise, timeout 120 s. API stateless, aucune mémoire entre sondes.
Conventions et prompt POSE_PROMPT v1 inchangés. Deux retries de transport au
maximum selon la règle existante, jamais de nouvelle réponse pour corriger une
réponse reçue. Coût reçu et tentatives sont rapportés.

OpenAI Docs a servi à vérifier le maintien du modèle et du
[cadre Responses](https://developers.openai.com/api/reference/cli/resources/responses/methods/create),
notamment le plafond commun sortie/raisonnement ; aucun changement d'adaptateur.

Manifeste avant appels avec stimuli/gold privés et empreintes du code. Journal
append-only des requêtes et réponses visibles, scores recalculables, audit en
lecture seule incluant reproduction du plan et invariants d'appariement.
Reprise uniquement dans un nouveau dossier, backend inchangé, réponses reçues
conservées. Les sources et rapports des protocoles antérieurs restent auditables.

## Limites et décision suivante

Ce test n'isole pas un effet neuronal de non-commutativité : il manipule le
placement temporel d'un roll et les descriptions égocentriques qui en découlent.
Il ne couvre ni twists répétés, ni bruit, ni place recognition, ni navigation.
Une différence pourrait aussi dépendre de la récence du roll ou du vocabulaire
yaw/pitch. Un résultat positif demanderait ensuite une réplication dédiée ; il
n'autorise pas à considérer le critère Global-up / Full-24 de la spec comme acquis.
Le générateur complet reste hors de cette étape.
