# Premier pilote H1 — gpt-5.6-luna

Date : 2026-09-08. **H1 n'est pas étayée par ce pilote.** Il s'agit de sondes
de composition de pose, pas d'une validation de la navigation libre à mémoire
bornée prévue par la spec complète.

## Résultat principal

108 réponses reçues : 12 seeds appariées × 3 longueurs × 3 conditions,
une répétition. Modèle `openai/gpt-5.6-luna`, fournisseur OpenAI via OpenRouter,
effort `low`, plafond de 4096 tokens générés, température omise, aucun outil.
Le [protocole](h1-protocol.md) fixe l'orientation finale exacte à 24 déplacements
comme critère principal.

| Condition, 24 déplacements | Orientation exacte | Position exacte | Pose complète |
|---|---:|---:|---:|
| Global-up | 9/12 (75 %) | 3/12 (25 %) | 2/12 (16,7 %) |
| Full-24 | 12/12 (100 %) | 8/12 (66,7 %) | 8/12 (66,7 %) |
| Transport-only, exploratoire | 5/12 (41,7 %) | 6/12 (50 %) | 4/12 (33,3 %) |

Contraste principal Global-up − Full-24 : **−25 points**, IC bootstrap par seed
à 95 % **[−50 ; 0] points**, p unilatéral dans le sens de H1 **1,000**.
Trois seeds favorisent Full-24 et neuf sont à égalité ; aucune ne favorise
Global-up. Le contraste observé est opposé à H1, sans démontrer pour autant
une supériorité générale de Full-24.

À 8 déplacements, l'orientation exacte est de 75 % en Global-up et 66,7 % en
Full-24 (p exploratoire 0,50). À 64 déplacements, elle est de 16,7 % et 33,3 %.
La pose complète est alors incorrecte dans les 12 essais de chacune de ces
deux conditions. Ces longueurs secondaires ne remplacent pas le critère principal.

Les 108 sorties sont valides ; aucune n'est tronquée. Le maximum observé est
2964 tokens générés, sous le plafond de 4096. Usage total : 84600 tokens
d'entrée, 153595 de sortie dont 149739 de raisonnement. **Coût H1 déclaré par
l'API pour les réponses reçues : 0,2034121 USD.** Il n'inclut pas les essais de
développement, les épisodes de navigation, ni un éventuel coût d'appels dont
aucune réponse n'a été reçue.

## Reprises et traçabilité

Deux erreurs de transport ont interrompu les appels, à 45 puis 70 réponses.
Des reprises explicites ont complété uniquement les essais manquants, dans de
nouveaux répertoires. Aucune réponse déjà reçue n'a été rejouée, supprimée ou
remplacée, correcte ou non. La dernière reprise réduit la concurrence de quatre
à deux appels sans modifier les paramètres de génération. Cette interruption
de la proximité temporelle des triplets est une limite du pilote.

Le rapport complet et recalculable est dans
[results/h1-luna-openrouter-003/report.md](../results/h1-luna-openrouter-003/report.md).
Le [manifeste final](../results/h1-luna-openrouter-003/manifest.json) référence
les manifests parents et les empreintes des données héritées ; les essais sont
dans [trials.jsonl](../results/h1-luna-openrouter-003/trials.jsonl).
Les répertoires `001` et `002` restent conservés comme runs incomplets : ils ne
doivent pas être ajoutés au run final, ce qui compterait les mêmes réponses deux fois.

L'audit final vérifie : 108 identifiants de réponse distincts, prompts envoyés
identiques aux stimuli prévus, intégration indépendante des trois vecteurs de
base pour chaque réponse attendue, scores recalculés depuis les sorties brutes,
et conservation exacte des lignes héritées. Les 74 tests automatisés passent.
L'intégrateur exact réussit tous les contrôles ; ce résultat mécanique n'est
jamais assimilé à une preuve sur un LLM.

L'identité enregistrée est un slug OpenRouter et un fournisseur vérifié, pas
une garantie de snapshot immuable du modèle sous-jacent. La clé OpenAI directe
n'ayant plus de crédit, le pilote utilise uniquement la clé OpenRouter ; aucune
clé n'est écrite dans les artefacts.

## Épisodes de navigation complémentaires

Ces essais utilisent `twisted-cube`, odométrie exacte, 80 actions maximum,
quatre interactions récentes et un scratchpad de 4000 caractères.

- [Full-24](../results/quest-luna-full24-smoke-001/report.md) : épisode terminé
  par épuisement du budget ; un coffre sur deux ouvert, RecallSPL 0,30,
  HomingSPL 0, actions invalides 2,5 %. Aucun dépassement mémoire ni sortie
  mal formée. Coût des réponses reçues : 0,04184405 USD.
- [Global-up](../results/quest-luna-globalup-smoke-001/report.md) : interruption
  réseau après 54 actions ; les deux coffres étaient ouverts, mais le homing
  n'était pas terminé. **Épisode incomplet, pas échec attribuable au modèle.**
  Coût des réponses reçues : 0,0290477 USD.

Ces deux épisodes ne constituent pas une comparaison statistique de navigation.

## Décision pour la suite

Ne pas engager le générateur complet sur la prémisse que H1 est déjà validée.
Le pilote montre une difficulté à long horizon, mais pas la pénalité spécifique
de Full-24 recherchée.

Avant un nouveau test, revoir l'ablation sur les seeds de développement :
Global-up ajoute des rolls correctifs et le prompt commun des sondes ne décrit
pas sa contrainte d'up global, contrairement au prompt du runner de quête.
Le contraste ne mesure donc pas à lui seul l'avantage informationnel de cette
contrainte. Tester explicitement cette distinction dans un protocole v2, puis
figer de nouvelles seeds et répétitions, est une prochaine étape raisonnable.
Elle ne modifierait pas rétrospectivement le verdict de ce pilote.

## Note a posteriori sur le témoin transport-only

Ajoutée le 2026-09-09 lors de la revue du dépôt, sans nouvel appel ni
modification des données. Cette observation était visible dans le rapport
mais n'avait pas été commentée.

À 24 déplacements, le témoin transport-only (transport libre du frame, aucun
twist) obtient 5/12 en orientation exacte contre 12/12 en Full-24, sur les
mêmes cellules : 0 seed en faveur du témoin, 7 contre, 5 à égalité. Selon le
test apparié du protocole, appliqué ici hors préenregistrement, p ≈ 0,008.
Retirer toutes les rotations de roll a donc dégradé la performance, ce
qu'aucune hypothèse du projet ne prédit.

Trois lectures restent possibles et ne sont pas départagées par ces données :
bruit d'échantillonnage à 12 seeds ; effet de format du texte, les trajectoires
transport-only étant plus courtes (18,6 rotations contre 27,1) avec des
segments droits plus longs ; interaction entre la présence de rolls et la
stratégie de calcul du modèle. Avec la chute de 28 points observée en v2
lorsqu'on explicite la règle Global-up, cela suggère que la sensibilité du
modèle à la formulation domine le facteur géométrique recherché. Cette note
est descriptive ; elle ne modifie pas le verdict du pilote.
