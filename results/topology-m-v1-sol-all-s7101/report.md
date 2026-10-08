# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-nd-v1-s7101-M",
    "renderer_version": "exact-en-nd-v1",
    "orientation": "full-192",
    "odometry": "topology-only",
    "aliasing": "low",
    "step_budget": 200,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 79,
    "moves": 74,
    "travelled_units": 358,
    "invalid_action_rate": 0.0,
    "done": true,
    "outcome": "success",
    "quest_completion": 1.0,
    "homing_spl": 1.0,
    "homing_shortest": 1,
    "homing_travelled": 1,
    "corridors": {
      "unit_lengths": [
        1,
        1,
        1,
        2,
        2,
        3,
        3,
        3,
        3,
        3,
        3,
        4,
        4,
        4,
        4,
        5,
        5,
        5,
        5,
        5,
        6,
        6,
        6,
        6,
        7,
        7,
        7,
        7,
        7,
        7,
        7,
        7,
        8
      ],
      "mean": 4.666666666666667,
      "max": 8
    },
    "recall": {
      "eligible_events": 4,
      "active_events": 0,
      "recall_success": 1.0,
      "recall_spl": 0.7166666666666667,
      "micro_path_ratio": 0.6842105263157895,
      "events": [
        {
          "chest": 1,
          "acquired_step": 54,
          "shortest": 4,
          "observed_oracle_shortest": 4,
          "action_budget": 13,
          "travelled": 6,
          "actions": 7,
          "success": true,
          "end_reason": "opened",
          "spl": 0.6666666666666666
        },
        {
          "chest": 2,
          "acquired_step": 61,
          "shortest": 3,
          "observed_oracle_shortest": 3,
          "action_budget": 10,
          "travelled": 3,
          "actions": 4,
          "success": true,
          "end_reason": "opened",
          "spl": 1.0
        },
        {
          "chest": 3,
          "acquired_step": 65,
          "shortest": 3,
          "observed_oracle_shortest": 3,
          "action_budget": 10,
          "travelled": 5,
          "actions": 6,
          "success": true,
          "end_reason": "opened",
          "spl": 0.6
        },
        {
          "chest": 4,
          "acquired_step": 71,
          "shortest": 3,
          "observed_oracle_shortest": 3,
          "action_budget": 10,
          "travelled": 5,
          "actions": 6,
          "success": true,
          "end_reason": "opened",
          "spl": 0.6
        }
      ]
    }
  },
  "model_response_errors": 0,
  "calls": 79,
  "complete": true,
  "resolved_models": [
    "openai/gpt-6.1-sol"
  ],
  "homing_diagnostics": {
    "artifact_acquired": true,
    "reached_home_after_artifact": true,
    "home_observation_steps": [
      78,
      79
    ],
    "home_decision_opportunities": 1,
    "missed_home_declarations": 0,
    "declaration_success": true,
    "wrong_declaration": false,
    "interpretation": "Occupancy and actions only; no claim about internal pose or recognition"
  },
  "phase_complete": true,
  "stop_reason": "success",
  "input_tokens": 147446,
  "output_tokens": 60491,
  "reasoning_tokens": 12463,
  "cost_usd": 0.9725445
}
