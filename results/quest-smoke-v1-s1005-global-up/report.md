# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-v1-s1005",
    "renderer_version": "exact-en-v1",
    "orientation": "global-up",
    "odometry": "exact",
    "aliasing": "low",
    "step_budget": 80,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 24,
    "moves": 20,
    "travelled_units": 99,
    "invalid_action_rate": 0.041666666666666664,
    "done": true,
    "outcome": "wrong_home",
    "quest_completion": 1.0,
    "homing_spl": 0.0,
    "homing_shortest": 2,
    "homing_travelled": 1,
    "corridors": {
      "unit_lengths": [
        1,
        1,
        3,
        3,
        4,
        4,
        4,
        4,
        5,
        6,
        7,
        8,
        8
      ],
      "mean": 4.461538461538462,
      "max": 8
    },
    "recall": {
      "eligible_events": 1,
      "active_events": 0,
      "recall_success": 1.0,
      "recall_spl": 0.36363636363636365,
      "micro_path_ratio": 0.36363636363636365,
      "events": [
        {
          "chest": 2,
          "acquired_step": 9,
          "shortest": 4,
          "observed_oracle_shortest": 2,
          "action_budget": 13,
          "travelled": 11,
          "actions": 13,
          "success": true,
          "end_reason": "opened",
          "spl": 0.36363636363636365
        }
      ]
    }
  },
  "model_response_errors": 0,
  "calls": 24,
  "complete": true,
  "resolved_models": [
    "openai/gpt-5.6-luna"
  ],
  "input_tokens": 39365,
  "output_tokens": 5884,
  "reasoning_tokens": 2604
}
