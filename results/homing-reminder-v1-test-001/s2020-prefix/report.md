# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-v1-s2020",
    "renderer_version": "exact-en-v1",
    "orientation": "full-24",
    "odometry": "exact",
    "aliasing": "low",
    "step_budget": 80,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 80,
    "moves": 77,
    "travelled_units": 289,
    "invalid_action_rate": 0.025,
    "done": true,
    "outcome": "step_budget_expired",
    "quest_completion": 0.5,
    "homing_spl": null,
    "homing_shortest": null,
    "homing_travelled": 0,
    "corridors": {
      "unit_lengths": [
        1,
        1,
        1,
        2,
        3,
        4,
        4,
        5,
        5,
        6,
        6,
        6,
        8
      ],
      "mean": 4.0,
      "max": 8
    },
    "recall": {
      "eligible_events": 2,
      "active_events": 0,
      "recall_success": 0.5,
      "recall_spl": 0.5,
      "micro_path_ratio": 0.35714285714285715,
      "events": [
        {
          "chest": 1,
          "acquired_step": 42,
          "shortest": 1,
          "observed_oracle_shortest": 1,
          "action_budget": 4,
          "travelled": 1,
          "actions": 2,
          "success": true,
          "end_reason": "opened",
          "spl": 1.0
        },
        {
          "chest": 2,
          "acquired_step": 44,
          "shortest": 4,
          "observed_oracle_shortest": 2,
          "action_budget": 13,
          "travelled": 13,
          "actions": 13,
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
    "openai/gpt-5.6-luna"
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
  "input_tokens": 128179,
  "output_tokens": 15032,
  "reasoning_tokens": 7450,
  "cost_usd": 0.04999835
}
