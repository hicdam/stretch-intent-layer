INTENT_SCHEMA = {
  "type": "object",
  "additionalProperties": False,
  "properties": {
    "literal_request": {"type": "string"},
    "ambiguity_class": {"type": "string", "enum": ["CLEAR","INCOMPLETE","AMBIGUOUS","CONTRADICTORY","MISFRAMED","CONSEQUENTIAL"]},
    "goal_stack": {
      "type": "object", "additionalProperties": False,
      "properties": {
        "requested_task": {"type": ["string","null"]},
        "immediate_outcome": {"type": ["string","null"]},
        "underlying_outcome": {"type": ["string","null"]},
        "strategic_outcome": {"type": ["string","null"]}
      },
      "required": ["requested_task","immediate_outcome","underlying_outcome","strategic_outcome"]
    },
    "explicit": {"type":"array","items":{"type":"string"},"maxItems":8},
    "inferences": {"type":"array","maxItems":8,"items":{
      "type":"object","additionalProperties":False,
      "properties":{"value":{"type":"string"},"rationale":{"type":"string"},"confidence":{"type":"integer","minimum":0,"maximum":100}},
      "required":["value","rationale","confidence"]
    }},
    "assumptions": {"type":"array","items":{"type":"string"},"maxItems":8},
    "unknowns": {"type":"array","items":{"type":"string"},"maxItems":8},
    "avoid": {"type":"array","items":{"type":"string"},"maxItems":8},
    "success_conditions": {"type":"array","items":{"type":"string"},"maxItems":8},
    "authority": {
      "type":"object","additionalProperties":False,
      "properties":{"analyse":{"type":"string"},"prepare":{"type":"string"},"external_action":{"type":"string"}},
      "required":["analyse","prepare","external_action"]
    },
    "confidence": {
      "type":"object","additionalProperties":False,
      "properties":{
        "objective":{"type":"integer","minimum":0,"maximum":100},
        "outcome":{"type":"integer","minimum":0,"maximum":100},
        "constraints":{"type":"integer","minimum":0,"maximum":100},
        "audience":{"type":"integer","minimum":0,"maximum":100},
        "authority":{"type":"integer","minimum":0,"maximum":100}
      },
      "required":["objective","outcome","constraints","audience","authority"]
    },
    "interpretation_hypotheses": {"type":"array","maxItems":3,"items":{
      "type":"object","additionalProperties":False,
      "properties":{"hypothesis":{"type":"string"},"support":{"type":"string"},"confidence":{"type":"integer","minimum":0,"maximum":100}},
      "required":["hypothesis","support","confidence"]
    }},
    "adversarial_check": {
      "type":"object","additionalProperties":False,
      "properties":{"how_we_might_be_wrong":{"type":"array","items":{"type":"string"},"maxItems":5},"overreach_risk":{"type":"string"}},
      "required":["how_we_might_be_wrong","overreach_risk"]
    },
    "intervention": {
      "type":"object","additionalProperties":False,
      "properties":{"level":{"type":"integer","minimum":0,"maximum":5},"label":{"type":"string"},"reason":{"type":"string"}},
      "required":["level","label","reason"]
    },
    "needs_clarification": {"type":"boolean"},
    "clarifying_question": {"type":["string","null"]},
    "strengthened_statement": {"type":"string"},
    "risk_note": {"type":"string"}
  },
  "required": ["literal_request","ambiguity_class","goal_stack","explicit","inferences","assumptions","unknowns","avoid","success_conditions","authority","confidence","interpretation_hypotheses","adversarial_check","intervention","needs_clarification","clarifying_question","strengthened_statement","risk_note"]
}
