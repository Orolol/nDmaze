# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-nd-v1-s7100-M-stretched-none",
    "renderer_version": "exact-en-nd-v1",
    "orientation": "full-192",
    "odometry": "topology-only",
    "aliasing": "low",
    "step_budget": 200,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 57,
    "moves": 52,
    "travelled_units": 544,
    "invalid_action_rate": 0.0,
    "done": true,
    "outcome": "success",
    "quest_completion": 1.0,
    "homing_spl": 0.25,
    "homing_shortest": 2,
    "homing_travelled": 8,
    "corridors": {
      "unit_lengths": [
        5,
        5,
        5,
        5,
        6,
        6,
        6,
        6,
        6,
        7,
        8,
        8,
        9,
        11,
        11,
        12,
        12,
        12,
        12,
        12,
        13,
        13,
        13,
        14,
        14,
        15,
        15,
        15,
        15,
        15,
        16,
        16,
        16
      ],
      "mean": 10.727272727272727,
      "max": 16
    },
    "recall": {
      "eligible_events": 3,
      "active_events": 0,
      "recall_success": 0.6666666666666666,
      "recall_spl": 0.6666666666666666,
      "micro_path_ratio": 0.6666666666666666,
      "events": [
        {
          "chest": 1,
          "acquired_step": 25,
          "shortest": 5,
          "observed_oracle_shortest": 5,
          "action_budget": 16,
          "travelled": 5,
          "actions": 6,
          "success": true,
          "end_reason": "opened",
          "spl": 1.0
        },
        {
          "chest": 3,
          "acquired_step": 35,
          "shortest": 2,
          "observed_oracle_shortest": 1,
          "action_budget": 7,
          "travelled": 7,
          "actions": 7,
          "success": false,
          "end_reason": "budget_expired",
          "spl": 0.0
        },
        {
          "chest": 4,
          "acquired_step": 44,
          "shortest": 3,
          "observed_oracle_shortest": 2,
          "action_budget": 10,
          "travelled": 3,
          "actions": 4,
          "success": true,
          "end_reason": "opened",
          "spl": 1.0
        }
      ]
    }
  },
  "model_response_errors": 0,
  "calls": 57,
  "complete": true,
  "resolved_models": [
    "claude-opus-5-5"
  ],
  "homing_diagnostics": {
    "artifact_acquired": true,
    "reached_home_after_artifact": true,
    "home_observation_steps": [
      56,
      57
    ],
    "home_decision_opportunities": 1,
    "missed_home_declarations": 0,
    "declaration_success": true,
    "wrong_declaration": false,
    "interpretation": "Occupancy and actions only; no claim about internal pose or recognition"
  },
  "phase_complete": true,
  "stop_reason": "success",
  "input_tokens": 177934,
  "output_tokens": 61418,
  "reasoning_tokens": null,
  "cost_usd": 1.940096
}
