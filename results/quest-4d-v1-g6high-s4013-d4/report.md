# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-nd-v1-s4013",
    "renderer_version": "exact-en-nd-v1",
    "orientation": "full-192",
    "odometry": "exact",
    "aliasing": "low",
    "step_budget": 80,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 44,
    "moves": 40,
    "travelled_units": 144,
    "invalid_action_rate": 0.022727272727272728,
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
        2,
        2,
        3,
        3,
        4,
        5,
        6,
        6,
        8,
        8
      ],
      "mean": 3.8461538461538463,
      "max": 8
    },
    "recall": {
      "eligible_events": 2,
      "active_events": 0,
      "recall_success": 0.5,
      "recall_spl": 0.18421052631578946,
      "micro_path_ratio": 0.35714285714285715,
      "events": [
        {
          "chest": 1,
          "acquired_step": 11,
          "shortest": 7,
          "observed_oracle_shortest": 6,
          "action_budget": 22,
          "travelled": 19,
          "actions": 20,
          "success": true,
          "end_reason": "opened",
          "spl": 0.3684210526315789
        },
        {
          "chest": 2,
          "acquired_step": 31,
          "shortest": 3,
          "observed_oracle_shortest": 3,
          "action_budget": 10,
          "travelled": 9,
          "actions": 10,
          "success": false,
          "end_reason": "budget_expired",
          "spl": 0.0
        }
      ]
    }
  },
  "model_response_errors": 1,
  "calls": 44,
  "complete": true,
  "resolved_models": [
    "openai/gpt-6-luna"
  ],
  "homing_diagnostics": {
    "artifact_acquired": true,
    "reached_home_after_artifact": true,
    "home_observation_steps": [
      43,
      44
    ],
    "home_decision_opportunities": 1,
    "missed_home_declarations": 0,
    "declaration_success": true,
    "wrong_declaration": false,
    "interpretation": "Occupancy and actions only; no claim about internal pose or recognition"
  },
  "phase_complete": true,
  "stop_reason": "success",
  "input_tokens": 80553,
  "output_tokens": 32642,
  "reasoning_tokens": 24082,
  "cost_usd": 0.026343725
}
