# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-v1-s5005",
    "renderer_version": "exact-en-v1",
    "orientation": "full-24",
    "odometry": "exact",
    "aliasing": "low",
    "step_budget": 80,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 74,
    "moves": 69,
    "travelled_units": 356,
    "invalid_action_rate": 0.04054054054054054,
    "done": false,
    "outcome": null,
    "quest_completion": 1.0,
    "homing_spl": 0.0,
    "homing_shortest": 1,
    "homing_travelled": 36,
    "corridors": {
      "unit_lengths": [
        2,
        3,
        3,
        3,
        5,
        5,
        6,
        6,
        6,
        6,
        7,
        7,
        8
      ],
      "mean": 5.153846153846154,
      "max": 8
    },
    "recall": {
      "eligible_events": 2,
      "active_events": 0,
      "recall_success": 0.5,
      "recall_spl": 0.5,
      "micro_path_ratio": 0.4,
      "events": [
        {
          "chest": 1,
          "acquired_step": 25,
          "shortest": 1,
          "observed_oracle_shortest": 1,
          "action_budget": 4,
          "travelled": 1,
          "actions": 2,
          "success": true,
          "end_reason": "opened",
          "spl": 1.0
        },
        {
          "chest": 2,
          "acquired_step": 27,
          "shortest": 1,
          "observed_oracle_shortest": 1,
          "action_budget": 4,
          "travelled": 4,
          "actions": 4,
          "success": false,
          "end_reason": "budget_expired",
          "spl": 0.0
        }
      ]
    }
  },
  "model_response_errors": 1,
  "calls": 74,
  "complete": false,
  "resolved_models": [
    "openai/gpt-6-luna"
  ],
  "homing_diagnostics": {
    "artifact_acquired": true,
    "reached_home_after_artifact": true,
    "home_observation_steps": [
      56,
      58,
      61,
      67
    ],
    "home_decision_opportunities": 4,
    "missed_home_declarations": 4,
    "declaration_success": false,
    "wrong_declaration": false,
    "interpretation": "Occupancy and actions only; no claim about internal pose or recognition"
  },
  "phase_complete": false,
  "stop_reason": null,
  "abort": {
    "type": "IncompleteRead",
    "reason": "Local failure or interruption",
    "cause_type": "IncompleteRead"
  },
  "input_tokens": 128580,
  "output_tokens": 69271,
  "reasoning_tokens": 56598,
  "cost_usd": 0.050686375
}
