import hashlib, json, re, time
from openai import OpenAI
from config import settings
from schema import INTENT_SCHEMA
from constitution import CONSTITUTION

def _local(raw: str):
    text = re.sub(r"\s+", " ", raw.strip())
    destructive = bool(re.search(r"\b(delete|wipe|erase|transfer|send money|publish|email everyone|message everyone|remove permanently)\b", text, re.I))
    expert_terms = len(re.findall(r"\b(api|schema|postgres|sql|latency|endpoint|kubernetes|typescript|python|rag|vector|hnsw|rls|oauth|webhook)\b", text, re.I))
    frustrated = bool(re.search(r"\b(confusing|mess|broken|frustrat|simpler|too complex|doesn.?t work)\b", text, re.I))
    if destructive:
        cls, level, conf = "CONSEQUENTIAL", 5, 58
        strengthened = "Do not execute the consequential action yet. Identify the exact intended end state, affected scope, reversibility and authority. Present the proposed action for explicit confirmation before irreversible execution."
        needs=True; question="What exactly should be affected, and is the action intended to be irreversible?"
    elif expert_terms >= 2 and len(text) > 90:
        cls, level, conf = "CLEAR", 1, 95
        strengthened=text; needs=False; question=None
    elif frustrated:
        cls, level, conf = "MISFRAMED", 4, 88
        strengthened=("Reassess the underlying product or workflow from the user's point of view. The current model is creating unnecessary cognitive load. Determine whether the exposed distinctions genuinely help the user decide what is happening, why it matters and what to do next. Redesign around the user's job and decision flow rather than internal system boundaries; merge, hide, rename or subordinate concepts where that reduces confusion without losing necessary capability.")
        needs=False; question=None
    else:
        cls, level, conf = ("INCOMPLETE",4,72) if len(text)<70 else ("AMBIGUOUS",3,82)
        strengthened=f"Recover and execute the underlying objective in this request: ‘{text}’. Preserve explicit constraints, label material assumptions, remove ambiguity that affects the outcome, define success where justified, and do not invent goals or authority."
        needs=False; question=None
    return {
      "literal_request": text, "ambiguity_class": cls,
      "goal_stack":{"requested_task":text,"immediate_outcome":None,"underlying_outcome":None,"strategic_outcome":None},
      "explicit":["The source wording is the authoritative human input."],
      "inferences":[], "assumptions":[], "unknowns":["Live model interpretation is not enabled in local fallback mode."], "avoid":["Invented facts or authority"],
      "success_conditions":["The strengthened statement remains faithful to the human's actual objective."],
      "authority":{"analyse":"allowed","prepare":"allowed","external_action":"human approval required"},
      "confidence":{"objective":conf,"outcome":conf,"constraints":60,"audience":40,"authority":50},
      "interpretation_hypotheses":[],
      "adversarial_check":{"how_we_might_be_wrong":["Local fallback is heuristic, not a full semantic interpretation."],"overreach_risk":"Keep intervention conservative."},
      "intervention":{"level":level,"label":("Verify before action" if destructive else ["Pass through","Light normalisation","Structure","Interpret","Reframe","Challenge premise"][level]),"reason":"Deterministic local fallback policy."},
      "needs_clarification":needs,"clarifying_question":question,"strengthened_statement":strengthened,
      "risk_note":"Local fallback used; do not treat this as production-quality semantic compilation."
    }, {"provider":"local","model":None,"latency_ms":0,"input_tokens":None,"output_tokens":None}

def compile_intent(raw: str, session_id: str):
    if not settings.openai_api_key:
        if settings.allow_local_fallback: return _local(raw)
        raise RuntimeError("Intent engine is temporarily unavailable.")
    client=OpenAI(api_key=settings.openai_api_key)
    start=time.perf_counter()
    response=client.responses.create(
        model=settings.openai_model,
        instructions=CONSTITUTION,
        input=raw,
        store=False,
        prompt_cache_key=f"stretch-intent-{settings.compiler_version}",
        text={"format":{"type":"json_schema","name":"stretch_intent","strict":True,"schema":INTENT_SCHEMA}},
    )
    result=json.loads(response.output_text)
    usage=getattr(response,"usage",None)
    meta={
      "provider":"openai","model":settings.openai_model,
      "latency_ms":int((time.perf_counter()-start)*1000),
      "input_tokens":getattr(usage,"input_tokens",None) if usage else None,
      "output_tokens":getattr(usage,"output_tokens",None) if usage else None,
    }
    return result, meta
