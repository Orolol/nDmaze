# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-v1-s5014",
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
    "moves": 78,
    "travelled_units": 312,
    "invalid_action_rate": 0.0,
    "done": true,
    "outcome": "step_budget_expired",
    "quest_completion": 1.0,
    "homing_spl": 0.0,
    "homing_shortest": 1,
    "homing_travelled": 47,
    "corridors": {
      "unit_lengths": [
        1,
        1,
        2,
        2,
        3,
        4,
        4,
        5,
        5,
        6,
        7,
        7,
        7
      ],
      "mean": 4.153846153846154,
      "max": 7
    },
    "recall": {
      "eligible_events": 1,
      "active_events": 0,
      "recall_success": 0.0,
      "recall_spl": 0.0,
      "micro_path_ratio": 0.3076923076923077,
      "events": [
        {
          "chest": 2,
          "acquired_step": 11,
          "shortest": 4,
          "observed_oracle_shortest": 3,
          "action_budget": 13,
          "travelled": 13,
          "actions": 13,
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
  "homing_diagnostics": {
    "artifact_acquired": true,
    "reached_home_after_artifact": true,
    "home_observation_steps": [
      34,
      36,
      41,
      43,
      47,
      51,
      53,
      55,
      57,
      59,
      62,
      67,
      72,
      74
    ],
    "home_decision_opportunities": 14,
    "missed_home_declarations": 14,
    "declaration_success": false,
    "wrong_declaration": false,
    "interpretation": "Occupancy and actions only; no claim about internal pose or recognition"
  },
  "phase_complete": true,
  "stop_reason": "step_budget_expired",
  "input_tokens": 131759,
  "output_tokens": 22253,
  "reasoning_tokens": 15335,
  "cost_usd": 0.05954825
}
