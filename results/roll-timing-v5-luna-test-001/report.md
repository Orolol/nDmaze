# V4 — diagnostic de placement temporel du roll

Conclusion : `roll_timing_effect_not_established`.
Ce diagnostic ne valide pas H1 Global-up / Full-24, même si son propre critère est positif.

Réponses : 600/600.
Modèle(s) : openai/gpt-5.6-luna

Principal : pose complète exacte, roll-late − roll-early, à 24 unités de déplacement.

| Condition | Longueur | Réponses | Pose exacte | Orientation exacte | Position exacte | Valide |
|---|---:|---:|---:|---:|---:|---:|
| no-roll | 24 | 200 | 64.0% | 79.0% | 66.0% | 99.5% |
| roll-early | 24 | 200 | 59.0% | 76.5% | 60.0% | 100.0% |
| roll-late | 24 | 200 | 53.0% | 71.0% | 59.0% | 99.5% |

| Contraste | Métrique | Principal | Seeds | Écart | IC95 % | p unilatéral |
|---|---|---|---:|---:|---|---:|
| roll_timing_pose (L=24) | pose_exact | True | 100 | -6.0% | [-16.0%, 3.5%] | 0.900910 |
| roll_timing_orientation (L=24) | orientation_exact | False | 100 | -5.5% | [-14.0%, 3.0%] | 0.913709 |
| roll_timing_position (L=24) | position_exact | False | 100 | -1.0% | [-10.5%, 8.0%] | 0.626237 |
| no_roll_minus_early (L=24) | pose_exact | False | 100 | 5.0% | [-4.0%, 14.5%] | 0.178282 |
| no_roll_minus_late (L=24) | pose_exact | False | 100 | 11.0% | [1.0%, 21.0%] | 0.023798 |

Répétitions moyennées par seed ; bootstrap et permutations appariées par seed.
Early vs late matches cells, full endpoint pose, signed roll, translation sequence and primitive count; yaw/pitch words and text/token lengths need not match. Tests one roll, not repeated twists. No Global-up or frame stabilization.
Exploratory, uncorrected; no H1 verdict from this diagnostic.

Coût des réponses reçues : 0.9427368 USD.
