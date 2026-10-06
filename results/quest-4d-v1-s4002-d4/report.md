# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-nd-v1-s4002",
    "renderer_version": "exact-en-nd-v1",
    "orientation": "full-192",
    "odometry": "exact",
    "aliasing": "low",
    "step_budget": 80,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 76,
    "moves": 71,
    "travelled_units": 252,
    "invalid_action_rate": 0.02631578947368421,
    "done": true,
    "outcome": "wrong_home",
    "quest_completion": 1.0,
    "homing_spl": 0.0,
    "homing_shortest": 2,
    "homing_travelled": 39,
    "corridors": {
      "unit_lengths": [
        1,
        1,
        2,
        2,
        2,
        4,
        4,
        4,
        5,
        6,
        6,
        7,
        7
      ],
      "mean": 3.923076923076923,
      "max": 7
    },
    "recall": {
      "eligible_events": 2,
      "active_events": 0,
      "recall_success": 0.5,
      "recall_spl": 0.5,
      "micro_path_ratio": 0.75,
      "events": [
        {
          "chest": 1,
          "acquired_step": 24,
          "shortest": 4,
          "observed_oracle_shortest": 1,
          "action_budget": 13,
          "travelled": 1,
          "actions": 2,
          "success": true,
          "end_reason": "opened",
          "spl": 1.0
        },
        {
          "chest": 2,
          "acquired_step": 26,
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
  "calls": 76,
  "complete": true,
  "resolved_models": [
    "openai/gpt-5.6-luna"
  ],
  "homing_diagnostics": {
    "artifact_acquired": true,
    "reached_home_after_artifact": true,
    "home_observation_steps": [
      46,
      48,
      50,
      60,
      62,
      64,
      66
    ],
    "home_decision_opportunities": 7,
    "missed_home_declarations": 7,
    "declaration_success": false,
    "wrong_declaration": true,
    "interpretation": "Occupancy and actions only; no claim about internal pose or recognition"
  },
  "phase_complete": true,
  "stop_reason": "wrong_home",
  "input_tokens": 132449,
  "output_tokens": 28951,
  "reasoning_tokens": 22934,
  "cost_usd": 0.0677617
}
