# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-v1-s5014",
    "renderer_version": "exact-en-v1",
    "orientation": "full-24",
    "odometry": "exact",
    "aliasing": "low",
    "step_budget": 80,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 64,
    "moves": 60,
    "travelled_units": 267,
    "invalid_action_rate": 0.015625,
    "done": true,
    "outcome": "wrong_home",
    "quest_completion": 1.0,
    "homing_spl": 0.0,
    "homing_shortest": 1,
    "homing_travelled": 26,
    "corridors": {
      "unit_lengths": [
        1,
        1,
        2,
        2,
        3,
        4,
        4,
        5,
        5,
        6,
        7,
        7,
        7
      ],
      "mean": 4.153846153846154,
      "max": 7
    },
    "recall": {
      "eligible_events": 2,
      "active_events": 0,
      "recall_success": 0.5,
      "recall_spl": 0.20833333333333334,
      "micro_path_ratio": 0.38095238095238093,
      "events": [
        {
          "chest": 1,
          "acquired_step": 12,
          "shortest": 5,
          "observed_oracle_shortest": 4,
          "action_budget": 16,
          "travelled": 12,
          "actions": 13,
          "success": true,
          "end_reason": "opened",
          "spl": 0.4166666666666667
        },
        {
          "chest": 2,
          "acquired_step": 25,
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
  "calls": 64,
  "complete": true,
  "resolved_models": [
    "openai/gpt-6-luna"
  ],
  "homing_diagnostics": {
    "artifact_acquired": true,
    "reached_home_after_artifact": true,
    "home_observation_steps": [
      38,
      40,
      42,
      44,
      46,
      48,
      54,
      56,
      60,
      62
    ],
    "home_decision_opportunities": 10,
    "missed_home_declarations": 10,
    "declaration_success": false,
    "wrong_declaration": true,
    "interpretation": "Occupancy and actions only; no claim about internal pose or recognition"
  },
  "phase_complete": true,
  "stop_reason": "wrong_home",
  "input_tokens": 112502,
  "output_tokens": 62189,
  "reasoning_tokens": 51119,
  "cost_usd": 0.0451364
}
