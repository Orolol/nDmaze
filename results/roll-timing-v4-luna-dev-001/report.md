# V4 — diagnostic de placement temporel du roll

Conclusion : `development_only_no_confirmatory_inference`.
Ce diagnostic ne valide pas H1 Global-up / Full-24, même si son propre critère est positif.

Réponses : 6/6.
Modèle(s) : openai/gpt-5.6-luna

Principal : pose complète exacte, roll-late − roll-early, à 24 unités de déplacement.

| Condition | Longueur | Réponses | Pose exacte | Orientation exacte | Position exacte | Valide |
|---|---:|---:|---:|---:|---:|---:|
| no-roll | 24 | 2 | 50.0% | 50.0% | 50.0% | 100.0% |
| roll-early | 24 | 2 | 100.0% | 100.0% | 100.0% | 100.0% |
| roll-late | 24 | 2 | 100.0% | 100.0% | 100.0% | 100.0% |

| Contraste | Métrique | Principal | Seeds | Écart | IC95 % | p unilatéral |
|---|---|---|---:|---:|---|---:|
| roll_timing_pose (L=24) | pose_exact | True | 2 | 0.0% | [0.0%, 0.0%] | 1.000000 |
| roll_timing_orientation (L=24) | orientation_exact | False | 2 | 0.0% | [0.0%, 0.0%] | 1.000000 |
| roll_timing_position (L=24) | position_exact | False | 2 | 0.0% | [0.0%, 0.0%] | 1.000000 |
| no_roll_minus_early (L=24) | pose_exact | False | 2 | -50.0% | [-100.0%, 0.0%] | 1.000000 |
| no_roll_minus_late (L=24) | pose_exact | False | 2 | -50.0% | [-100.0%, 0.0%] | 1.000000 |

Répétitions moyennées par seed ; bootstrap et permutations appariées par seed.
Early vs late matches cells, full endpoint pose, signed roll, translation sequence and primitive count; yaw/pitch words and text/token lengths need not match. Tests one roll, not repeated twists. No Global-up or frame stabilization.
Exploratory, uncorrected; no H1 verdict from this diagnostic.

Coût des réponses reçues : 0.007557599999999999 USD.
