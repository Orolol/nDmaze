# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "twisted-cube",
    "renderer_version": "exact-en-v1",
    "orientation": "global-up",
    "odometry": "exact",
    "aliasing": "low",
    "step_budget": 80,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 54,
    "moves": 49,
    "travelled_units": 147,
    "invalid_action_rate": 0.05555555555555555,
    "done": false,
    "outcome": null,
    "quest_completion": 1.0,
    "homing_spl": 0.0,
    "homing_shortest": 2,
    "homing_travelled": 1,
    "corridors": {
      "unit_lengths": [
        3,
        3,
        3,
        3,
        3,
        3,
        3,
        3,
        3,
        3,
        3,
        3,
        3,
        5
      ],
      "mean": 3.142857142857143,
      "max": 5
    },
    "recall": {
      "eligible_events": 2,
      "active_events": 0,
      "recall_success": 1.0,
      "recall_spl": 0.6666666666666666,
      "micro_path_ratio": 0.6363636363636364,
      "events": [
        {
          "chest": 1,
          "acquired_step": 40,
          "shortest": 5,
          "observed_oracle_shortest": 1,
          "action_budget": 16,
          "travelled": 5,
          "actions": 6,
          "success": true,
          "end_reason": "opened",
          "spl": 1.0
        },
        {
          "chest": 2,
          "acquired_step": 46,
          "shortest": 2,
          "observed_oracle_shortest": 2,
          "action_budget": 7,
          "travelled": 6,
          "actions": 7,
          "success": true,
          "end_reason": "opened",
          "spl": 0.3333333333333333
        }
      ]
    }
  },
  "model_response_errors": 0,
  "calls": 54,
  "complete": false,
  "resolved_models": [
    "openai/gpt-5.6-luna"
  ],
  "abort": {
    "type": "BackendError",
    "reason": "Responses transport failed (URLError); no automatic retry"
  },
  "input_tokens": 73329,
  "output_tokens": 9001,
  "reasoning_tokens": 3665
}
