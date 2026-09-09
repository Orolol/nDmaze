# V4 — diagnostic de placement temporel du roll

Conclusion : `roll_timing_effect_not_established`.
Ce diagnostic ne valide pas H1 Global-up / Full-24, même si son propre critère est positif.

Réponses : 96/96.
Modèle(s) : openai/gpt-5.6-luna

Principal : pose complète exacte, roll-late − roll-early, à 24 unités de déplacement.

| Condition | Longueur | Réponses | Pose exacte | Orientation exacte | Position exacte | Valide |
|---|---:|---:|---:|---:|---:|---:|
| no-roll | 24 | 32 | 62.5% | 78.1% | 65.6% | 93.8% |
| roll-early | 24 | 32 | 65.6% | 78.1% | 68.8% | 100.0% |
| roll-late | 24 | 32 | 46.9% | 65.6% | 50.0% | 100.0% |

| Contraste | Métrique | Principal | Seeds | Écart | IC95 % | p unilatéral |
|---|---|---|---:|---:|---|---:|
| roll_timing_pose (L=24) | pose_exact | True | 16 | -18.8% | [-46.9%, 9.4%] | 0.931641 |
| roll_timing_orientation (L=24) | orientation_exact | False | 16 | -12.5% | [-31.2%, 6.2%] | 0.945312 |
| roll_timing_position (L=24) | position_exact | False | 16 | -18.8% | [-46.9%, 9.4%] | 0.931641 |
| no_roll_minus_early (L=24) | pose_exact | False | 16 | -3.1% | [-25.0%, 18.8%] | 0.705078 |
| no_roll_minus_late (L=24) | pose_exact | False | 16 | 15.6% | [-18.8%, 46.9%] | 0.232666 |

Répétitions moyennées par seed ; bootstrap et permutations appariées par seed.
Early vs late matches cells, full endpoint pose, signed roll, translation sequence and primitive count; yaw/pitch words and text/token lengths need not match. Tests one roll, not repeated twists. No Global-up or frame stabilization.
Exploratory, uncorrected; no H1 verdict from this diagnostic.

Coût des réponses reçues : 0.145618 USD.
