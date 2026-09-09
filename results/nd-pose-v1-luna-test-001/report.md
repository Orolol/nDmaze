# Sondes de dimension — Z³ contre Z⁴

Conclusion : `dimension_effect_not_established`.
Ce diagnostic ne valide pas H1 Global-up / Full-24, même si son propre critère est positif.

Réponses : 400/400.
Modèle(s) : openai/gpt-5.6-luna

Principal : pose complète exacte, d3 − d4, à 24 unités de déplacement.

| Condition | Longueur | Réponses | Pose exacte | Orientation exacte | Position exacte | Valide | Rotations | Twists |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| d3 | 24 | 200 | 53.5% | 62.0% | 54.0% | 96.5% | 20.7 | 8.3 |
| d4 | 24 | 200 | 55.0% | 72.5% | 55.5% | 96.5% | 20.7 | 8.3 |

| Contraste | Métrique | Principal | Seeds | Écart | IC95 % | p unilatéral |
|---|---|---|---:|---:|---|---:|
| dimension_pose (L=24) | pose_exact | True | 100 | -1.5% | [-11.5%, 8.5%] | 0.649635 |
| dimension_orientation (L=24) | orientation_exact | False | 100 | -10.5% | [-20.5%, -0.5%] | 0.985201 |
| dimension_position (L=24) | position_exact | False | 100 | -1.5% | [-11.5%, 8.5%] | 0.652435 |

Répétitions moyennées par seed ; bootstrap et permutations appariées par seed.
Arms share bend and twist steps per seed but not the specific axes; a blocked straight cell forces an extra bend, counted per case. The 3D arm uses the generic renderer, so it is not directly comparable to the yaw/pitch/roll pilots v1-v5. 4D axis names ana/kata are defined only by the prompt.
Exploratory, uncorrected; no H1 verdict from this diagnostic.

Coût des réponses reçues : 0.9541615999999999 USD.
