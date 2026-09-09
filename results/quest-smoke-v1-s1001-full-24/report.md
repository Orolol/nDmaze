# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-v1-s1001",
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
    "moves": 75,
    "travelled_units": 400,
    "invalid_action_rate": 0.0375,
    "done": true,
    "outcome": "step_budget_expired",
    "quest_completion": 1.0,
    "homing_spl": 0.0,
    "homing_shortest": 2,
    "homing_travelled": 10,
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
      "eligible_events": 2,
      "active_events": 0,
      "recall_success": 0.5,
      "recall_spl": 0.25,
      "micro_path_ratio": 0.36363636363636365,
      "events": [
        {
          "chest": 1,
          "acquired_step": 37,
          "shortest": 2,
          "observed_oracle_shortest": 2,
          "action_budget": 7,
          "travelled": 4,
          "actions": 5,
          "success": true,
          "end_reason": "opened",
          "spl": 0.5
        },
        {
          "chest": 2,
          "acquired_step": 42,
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
  "calls": 80,
  "complete": true,
  "resolved_models": [
    "openai/gpt-5.6-luna"
  ],
  "input_tokens": 135673,
  "output_tokens": 18134,
  "reasoning_tokens": 9524
}
