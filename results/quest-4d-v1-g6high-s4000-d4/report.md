# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-nd-v1-s4000",
    "renderer_version": "exact-en-nd-v1",
    "orientation": "full-192",
    "odometry": "exact",
    "aliasing": "low",
    "step_budget": 80,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 59,
    "moves": 54,
    "travelled_units": 268,
    "invalid_action_rate": 0.03389830508474576,
    "done": true,
    "outcome": "success",
    "quest_completion": 1.0,
    "homing_spl": 0.2,
    "homing_shortest": 1,
    "homing_travelled": 5,
    "corridors": {
      "unit_lengths": [
        1,
        1,
        3,
        3,
        4,
        4,
        5,
        6,
        7,
        7,
        7,
        7,
        8
      ],
      "mean": 4.846153846153846,
      "max": 8
    },
    "recall": {
      "eligible_events": 1,
      "active_events": 0,
      "recall_success": 0.0,
      "recall_spl": 0.0,
      "micro_path_ratio": 0.3333333333333333,
      "events": [
        {
          "chest": 2,
          "acquired_step": 35,
          "shortest": 3,
          "observed_oracle_shortest": 3,
          "action_budget": 10,
          "travelled": 9,
          "actions": 10,
          "success": false,
          "end_reason": "budget_expired",
          "spl": 0.0
        }
      ]
    }
  },
  "model_response_errors": 1,
  "calls": 59,
  "complete": true,
  "resolved_models": [
    "openai/gpt-6-luna"
  ],
  "homing_diagnostics": {
    "artifact_acquired": true,
    "reached_home_after_artifact": true,
    "home_observation_steps": [
      58,
      59
    ],
    "home_decision_opportunities": 1,
    "missed_home_declarations": 0,
    "declaration_success": true,
    "wrong_declaration": false,
    "interpretation": "Occupancy and actions only; no claim about internal pose or recognition"
  },
  "phase_complete": true,
  "stop_reason": "success",
  "input_tokens": 117959,
  "output_tokens": 41636,
  "reasoning_tokens": 30804,
  "cost_usd": 0.03553965
}
