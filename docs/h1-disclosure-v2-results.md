# H1 v2 — résultat du contrôle d'information sur Global-up

Date : 2026-09-08. **H1 n'est toujours pas établie par ce pilote.** Expliciter
la règle Global-up ne résout pas le résultat négatif du premier pilote dans
cette formulation du prompt. Ce constat ne prouve ni l'absence générale d'un
effet du roll, ni une supériorité générale de Full-24.

## Résultats

128 réponses : 16 seeds inédites, deux répétitions, quatre conditions, à
24 déplacements. Modèle `openai/gpt-5.6-luna`, effort `low`, plafond 4096 tokens,
fournisseur OpenAI via OpenRouter. Deux appels simultanés. Le
[protocole](h1-disclosure-v2-protocol.md) a été fixé avant les appels ; ni les
prompts ni les critères n'ont été ajustés aux performances de développement.

| Orientation | Prompt générique | Règle explicitée |
|---|---:|---:|
| Global-up | 25/32 — 78,1 % | 16/32 — 50,0 % |
| Full-24 | 24/32 — 75,0 % | 21/32 — 65,6 % |

Valeurs : orientation finale exacte. Les deux répétitions sont moyennées par
seed avant l'inférence ; les 32 réponses par condition ne sont pas traitées
comme 32 seeds indépendantes.

Contraste principal, Global-up informé − Full-24 informé : **−15,625 points**,
IC bootstrap 95 % **[−40,625 ; +6,328] points**, p unilatéral **0,925781**.
Trois seeds favorisent Global-up, cinq Full-24 et huit sont à égalité.

Résultats secondaires exploratoires :

- Sans divulgation, Global-up − Full-24 vaut +3,125 points, IC95 %
  [−15,625 ; +21,875], p unilatéral 0,50.
- Dans Global-up, expliciter la règle est associé ici à −28,125 points
  d'orientation exacte, IC95 % [−50 ; −6,25]. Le test unilatéral prévu portait
  sur une **amélioration**, pas une dégradation : p=0,992188. Nous ne changeons
  pas le sens de ce test après observation des données.
- L'interaction entre orientation et divulgation vaut −18,75 points,
  IC95 % [−50 ; +12,5]. Elle ne démontre pas un effet différentiel robuste
  de la divulgation entre les deux orientations.
- La pose complète est exacte dans 25 % des cas en Global-up informé, contre
  59,375 % en Full-24 informé. Ces métriques restent secondaires.

Les contrastes secondaires ne sont pas corrigés pour comparaisons multiples.
Ils ne fondent pas le verdict H1 et ne permettent pas de conclure qu'une règle
explicite serait généralement nuisible. Le texte Global-up est plus long et
introduit une contrainte supplémentaire : information, longueur et formulation
ne sont pas séparées par ce pilote.

## Intégrité et coût

Les 128 réponses sont valides et complètes ; aucune n'est tronquée. Maximum
observé : 2543 tokens générés. Identifiants de réponse tous distincts, même slug
et même fournisseur sur tout le test. Les poses attendues ont été vérifiées
par une référence indépendante manipulant les trois vecteurs de base. Les
requêtes correspondent aux prompts gelés, et les scores se recalculent à
l'identique depuis les sorties brutes.

Le test compte **129 tentatives réseau pour 128 réponses**. Une coupure
`SSLEOFError` sur `s20011-l24-r0-global-up-informed` a nécessité une nouvelle
tentative, sans interrompre le run. La première tentative n'avait livré aucune
réponse. Les deux tentatives sont horodatées dans le journal ; aucune réponse
reçue n'a été rejouée. Le fournisseur n'a pas changé et aucun outil n'a été appelé.

Usage test : 95416 tokens d'entrée, 182056 de sortie dont 177502 de raisonnement.
Coût déclaré des réponses reçues : **0,2375504 USD** pour le test et
**0,0295548 USD** pour le développement, soit **0,2671052 USD** au total.
Un éventuel coût d'appels interrompus sans réponse n'est pas connu du journal.

Le développement a produit 16 réponses après une reprise explicite des sept
réponses manquantes d'un run interrompu à neuf réponses. Il reste séparé du
test. Le contrôle exact réussit les 128 cas, sans être assimilé à une mesure
sur un LLM. La suite automatisée compte 86 tests réussis après durcissement de
l'audit des rapports. Les résultats et le verdict v1 restent inchangés.

## Artefacts et reproduction

- [Rapport test détaillé](../results/h1-v2-luna-test-001/report.md).
- [Manifeste test](../results/h1-v2-luna-test-001/manifest.json) et
  [réponses visibles](../results/h1-v2-luna-test-001/trials.jsonl).
- [Développement](../results/h1-v2-luna-dev-002/report.md) et
  [contrôle exact](../results/h1-v2-exact-control-001/report.md).

```sh
python -m maze_bench.h1 analyze --output results/h1-v2-luna-test-001
python -m maze_bench.audit results/h1-v2-luna-test-001
python -m unittest discover -q
```

Le slug retourné n'est pas une garantie de snapshot immuable du modèle
sous-jacent. Les clés sont chargées depuis `.env` et exclues des artefacts.
Les répertoires de reprise du développement ne doivent pas être ajoutés au
répertoire final : leurs réponses y sont déjà héritées.

## Décision

Ne pas lancer le générateur complet en supposant H1 validée. Les données ne
soutiennent pas une pénalité spécifique et robuste de Full-24 dans ces sondes,
même lorsque les règles de chaque orientation sont explicites.

Éviter de multiplier les reformulations jusqu'à obtenir le signe attendu.
Une étape suivante plus directement liée à la spec serait un protocole de
micro-environnements **multi-tours**, à parcours apparié et mémoire bornée,
avec mesure séparée de la composition et de la redescription d'une salle après
roll. Il faudrait le figer sur de nouvelles seeds avant de mesurer les modèles.
Ce serait une nouvelle expérience, pas une réinterprétation positive de v1/v2.
