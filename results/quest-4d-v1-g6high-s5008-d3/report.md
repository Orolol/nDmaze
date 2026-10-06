# Épisode LLM

{
  "environment": {
    "engine_version": "0.1.0",
    "scenario": "maze-gen-v1-s5008",
    "renderer_version": "exact-en-v1",
    "orientation": "full-24",
    "odometry": "exact",
    "aliasing": "low",
    "step_budget": 80,
    "recall_beta": 3.0,
    "path_cost": "corridor_moves",
    "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
    "homing_reference": "full_graph_at_artifact_acquisition",
    "steps": 8,
    "moves": 8,
    "travelled_units": 31,
    "invalid_action_rate": 0.0,
    "done": false,
    "outcome": null,
    "quest_completion": 0.0,
    "homing_spl": null,
    "homing_shortest": null,
    "homing_travelled": 0,
    "corridors": {
      "unit_lengths": [
        2,
        2,
        3,
        3,
        4,
        4,
        5,
        5,
        5,
        6,
        6,
        7,
        7
      ],
      "mean": 4.538461538461538,
      "max": 7
    },
    "recall": {
      "eligible_events": 0,
      "active_events": 0,
      "recall_success": null,
      "recall_spl": null,
      "micro_path_ratio": null,
      "events": []
    }
  },
  "model_response_errors": 0,
  "calls": 8,
  "complete": false,
  "resolved_models": [
    "openai/gpt-6-luna"
  ],
  "homing_diagnostics": {
    "artifact_acquired": false,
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
  "input_tokens": 11548,
  "output_tokens": 4632,
  "reasoning_tokens": 3331,
  "cost_usd": 0.0037179500000000002
}
