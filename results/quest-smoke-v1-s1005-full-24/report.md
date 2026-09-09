# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-v1-s1005",
    "renderer_version": "exact-en-v1",
    "orientation": "full-24",
    "odometry": "exact",
    "aliasing": "low",
    "step_budget": 80,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 61,
    "moves": 57,
    "travelled_units": 276,
    "invalid_action_rate": 0.01639344262295082,
    "done": true,
    "outcome": "wrong_home",
    "quest_completion": 1.0,
    "homing_spl": 0.0,
    "homing_shortest": 2,
    "homing_travelled": 36,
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
      "eligible_events": 2,
      "active_events": 0,
      "recall_success": 1.0,
      "recall_spl": 0.75,
      "micro_path_ratio": 0.875,
      "events": [
        {
          "chest": 1,
          "acquired_step": 14,
          "shortest": 5,
          "observed_oracle_shortest": 2,
          "action_budget": 16,
          "travelled": 4,
          "actions": 5,
          "success": true,
          "end_reason": "opened",
          "spl": 1.0
        },
        {
          "chest": 2,
          "acquired_step": 19,
          "shortest": 2,
          "observed_oracle_shortest": 2,
          "action_budget": 7,
          "travelled": 4,
          "actions": 5,
          "success": true,
          "end_reason": "opened",
          "spl": 0.5
        }
      ]
    }
  },
  "model_response_errors": 0,
  "calls": 61,
  "complete": true,
  "resolved_models": [
    "openai/gpt-5.6-luna"
  ],
  "input_tokens": 100889,
  "output_tokens": 16655,
  "reasoning_tokens": 11284
}
