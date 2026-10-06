# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-nd-v1-s4005",
    "renderer_version": "exact-en-nd-v1",
    "orientation": "full-192",
    "odometry": "exact",
    "aliasing": "low",
    "step_budget": 80,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 80,
    "moves": 79,
    "travelled_units": 357,
    "invalid_action_rate": 0.0125,
    "done": true,
    "outcome": "step_budget_expired",
    "quest_completion": 0.0,
    "homing_spl": null,
    "homing_shortest": null,
    "homing_travelled": 0,
    "corridors": {
      "unit_lengths": [
        1,
        3,
        3,
        3,
        4,
        4,
        4,
        5,
        6,
        6,
        7,
        7,
        7
      ],
      "mean": 4.615384615384615,
      "max": 7
    },
    "recall": {
      "eligible_events": 1,
      "active_events": 0,
      "recall_success": 0.0,
      "recall_spl": 0.0,
      "micro_path_ratio": 0.3333333333333333,
      "events": [
        {
          "chest": 1,
          "acquired_step": 50,
          "shortest": 6,
          "observed_oracle_shortest": 5,
          "action_budget": 19,
          "travelled": 18,
          "actions": 19,
          "success": false,
          "end_reason": "budget_expired",
          "spl": 0.0
        }
      ]
    }
  },
  "model_response_errors": 0,
  "calls": 80,
  "complete": true,
  "resolved_models": [
    "openai/gpt-6-luna"
  ],
  "homing_diagnostics": {
    "artifact_acquired": false,
    "reached_home_after_artifact": false,
    "home_observation_steps": [],
    "home_decision_opportunities": 0,
    "missed_home_declarations": 0,
    "declaration_success": false,
    "wrong_declaration": false,
    "interpretation": "Occupancy and actions only; no claim about internal pose or recognition"
  },
  "phase_complete": true,
  "stop_reason": "step_budget_expired",
  "input_tokens": 155324,
  "output_tokens": 62842,
  "reasoning_tokens": 49007,
  "cost_usd": 0.050812
}
