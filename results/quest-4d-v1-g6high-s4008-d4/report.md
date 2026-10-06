# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-nd-v1-s4008",
    "renderer_version": "exact-en-nd-v1",
    "orientation": "full-192",
    "odometry": "exact",
    "aliasing": "low",
    "step_budget": 80,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 43,
    "moves": 40,
    "travelled_units": 135,
    "invalid_action_rate": 0.023255813953488372,
    "done": false,
    "outcome": null,
    "quest_completion": 1.0,
    "homing_spl": 0.0,
    "homing_shortest": 1,
    "homing_travelled": 8,
    "corridors": {
      "unit_lengths": [
        1,
        1,
        1,
        1,
        1,
        3,
        3,
        4,
        4,
        4,
        4,
        4,
        8
      ],
      "mean": 3.0,
      "max": 8
    },
    "recall": {
      "eligible_events": 2,
      "active_events": 0,
      "recall_success": 1.0,
      "recall_spl": 0.75,
      "micro_path_ratio": 0.6,
      "events": [
        {
          "chest": 1,
          "acquired_step": 28,
          "shortest": 2,
          "observed_oracle_shortest": 2,
          "action_budget": 7,
          "travelled": 4,
          "actions": 5,
          "success": true,
          "end_reason": "opened",
          "spl": 0.5
        },
        {
          "chest": 2,
          "acquired_step": 33,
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
  "calls": 43,
  "complete": false,
  "resolved_models": [
    "openai/gpt-6-luna"
  ],
  "homing_diagnostics": {
    "artifact_acquired": true,
    "reached_home_after_artifact": false,
    "home_observation_steps": [],
    "home_decision_opportunities": 0,
    "missed_home_declarations": 0,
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
  "input_tokens": 78225,
  "output_tokens": 29327,
  "reasoning_tokens": 21867,
  "cost_usd": 0.0244202
}
