# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-v1-s5004",
    "renderer_version": "exact-en-v1",
    "orientation": "full-24",
    "odometry": "exact",
    "aliasing": "low",
    "step_budget": 80,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 58,
    "moves": 54,
    "travelled_units": 178,
    "invalid_action_rate": 0.017241379310344827,
    "done": true,
    "outcome": "success",
    "quest_completion": 1.0,
    "homing_spl": 1.0,
    "homing_shortest": 1,
    "homing_travelled": 1,
    "corridors": {
      "unit_lengths": [
        1,
        1,
        1,
        1,
        1,
        2,
        2,
        4,
        5,
        5,
        6,
        7,
        7
      ],
      "mean": 3.3076923076923075,
      "max": 7
    },
    "recall": {
      "eligible_events": 2,
      "active_events": 0,
      "recall_success": 0.5,
      "recall_spl": 0.3333333333333333,
      "micro_path_ratio": 0.46153846153846156,
      "events": [
        {
          "chest": 1,
          "acquired_step": 20,
          "shortest": 4,
          "observed_oracle_shortest": 4,
          "action_budget": 13,
          "travelled": 6,
          "actions": 7,
          "success": true,
          "end_reason": "opened",
          "spl": 0.6666666666666666
        },
        {
          "chest": 2,
          "acquired_step": 27,
          "shortest": 2,
          "observed_oracle_shortest": 2,
          "action_budget": 7,
          "travelled": 7,
          "actions": 7,
          "success": false,
          "end_reason": "budget_expired",
          "spl": 0.0
        }
      ]
    }
  },
  "model_response_errors": 1,
  "calls": 58,
  "complete": true,
  "resolved_models": [
    "openai/gpt-6-luna"
  ],
  "homing_diagnostics": {
    "artifact_acquired": true,
    "reached_home_after_artifact": true,
    "home_observation_steps": [
      57,
      58
    ],
    "home_decision_opportunities": 1,
    "missed_home_declarations": 0,
    "declaration_success": true,
    "wrong_declaration": false,
    "interpretation": "Occupancy and actions only; no claim about internal pose or recognition"
  },
  "phase_complete": true,
  "stop_reason": "success",
  "input_tokens": 92944,
  "output_tokens": 45157,
  "reasoning_tokens": 33653,
  "cost_usd": 0.03415325
}
