# H1 v3 — suivi multi-tours

Conclusion : `development_only_no_confirmatory_inference`.

Réponses : 64/64 ; épisodes complets : 4/4.
Modèle : openai/gpt-5.6-luna

Moyennes ci-dessous sur les épisodes complets uniquement.

| Condition | Épisodes | Orientation tours 9–16 | Orientation finale | Pose tous tours |
|---|---:|---:|---:|---:|
| global-up-bounded | 1 | 100.0% | 100.0% | 43.8% |
| global-up-replay | 1 | 75.0% | 0.0% | 75.0% |
| full-24-bounded | 1 | 0.0% | 0.0% | 50.0% |
| full-24-replay | 1 | 100.0% | 100.0% | 43.8% |

Principal : Global-up borné − Full-24 borné, orientation moyenne tours 9–16.
Écart 100.0%, IC95 % [100.0%, 100.0%], p unilatéral = 0.500000, n = 1 seeds.

Erreurs de réponse : 1, sorties incomplètes : 0.
Coût des réponses reçues : 0.03630705 USD.

Inférence conditionnelle aux variantes de rotation rigide et twists d'une géométrie/route fixe
de dix salles ; les tours ne sont pas des réplications indépendantes. Global-up et Full-24
ont le même prompt générique mais diffèrent aussi par la stabilisation canonique.
Mémoire bornée ne signifie pas capacité saturée : une pose compacte tient dans les notes.
Aucun résultat de ce pilote ne mesure navigation libre, RecallSPL, HomingSPL ou reconnaissance.
Les contrastes replay/mémoire et les autres métriques sont exploratoires, sans correction multiple.
