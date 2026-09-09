# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "twisted-cube",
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
    "travelled_units": 243,
    "invalid_action_rate": 0.025,
    "done": true,
    "outcome": "step_budget_expired",
    "quest_completion": 0.5,
    "homing_spl": 0.0,
    "homing_shortest": null,
    "homing_travelled": 0,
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
      "recall_success": 0.5,
      "recall_spl": 0.3,
      "micro_path_ratio": 0.4166666666666667,
      "events": [
        {
          "chest": 1,
          "acquired_step": 20,
          "shortest": 3,
          "observed_oracle_shortest": 1,
          "action_budget": 10,
          "travelled": 5,
          "actions": 7,
          "success": true,
          "end_reason": "opened",
          "spl": 0.6
        },
        {
          "chest": 2,
          "acquired_step": 27,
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
  "input_tokens": 106283,
  "output_tokens": 12798,
  "reasoning_tokens": 5052
}
