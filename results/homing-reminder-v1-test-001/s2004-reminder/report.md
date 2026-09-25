# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-v1-s2004",
    "renderer_version": "exact-en-v1",
    "orientation": "full-24",
    "odometry": "exact",
    "aliasing": "low",
    "step_budget": 105,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 94,
    "moves": 89,
    "travelled_units": 332,
    "invalid_action_rate": 0.02127659574468085,
    "done": true,
    "outcome": "success",
    "quest_completion": 1.0,
    "homing_spl": 0.03571428571428571,
    "homing_shortest": 1,
    "homing_travelled": 28,
    "corridors": {
      "unit_lengths": [
        1,
        1,
        2,
        2,
        2,
        3,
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
      "recall_spl": 0.25,
      "micro_path_ratio": 0.38461538461538464,
      "events": [
        {
          "chest": 1,
          "acquired_step": 27,
          "shortest": 3,
          "observed_oracle_shortest": 3,
          "action_budget": 10,
          "travelled": 6,
          "actions": 8,
          "success": true,
          "end_reason": "opened",
          "spl": 0.5
        },
        {
          "chest": 2,
          "acquired_step": 35,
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
  "homing_diagnostics": {
    "artifact_acquired": true,
    "reached_home_after_artifact": true,
    "home_observation_steps": [
      93,
      94
    ],
    "home_decision_opportunities": 1,
    "missed_home_declarations": 0,
    "declaration_success": true,
    "wrong_declaration": false,
    "interpretation": "Occupancy and actions only; no claim about internal pose or recognition"
  },
  "phase_complete": true,
  "stop_reason": "success",
  "input_tokens": 49452,
  "output_tokens": 8529,
  "reasoning_tokens": 6420,
  "cost_usd": 0.02259345
}
