# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-v1-s1002",
    "renderer_version": "exact-en-v1",
    "orientation": "global-up",
    "odometry": "exact",
    "aliasing": "low",
    "step_budget": 80,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 80,
    "moves": 77,
    "travelled_units": 371,
    "invalid_action_rate": 0.0375,
    "done": true,
    "outcome": "step_budget_expired",
    "quest_completion": 0.0,
    "homing_spl": null,
    "homing_shortest": null,
    "homing_travelled": 0,
    "corridors": {
      "unit_lengths": [
        2,
        2,
        3,
        3,
        3,
        4,
        4,
        5,
        5,
        5,
        6,
        7,
        8
      ],
      "mean": 4.384615384615385,
      "max": 8
    },
    "recall": {
      "eligible_events": 1,
      "active_events": 0,
      "recall_success": 0.0,
      "recall_spl": 0.0,
      "micro_path_ratio": 0.3125,
      "events": [
        {
          "chest": 1,
          "acquired_step": 35,
          "shortest": 5,
          "observed_oracle_shortest": 5,
          "action_budget": 16,
          "travelled": 16,
          "actions": 16,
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
  "input_tokens": 135602,
  "output_tokens": 18540,
  "reasoning_tokens": 9269
}
