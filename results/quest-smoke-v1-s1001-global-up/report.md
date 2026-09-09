# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-v1-s1001",
    "renderer_version": "exact-en-v1",
    "orientation": "global-up",
    "odometry": "exact",
    "aliasing": "low",
    "step_budget": 80,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 29,
    "moves": 26,
    "travelled_units": 154,
    "invalid_action_rate": 0.0,
    "done": true,
    "outcome": "success",
    "quest_completion": 1.0,
    "homing_spl": 0.3333333333333333,
    "homing_shortest": 2,
    "homing_travelled": 6,
    "corridors": {
      "unit_lengths": [
        3,
        3,
        4,
        4,
        4,
        4,
        6,
        6,
        6,
        7,
        7,
        8,
        8
      ],
      "mean": 5.384615384615385,
      "max": 8
    },
    "recall": {
      "eligible_events": 1,
      "active_events": 0,
      "recall_success": 0.0,
      "recall_spl": 0.0,
      "micro_path_ratio": 0.2857142857142857,
      "events": [
        {
          "chest": 2,
          "acquired_step": 7,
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
  "model_response_errors": 0,
  "calls": 29,
  "complete": true,
  "resolved_models": [
    "openai/gpt-5.6-luna"
  ],
  "input_tokens": 52302,
  "output_tokens": 8290,
  "reasoning_tokens": 5288
}
