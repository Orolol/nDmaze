# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-v1-s1003",
    "renderer_version": "exact-en-v1",
    "orientation": "global-up",
    "odometry": "exact",
    "aliasing": "low",
    "step_budget": 80,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 76,
    "moves": 73,
    "travelled_units": 327,
    "invalid_action_rate": 0.0,
    "done": true,
    "outcome": "wrong_home",
    "quest_completion": 1.0,
    "homing_spl": 0.0,
    "homing_shortest": 1,
    "homing_travelled": 35,
    "corridors": {
      "unit_lengths": [
        1,
        2,
        2,
        2,
        2,
        2,
        3,
        3,
        4,
        5,
        7,
        8,
        8
      ],
      "mean": 3.769230769230769,
      "max": 8
    },
    "recall": {
      "eligible_events": 2,
      "active_events": 0,
      "recall_success": 0.5,
      "recall_spl": 0.5,
      "micro_path_ratio": 0.375,
      "events": [
        {
          "chest": 1,
          "acquired_step": 25,
          "shortest": 2,
          "observed_oracle_shortest": 2,
          "action_budget": 7,
          "travelled": 7,
          "actions": 7,
          "success": false,
          "end_reason": "budget_expired",
          "spl": 0.0
        },
        {
          "chest": 2,
          "acquired_step": 38,
          "shortest": 1,
          "observed_oracle_shortest": 1,
          "action_budget": 4,
          "travelled": 1,
          "actions": 2,
          "success": true,
          "end_reason": "opened",
          "spl": 1.0
        }
      ]
    }
  },
  "model_response_errors": 0,
  "calls": 76,
  "complete": true,
  "resolved_models": [
    "openai/gpt-5.6-luna"
  ],
  "input_tokens": 118394,
  "output_tokens": 20754,
  "reasoning_tokens": 13718
}
